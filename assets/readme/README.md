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
| `bank_qualitative` | Real final-test bank-only success and bank failure, with verified original samples |
| `risultati_per_oggetto` | Per-name ranking with sample counts |

Original SuperFlex panels are preserved; display versions change framing/labels, not geometry. Point projections retain all saved points. Examples illustrate behaviour rather than ground-truth accuracy.

```bash
python assets/readme/genera_figure.py
```

Requires NumPy, Matplotlib and Times New Roman. Final metrics come from `results/final/raw/`, with shared ranking-sample verification; development values and snapshots come from [figure inputs](../../results/readme_20261130/README.md). No predictions or confidence intervals are recomputed. [Style reference](STILE_POSTER.json).

Rebuild `bank_qualitative` with `python tools/render_bank_qualitative.py`; its [samples, selection and source checks](../../results/final/qualitative/README.md) are separate from the historical reconstruction examples. The panel is available as PNG, SVG and PDF and is also displayed in the current map.

The map adds two conceptual diagrams, `assets/map/view_bank` and `matcher_integration`, and a canonical-data plot, `calibration_loss`. Their SVG/PNG sources and `sources.json` distinguish illustration from measurement. `assets/map/render_figures.py` regenerates the SVGs and loss plot; diagram PNGs are rasterized from the SVGs. No model or calibration is rerun.
