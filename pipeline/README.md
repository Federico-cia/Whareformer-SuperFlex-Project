# Pipeline reference

Run `python -m pipeline --config <file>` from the repository root. External data are required for inference; they are not downloaded implicitly. Start with the [method](../docs/METODO.md) and [results](../results/final/RESULTS.md).

| Stage | Required input | Main product |
|---|---|---|
| `ingressi` | Author features, checkpoint and source, or an acquired bundle | Verified bundle |
| `profondita` | RGB, VISOR, mapping and cameras | DA depth maps; GPU |
| `scala` | Depth, masks, scene mesh and poses | Affine alignment parameters |
| `nuvole` | Aligned depth and masks | `source` clouds and D2 samples |
| `whareformer` | Bundle | W0 assignments, candidates and logits |
| `memoria` | W0 observations and geometry | Causal geometric-distance export |
| `correzione` | Memory export and split boundary | Development-fitted coefficients |
| `tracking` | Bundle, geometry and coefficients | Causally corrected tracks |
| `valutazione` | Predictions and exports | Test tracking/ranking metrics and intervals |
| `figure` | Compatible comparison results | Comparative plots |
| `tavole` | Full point-memory snapshots | Historical reconstruction diagnostics |

The final configuration uses a view bank with lightweight admission. Fused output `memoria` and reconstruction tables require `memoria.accettazione=completa`; they are distinct from the final descriptor path.

```bash
python -m pipeline --config configs/p01_01_finale.yaml --controlla
python -m pipeline --config configs/p01_01_finale.yaml
python -m pipeline --config configs/p01_01_finale.yaml --rifai valutazione
```

Use the four [final configurations](../configs/README.md) in the [documented reproduction order](../docs/RIPRODUZIONE.md). `--imposta key=value` overrides one setting. Scientific configuration keys retain their implementation names.

Each stage records products and `FATTO.json` under `runs/<name>/<stage>/`. `run.riusa` accepts only compatible verified outputs; `--rifai` retains the previous folder. Current receipts verify configuration, code, environment and recursive inputs. Source edits, including docstrings, change provenance hashes.

The first frame of block 119 fixes the test boundary. Memory is selected on development; `ultima_vista`, `banco_recente` and fused memory remain declared comparisons. The bias-only estimator is separately fitted, not an ablation at fixed bias. [Exact protocol](PROTOCOLLO_VALUTAZIONE.md).
