# README integration - 30 November 2026

The approved English README and poster-style figures were integrated on top of consolidated `pipeline-finale` at `29de68d3dc33a1a31e33ad682549494509b7c820`. The working tree was clean before integration. The colleague's code, configurations, tests, final result snapshot and documentation were preserved byte for byte.

The README now points to the four final configurations and the canonical `results/final/` summaries, tables, environment and provenance. The existing reproduction command verifies those tables. Figure rendering reads final metrics directly from the canonical raw summaries; `results/readme_20261130/` contains only development evidence, selected point snapshots and their provenance, rather than duplicate final summaries.

All six final source summaries used by the approved draft matched the consolidated snapshot byte for byte. All ten displayed PNGs remain identical to the approved figures after regeneration. Historical reports and original inputs retain their original language; README text and displayed annotations are English. The historical interactive map is unchanged and labelled accordingly.

Verification performed after integration:

- Pipeline and integration: **136 tests passed**, no failures, errors or skips.
- Geometry library: **11 tests passed**, no failures, errors or skips.
- Four canonical final CSV tables verified against their original summaries and source hashes.
- Map checks passed: 39 nodes, 53 edges, 828 fields; no writes.
- Existing source/configuration/test/document hashes compared with the integration base; only the root README and publication inventory are changed among pre-existing files.

Checks used the existing local CPU environment and external author sources. They are not a fresh installation, new inference, GPU validation or rerun of metric/bootstrap estimation. No scientific parameters, selection criteria or reported results changed. Publication remains pending; no push is part of this integration.
