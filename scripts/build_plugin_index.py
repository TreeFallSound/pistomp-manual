#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib"]
# ///
"""Walk extracted LV2 plugin directories and emit src/_data/plugins.json
for the Eleventy-built plugin index table.

Usage: scripts/build_plugin_index.py [--pi-gen DIR] [LV2_DIR...]

LV2_DIR defaults to ~/lv2. Give the directories in the device's LV2_PATH order:
the extracted lv2plugins.tar.gz, then a copy of the pedal's /usr/lib/lv2.

Author, license and source come from src/_data/lv2-sources.json for the
tarball, and from debian/copyright in a pi-gen-pistomp checkout (default
../pi-gen-pistomp) for the plugins it packages.
"""

import argparse
import glob
import json
import math
import os
import re
import sys

import rdflib
from rdflib.namespace import RDF

LV2 = "http://lv2plug.in/ns/lv2core#"
DOAP = "http://usefulinc.com/ns/doap#"
RDFS_COMMENT = "http://www.w3.org/2000/01/rdf-schema#comment"
LV2_PLUGIN = rdflib.URIRef(LV2 + "Plugin")

# Packaged bundles that lv2plugins.tar.gz does not contain.
PACKAGED_ONLY = {"sfizz.lv2": "sfizz-pistomp"}


# Rough estimate of how many visual rows a comment will wrap to in the
# table cell, so we only show the "read more" popover when the CSS
# line-clamp will actually kick in. Blank lines (paragraph breaks) count
# as a wrapped row too, since the browser renders them that way.
COMMENT_CLAMP_LINES = 3
CHARS_PER_LINE_ESTIMATE = 60


def estimate_wrapped_lines(text: str, chars_per_line: int = CHARS_PER_LINE_ESTIMATE) -> int:
    lines = 0
    for raw_line in text.split("\n"):
        stripped = raw_line.strip()
        lines += max(1, math.ceil(len(stripped) / chars_per_line)) if stripped else 1
    return lines


def package_facts(copyright_file: str) -> dict:
    """The license, source and copyright holders a package states for itself."""
    with open(copyright_file) as f:
        paragraphs = f.read().split("\n\n")
    field = lambda text, name: re.search(rf"^{name}: *(.+)$", text, re.M)[1]
    main = next(p for p in paragraphs if re.search(r"^Files: \*$", p, re.M))
    license_id = field(main, "License")
    if license_id.startswith(("GPL", "LGPL", "AGPL")):
        number = re.search(r"-(\d)(\.\d)?", license_id)
        version = f"{number[1]}{number[2] or '.0'}"
        suffix = "or-later" if license_id.endswith("+") else "only"
        license_id = f"{license_id.split('-')[0]}-{version}-{suffix}"
    return {
        "license": license_id,
        "source": field(paragraphs[0], "Source"),
        "author": re.sub(r"^[\d, -]+", "", field(main, "Copyright")).split(" <")[0],
    }


def load_facts(sources: str, pi_gen: str) -> dict[str, dict]:
    """Author, license and source for each bundle."""
    with open(sources) as f:
        data = json.load(f)
    facts = {
        bundle: {"license": s["license"], "source": s["source"], "author": s["author"]}
        for s in data["sources"]
        for bundle in s["bundles"]
    }
    for bundle, package in {**data["packaged"], **PACKAGED_ONLY}.items():
        facts[bundle] = package_facts(
            os.path.join(pi_gen, "debpkgs", package, "debian", "copyright")
        )
    return facts


def load_graph(bundle_dir: str) -> rdflib.Graph:
    g = rdflib.Graph()
    for ttl in glob.glob(os.path.join(bundle_dir, "*.ttl")):
        try:
            g.parse(ttl, format="turtle")
        except Exception:
            pass
    return g


def plugin_subjects(bundle_dir: str):
    # lilv loads only what the manifest lists. Some bundles describe more
    # plugins than that, and the device does not load those.
    g = rdflib.Graph()
    try:
        g.parse(os.path.join(bundle_dir, "manifest.ttl"), format="turtle")
    except FileNotFoundError:
        return set()
    return set(g.subjects(RDF.type, LV2_PLUGIN))


def first(g, s, pred):
    for o in g.objects(s, rdflib.URIRef(pred)):
        return o
    return None


