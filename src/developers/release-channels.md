---
title: Release Channels
eleventyNavigation:
  parent: developers
  key: release-channels
  title: Release Channels
  order: 8
---

# Release Channels

The update channel controls which pi-Stomp packages your device can install over the air.

| Channel | apt suite | Packages |
|---------|-----------|----------|
| **Stable** | `trixie` | Published releases. Use this channel for performances. |
| **Testing** | `trixie-testing` | Pre-release packages and stable releases. |
| **Unstable** | `trixie-unstable` | Development builds from `main`, plus testing and stable releases. |

Stable is the default on stable and release-candidate images. Testing images follow Testing. Testing and Unstable packages can break audio, stop the interface, or prevent startup.

## Switch channels

1. Connect the pi-Stomp to the internet.
2. Open **System Menu** → **Updates and Recovery >**.
3. Select **Channel: Stable** (or the row that shows your current channel).
4. Select **Stable**, **Testing**, or **Unstable**, then confirm.
5. Return to **Updates** to install available updates.

<img src="{{ '/assets/images/recovery-channels.png' | url }}" alt="Update Channel menu with Stable, Testing, and Unstable" class="figure-narrow">

The channel selector is available in stable `pistomp-recovery` `0.1.0-40`. If the **Channel** row is missing on an older installation, update `pistomp-recovery` first.

When you switch to a more stable channel, recovery replaces newer installed pi-Stomp packages with older versions if the selected channel offers them. If none of the enabled sources offers a package, recovery leaves it installed.

## How packages reach each channel

A plain version in `debian/changelog` publishes to Stable. A version with `~` (`bump-version.sh --pre`) publishes to Testing. Changes merged to `main` without a version bump publish as snapshots to Unstable.

apt selects the highest available version from the enabled sources. A final release sorts above its pre-release, so a device on Testing can install the final version when it becomes available.

See the [OTA guide](https://github.com/TreeFallSound/pi-gen-pistomp/blob/main/docs/OTA.md#opting-a-device-into-testing-or-unstable) for manual apt source setup.