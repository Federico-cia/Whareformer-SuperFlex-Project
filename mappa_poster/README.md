# Interactive research map

This map accompanies the poster and explains the final geometric view-memory system in English. It distinguishes the original, frozen Whareformer tracker from the geometry, memory and score-correction path built and evaluated in this project.

## Open the map

Open the [public interactive map](https://federico-cia.github.io/Whareformer-SuperFlex-Project/). For offline use, download or clone this repository, then open [index.html](index.html) in a browser. Keep the repository folders together: the map reuses the figures in [assets/readme/](../assets/readme/README.md). Local browsing works without a server or network connection; links to code and evidence on GitHub require internet access.

The public website was deployed and verified on 1 December 2026. [Print-ready poster QR codes](../assets/qr/README.md) link directly to the map and repository. A GitHub HTML file page still displays source rather than executing the map.

The [Pages workflow and maintenance instructions](../docs/PUBLIC_MAP.md) maintain public hosting from `pipeline-finale`.

## Explore

- **What we added:** inputs at the top, track output at the bottom. Grey blocks are inherited from Whareformer and remain static. Coloured blocks open explanations of observed geometry, D2 descriptors, view memory, geometric comparison, score correction and causal updates.
- **How the design changed:** all ten memory designs, grouped into reconstruction, fused points and separate view descriptors. The selected memory links directly to this history; proposals and unvalidated prototypes are identified.
- **What we learned:** geometric ranking under W0 and active corrected tracking are separate evaluations. Tables retain their denominators, uncertainty and temporal-test scope.

Use the coloured blocks, previous/next controls and contextual links to navigate. Figures can be enlarged and closed with Escape. Section and concept addresses use URL fragments, for example `index.html#method/memory` and `index.html#results/r4`.

## Evidence and preservation

The authoritative final data remain in [results/final/](../results/final/RESULTS.md); development evidence is linked from the [main README](../README.md#memory-development). This map is an editorial summary, not an additional experiment. D2, Whareformer and depth estimation are existing methods; the project contributes memory-system design, integration and evaluation.

The earlier [option-A map](../mappa_interattiva/README.md), including its approved fields and comments, remains unchanged at its original path. It documents the historical architecture, rather than the final lightweight method.

Checks: `node tools/check_poster_map.cjs` validates contents, sources, figures and table values against the canonical CSVs. `node tools/check_map.cjs` independently checks the preserved historical map. See [integration scope and verification](../docs/MAP_INTEGRATION_20261130.md).
