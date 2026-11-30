# README figure inputs and development evidence

Final results are maintained in [results/final](../final/RESULTS.md): raw evaluation summaries, verified tables, environment exports and run provenance. This directory contains the historical development material and selected point snapshots needed by the illustrated [project README](../../README.md).

| File | Purpose |
|---|---|
| [dati_figure.json](dati_figure.json) | Historical development values only; not a second copy of final test results |
| [varianti_sviluppo_7pct.csv](varianti_sviluppo_7pct.csv) | Eleven outputs in the initial development comparison |
| [Initial development report](fonti/sviluppo_7pct.txt) | Original sample, methods, intervals and limitations |
| [Extended development report](fonti/sviluppo_30pct.txt) | Corrected object-absence definition and 89-case comparison |
| [Memory history](fonti/storia_memorie.txt) | Adopted designs, tested variants and proposals |
| [SuperFlex example provenance](fonti/esempi_superflex.txt) | Selection and rendering of single-observation reconstructions |
| [Selected snapshots](fonti/tagliere_istantanee.npz) | Four chopping-board point memories, with common projection |
| [Snapshot provenance](fonti/tagliere_provenienza.json) | Original source hashes and derivation of the selected point data |
| [Source manifest](PROVENIENZA.json) | Included historical sources and canonical final-summary hashes |

Historical reports and numerical input keys retain their original language. English labels are applied during rendering. Source reports are preserved verbatim; their original local references do not provide navigation within this repository.

The [figure renderer](../../assets/readme/genera_figure.py) reads final ranking, tracking and per-object values directly from [canonical raw summaries](../final/raw/). It checks the common detection/candidate/target hash before plotting memory comparisons. Development percentages and intervals are the rounded values documented in the historical reports; no inference, bootstrap or new model selection is performed.

```bash
python tools/reproduce_results.py --check
python assets/readme/genera_figure.py
```

The first command verifies canonical final sources and tables with the standard library. The second requires NumPy, Matplotlib and the requested font; it redraws figures from those sources and the included snapshots. [Figure catalogue](../../assets/readme/README.md).
