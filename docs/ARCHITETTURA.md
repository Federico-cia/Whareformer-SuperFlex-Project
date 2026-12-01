# Code architecture

The supported entry point is `python -m pipeline --config configs/p01_01_finale.yaml`. It reproduces the evaluated prefix, not the complete video.

| Component | Responsibility |
|---|---|
| `pipeline/produzione_task.py`, `produzione_scala.py`, `produzione_nuvole.py` | RGB/depth tasks, affine alignment and object clouds |
| `pipeline/sections/whareformer.py` | Frozen baseline inference |
| `pipeline/memoria_leggera.py`, `sections/memoria.py` | Admission and causal view-bank replay |
| `pipeline/sections/correzione.py`, `contributi/` | Development-only calibration and attribution |
| `pipeline/sections/tracking.py` | Active association and post-assignment memory updates |
| `pipeline/sections/valutazione.py` | Tracking, conditional ranking and uncertainty |
| `pipeline/config.py`, `run.py`, `provenance.py`, `split.py` | Configuration, dependencies, receipts and split integrity |
| `integration_prototype/` | Shared implementations; original import paths retained |
| `tests/`, `SuperFlex/tests/` | Maintained regression tests |
| `results/final/` | Immutable run summaries and derived tables |
| `mappa_poster/`, `assets/` | Current map, figures and print-ready QR files |
| `mappa_interattiva/`, `context/` | Historical artifact and evidence |
| `data/`, `runs/` | Local inputs/outputs excluded from Git |

Stages declare their inputs, configuration and source dependencies. Schema-2 `FATTO.json` receipts verify products and transitive dependencies before reuse. `--controlla` plans without writes; `--rifai` preserves earlier outputs. Revised code is not retroactively attributed to an old receipt.

Scientific modules retain their original locations to preserve imports and provenance. The folder name `integration_prototype` does not define the current method. See the [stage reference](../pipeline/README.md), [evaluation protocol](../pipeline/PROTOCOLLO_VALUTAZIONE.md) and [reproduction commands](RIPRODUZIONE.md).
