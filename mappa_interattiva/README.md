# Historical option-A map

This preserved interactive artifact documents the superseded position-state architecture. For the final method, use the [public English map](https://federico-cia.github.io/Whareformer-SuperFlex-Project/) and [development history](../docs/STORIA_E_PROVENIENZA.md).

The historical data contain 39 nodes, 53 edges and nine fields per card. Original approved comments, layout, source identifiers and offline data are retained as evidence, including their original Italian wording. They are not current implementation instructions.

Open `index.html` for offline consultation. `Avvia mappa.cmd` or `node server.cjs` starts the local editor at `http://127.0.0.1:8767/mappa_interattiva/index.html`. Only the local service can save comments; it preserves backups and checks conflicting revisions. Node positions are browser-local and separate from content.

`contenuti.json` is authoritative; `contenuti.js` is its offline copy. `fonti.js` resolves historical references. References to retired prose point to its original Git snapshot. `node tools/check_map.cjs` checks the approved fields, SVG, registry and local API without writes. Do not treat successful checks as scientific validation of option A.
