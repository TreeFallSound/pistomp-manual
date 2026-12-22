---
title: All Plugins
extraCss: plugin-index.css
wide: true
eleventyNavigation:
  key: plugins-all
  parent: plugins-section
  title: All Plugins
  order: 0
---

# All Plugins

Every LV2 plugin available on pi-Stomp: {{ plugins.length }} in total. Filter by name or category — this is a raw index, not editorial. The **Usage** column shows how often the plugin appears in shared pedalboards; a blank means unseen. Licenses are [SPDX identifiers](https://spdx.org/licenses/). The full notices and license texts are in [THIRD_PARTY_LICENSES.md](https://github.com/TreeFallSound/pi-gen-pistomp/blob/main/THIRD_PARTY_LICENSES.md). For curated picks, see the editorials: [Gain & Drive]({{ '/plugins/gain-drive/' | url }}), [Amp & Tone]({{ '/plugins/amp-tone/' | url }}), [Delay & Reverb]({{ '/plugins/delay-reverb/' | url }}), [Modulation & Filter]({{ '/plugins/modulation-filter/' | url }}), [Instruments & Looping]({{ '/plugins/instruments-looping/' | url }}). To go from a sound in your head to a saved board, see [Choosing Pedals]({{ '/plugins/choosing-pedals/' | url }}).

<div class="plugin-index" id="plugin-index">
  <div class="plugin-index-controls">
    <input type="search" id="plugin-search" placeholder="Search by name, category, or author…">
    <select id="plugin-category-filter">
      <option value="">All categories</option>
    </select>
  </div>
  <!-- Kept out of site search: the table is 56% of the index by word count and
       swamps the editorials. Use the filter above it to find a plugin by name. -->
  <table id="plugin-table" data-pagefind-ignore>
    <thead>
      <tr>
        <th>Name</th>
        <th>Categories</th>
        <th>Usage</th>
        <th>Author</th>
        <th>License</th>
        <th>Version</th>
        <th>Source</th>
      </tr>
    </thead>
    <tbody>
      {%- for plugin in plugins %}
      <tr data-name="{{ plugin.name | lower }}" data-categories="{{ plugin.categories | join(',') }}" data-maintainer="{{ plugin.maintainer or '' }}" data-usage="{{ pluginsSeen[plugin.uri] or 0 }}">
        <td>
          <span class="plugin-name">{{ plugin.name }}</span>
          {%- if plugin.comment %}
          <div class="plugin-comment-wrap">
            <div class="plugin-comment">{{ plugin.comment }}</div>
            {%- if plugin.commentTruncated %}
            <button type="button" class="plugin-comment-more" popovertarget="comment-{{ loop.index }}">More</button>
            <div id="comment-{{ loop.index }}" popover class="plugin-comment-popover">
              <button type="button" class="plugin-comment-popover-close" popovertarget="comment-{{ loop.index }}" popovertargetaction="hide" aria-label="Close">×</button>
              <strong>{{ plugin.name }}</strong>
              <p>{{ plugin.comment }}</p>
            </div>
            {%- endif %}
          </div>
          {%- endif %}
        </td>
        <td data-label="Categories">{% if plugin.categories.length %}{{ plugin.categories | join(', ') }}{% else %}—{% endif %}</td>
        <td data-label="Usage" class="plugin-usage">{% if pluginsSeen[plugin.uri] %}{{ pluginsSeen[plugin.uri] }}{% else %}—{% endif %}</td>
        <td data-label="Author">{{ plugin.maintainer or '—' }}</td>
        <td data-label="License">{{ plugin.license or 'None stated' }}</td>
        <td data-label="Version">{{ plugin.version or '—' }}</td>
        <td data-label="Source">{% if plugin.source %}<a href="{{ plugin.source }}" aria-label="Source code of {{ plugin.name }}">Source</a>{% else %}—{% endif %}</td>
      </tr>
      {%- endfor %}
    </tbody>
  </table>
  <p id="plugin-empty-state" hidden>No plugins match.</p>
</div>

<script>
(function () {
  var table = document.getElementById('plugin-table');
  var rows = Array.prototype.slice.call(table.tBodies[0].rows);
  var search = document.getElementById('plugin-search');
  var categoryFilter = document.getElementById('plugin-category-filter');
  var emptyState = document.getElementById('plugin-empty-state');

  var categories = new Set();
  rows.forEach(function (row) {
    row.dataset.categories.split(',').forEach(function (c) {
      if (c) categories.add(c);
    });
  });
  Array.from(categories).sort().forEach(function (c) {
    var opt = document.createElement('option');
    opt.value = c;
    opt.textContent = c;
    categoryFilter.appendChild(opt);
  });

  function applyFilter() {
    var q = search.value.trim().toLowerCase();
    var cat = categoryFilter.value;
    var visibleCount = 0;
    rows.forEach(function (row) {
      var rowCategories = row.dataset.categories.toLowerCase().split(',');
      var matchesText = !q ||
        row.dataset.name.toLowerCase().indexOf(q) !== -1 ||
        row.dataset.categories.toLowerCase().indexOf(q) !== -1 ||
        row.dataset.maintainer.toLowerCase().indexOf(q) !== -1;
      var matchesCat = !cat || rowCategories.indexOf(cat.toLowerCase()) !== -1;
      var visible = matchesText && matchesCat;
      row.hidden = !visible;
      if (visible) visibleCount++;
    });
    emptyState.hidden = visibleCount !== 0;
  }

  search.addEventListener('input', applyFilter);
  categoryFilter.addEventListener('change', applyFilter);
})();
</script>
