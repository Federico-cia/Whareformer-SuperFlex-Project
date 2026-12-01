# Shared tracking and geometry implementations

These modules support the [current pipeline](../pipeline/README.md). Their original paths are retained for imports and experiment provenance; the directory name does not imply that the final method uses every historical runner.

| Modules | Role |
|---|---|
| `tracking_inputs` | Observation bundles and frozen tracker construction |
| `frame_coordinator`, `geometry_matcher`, `shape_adapter` | Assignment before updates; external logit correction |
| `point_memory_pipeline` | D2 descriptors and memory interface |
| `point_memory`, `scene_geometry` | Geometry validity/utilities and fused-memory comparisons |
| `tracking_evaluation` | Original metrics and declared test-time restriction |
| `analyze_point_memory_export` | Retrospective diagnostic target matching |

Final lightweight admission and bank publication live in `pipeline/memoria_leggera.py`, `pipeline/sections/memoria.py` and `pipeline/sections/tracking.py`.

Point-memory replay/rendering, visibility diagnostics, SuperFlex workers, enrichment frontends and older calibration runners belong to [historical comparisons](../docs/STORIA_E_PROVENIENZA.md). They are not a sequence to execute for the final method. Retired code remains in `context/archive/` for provenance.

For installation, external source paths and maintained tests, use the [reproduction guide](../docs/RIPRODUZIONE.md). The authors' neural architectures are not redefined or retrained here.