def extract_one(g, subject, dirname, facts):
    name = first(g, subject, DOAP + "name")
    comment = first(g, subject, RDFS_COMMENT)

    categories = sorted(
        {
            str(o).split("#")[-1].removesuffix("Plugin")
            for o in g.objects(subject, RDF.type)
            if "lv2core#" in str(o) and str(o) != LV2 + "Plugin"
        }
    )

    minor = first(g, subject, LV2 + "minorVersion")
    micro = first(g, subject, LV2 + "microVersion")
    version = f"{minor}.{micro}" if minor is not None and micro is not None else None

    # lilv treats an undeclared version as 0.0 when resolving duplicate URIs.
    version_key = (int(minor) if minor is not None else 0, int(micro) if micro is not None else 0)

    comment_text = str(comment).strip() if comment else None
    comment_truncated = (
        estimate_wrapped_lines(comment_text) > COMMENT_CLAMP_LINES
        if comment_text
        else False
    )

    return {
        "uri": str(subject),
        "name": str(name) if name else dirname,
        "bundle": dirname,
        "categories": categories,
        "comment": comment_text,
        "commentTruncated": comment_truncated,
        "license": None if facts["license"] == "NOASSERTION" else facts["license"],
        "maintainer": facts["author"],
        "source": facts["source"],
        "version": version,
        "_version_key": version_key,
    }


def extract(bundle_dir: str, dirname: str, facts: dict[str, dict]):
    subjects = plugin_subjects(bundle_dir)
    if not subjects or dirname not in facts:
        return subjects, []
    g = load_graph(bundle_dir)
    return subjects, [
        extract_one(g, s, dirname, facts[dirname]) for s in sorted(subjects, key=str)
    ]


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lv2_dirs", nargs="*", metavar="LV2_DIR", default=["~/lv2"])
    parser.add_argument("--pi-gen", default=os.path.join(repo_root, "..", "pi-gen-pistomp"))
    args = parser.parse_args()
    lv2_dirs = [os.path.expanduser(d) for d in args.lv2_dirs]
    for lv2_dir in lv2_dirs:
        if not os.path.isdir(lv2_dir):
            sys.exit(f"error: {lv2_dir} is not a directory")
    facts = load_facts(
        os.path.join(repo_root, "src", "_data", "lv2-sources.json"),
        os.path.expanduser(args.pi_gen),
    )

    # When two bundles list the same plugin URI, resolve it the way lilv does in
    # lilv_world_compare_versions: the highest lv2:minorVersion.microVersion
    # wins, and on a tie the first bundle scanned wins. Reported below.
    by_uri: dict[str, dict] = {}
    collisions: list[str] = []
    unlisted: list[str] = []
    # A packaged bundle replaces the tarball's copy of the same name.
    bundle_dirs = {name: os.path.join(d, name) for d in lv2_dirs for name in os.listdir(d)}
    for dirname, bundle_dir in sorted(bundle_dirs.items()):
        if not os.path.isdir(bundle_dir):
            continue
        subjects, entries = extract(bundle_dir, dirname, facts)
        if len(entries) < len(subjects):
            unlisted.append(dirname)
        for entry in entries:
            kept = by_uri.get(entry["uri"])
            if kept is None:
                by_uri[entry["uri"]] = entry
                continue
            if entry["_version_key"] > kept["_version_key"]:
                by_uri[entry["uri"]] = entry
                winner, loser = entry, kept
            else:
                winner, loser = kept, entry
            tie = " (tie, kept first scanned)" if entry["_version_key"] == kept["_version_key"] else ""
            collisions.append(
                f"  {entry['uri']}\n"
                f"    kept    {winner['bundle']} v{winner['version']}\n"
                f"    dropped {loser['bundle']} v{loser['version']}{tie}"
            )

    plugins = sorted(by_uri.values(), key=lambda p: p["name"].lower())
    for p in plugins:
        del p["_version_key"]

    if collisions:
        print(
            f"{len(collisions)} duplicate plugin URIs across bundles:", file=sys.stderr
        )
        print("\n".join(collisions), file=sys.stderr)

    if unlisted:
        sys.exit(f"error: not in src/_data/lv2-sources.json: {', '.join(unlisted)}")

    out_path = os.path.join(repo_root, "src", "_data", "plugins.json")
    with open(out_path, "w") as f:
        json.dump(plugins, f, indent=2)
        f.write("\n")

    print(f"Wrote {len(plugins)} plugins to {out_path}")


if __name__ == "__main__":
    main()
