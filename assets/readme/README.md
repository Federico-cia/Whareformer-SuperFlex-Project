# README figures

Figures use the palette of the supplied `Whareformer_Poster_A0_Revisionato`: salmon `#D99694`, burgundy `#953734`, pale pink `#F2DCDB`, pale blue `#DBEEF4`, baseline blue `#377E9D`, bank green `#10A496`, and correction orange `#D96B4C`. Panels have square corners; title separators use "-". Figure typography is Times New Roman. GitHub controls the Markdown body font independently.

| Asset | Content and source |
|---|---|
| `copertina.png` / `.svg` | Compact project header; illustrative, no experimental data |
| `pipeline.png` / `.svg` | Current causal association pipeline |
| `protocollo.png` / `.svg` | Development and evaluated temporal test intervals |
| `superflex_tagliere_poster.png` / `.svg` | Chopping-board RGB, cloud and mesh, frame 3,608 |
| `superflex_rubinetto_poster.png` / `.svg` | Tap RGB, cloud and mesh, frame 4,092 |
| `fusione_tagliere.png` / `.svg` | Four saved fused-memory snapshots; common projection and scale |
| `scelta_memoria_sviluppo.png` / `.svg` | Corrected development comparison on 89 eligible returns |
| `ranking_test.png` / `.svg` | Test return ranking with stretch-bootstrap intervals |
| `tracking_test.png` / `.svg` | Test IDF1 and mPCL for W0, bias only and bias + D2 |
| `risultati_per_oggetto.png` / `.svg` | All 22 annotation names, with sample counts |

The original SuperFlex panels remain unchanged in `superflex_tagliere.png` and `superflex_rubinetto.png`. The displayed versions reframe those panels and replace labels without modifying geometry. PNGs preserve rendered typography across devices; SVG sources remain editable. Plot SVGs outline text; the point-cloud projections rasterize points for file size without filtering the sample.

With NumPy, Matplotlib and Times New Roman available, regenerate the five scientific figures from the repository root:

```bash
python assets/readme/genera_figure.py
```

The script reads final-test values directly from the canonical `results/final/raw/` summaries and verifies a shared ranking sample hash. Historical development values and selected point snapshots are in `results/readme_20261130/`; source keys and filenames retain their original language. No predictions or confidence intervals are recomputed. [Data and provenance](../../results/readme_20261130/README.md) - [Style reference](STILE_POSTER.json).
