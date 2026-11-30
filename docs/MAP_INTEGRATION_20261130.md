# Interactive map integration - 30 November 2026

Marco approved the second poster-map preview and requested its integration into `pipeline-finale`, preserving the historical map and the concurrent repository consolidation, with **no push**. Integration starts from local commit `b53fb8d`; the working tree was clean.

## Scope

The current map lives in [mappa_poster/](../mappa_poster/README.md). It presents inputs above the method and track output below it. The original Whareformer representation, frozen matcher and assignment procedure form a static grey context. The added geometry, view memory and score correction are interactive, with links to the ten memory designs and to the final evidence. Existing methods are attributed; system design and evaluation are distinguished from algorithmic invention.

The approved English content, Times New Roman typography, group colours and square shapes are retained. The final conclusion remains a full-width pale-blue band. Integration changes only image paths to reuse [existing README figures](../assets/readme/README.md), replaces the local-draft footer and adds a link to the historical map. It does not duplicate image or result data.

The complete [option-A map](../mappa_interattiva/README.md) remains at its original path, including approved comments, offline data and its local editor/server. The current poster map is static and needs no editing backend. Its GitHub code/evidence links target `pipeline-finale`; a public hosting address and QR verification remain pending.

## Repository alignment

The main README links to both current and historical maps. Architecture, current state and open publication tasks distinguish them. The additional dependency-free `tools/check_poster_map.cjs` runs in CI alongside the existing historical-map check. It checks content references, assets and displayed ranking confidence intervals and tracking values against the canonical CSV tables. The publication inventory includes the new map and checker.

All existing scientific code, tests, configurations, final results, figures, historical-map files and colleague contributions remain byte-identical to the integration base. Pre-existing changes are limited to the main README, architecture, three current-memory documents, CI workflow and publication inventory. No model parameters, selection criteria, evaluation protocol or reported results change.

## Verification

- Browser checks of the integrated map at 1600, 1440, 390 and 320 px: **84 concept selections and 24 enlarged figures**, no execution errors or horizontal overflow. Inputs and outputs have the required vertical order; cross-view links, concept fragments, Escape and the full-width conclusion work.
- Current-map checks: **21 interactive concepts, 24 source references and six figure references**, including agreement with the canonical ranking, confidence-interval and tracking tables.
- Historical-map checks: **39 nodes, 53 edges and 828 fields**; approved comments, offline copy, SVG, registry and local API pass without writes.
- Canonical result sources and **four CSV tables** verified without recomputing inference, metrics or bootstrap estimates.
- Full maintained pipeline/integration suite: **136 tests passed**, no errors, failures or skips. Geometry library: **11 tests passed**. Checks use the existing local CPU environment and original external author sources; the [verification receipt](../context/evidence/map_20261130/verification.json) records the outcomes.
- Repository link, Python syntax, inventory and preservation checks completed after the final editorial changes.

These are local structural and browser checks, not a fresh installation, a physical-phone test, a remote-data audit or public-site validation. No push, main merge, hosting configuration or QR publication is included.

Editorial follow-up requested by Marco: each section, diagram block and concept card now has a single title, without an introductory caption or subtitle. Necessary distinctions, such as a selected memory, an unadopted proposal or previous-frame state, are included in that title. Scientific content and the historical map remain unchanged.

Publication follow-up: Marco subsequently authorized the push. `pipeline-finale` was updated from `b53fb8d` to `e10dd78` and verified against GitHub; `main` remained at `b53fb8d`. This publishes the repository files, not a hosted map website. The earlier no-push instruction applied to preparation and was superseded by this explicit request.
