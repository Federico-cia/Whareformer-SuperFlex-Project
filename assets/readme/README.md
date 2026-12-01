# Research figures

PNG files preserve typography across devices; SVG sources remain editable. Times New Roman, square panels and the poster palette are used consistently.

| Figure | Purpose |
|---|---|
| `copertina` | Illustrative project header |
| `pipeline` | Causal geometry integration |
| `protocollo` | Development and temporal-test scope |
| `superflex_tagliere_poster`, `superflex_rubinetto_poster` | Single-observation reconstruction examples |
| `fusione_tagliere` | Four saved fused memories under common projection |
| `scelta_memoria_sviluppo` | Corrected 89-return development comparison |
| `ranking_test`, `tracking_test` | Final ranking and active tracking |
| `risultati_per_oggetto` | Per-name ranking with sample counts |

Original SuperFlex panels are preserved; display versions change framing/labels, not geometry. Point projections retain all saved points. Examples illustrate behaviour rather than ground-truth accuracy.

```bash
python assets/readme/genera_figure.py
```

Requires NumPy, Matplotlib and Times New Roman. Final metrics come from `results/final/raw/`, with shared ranking-sample verification; development values and snapshots come from [figure inputs](../../results/readme_20261130/README.md). No predictions or confidence intervals are recomputed. [Style reference](STILE_POSTER.json).
