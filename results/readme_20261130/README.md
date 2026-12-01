# Development evidence and figure inputs

This directory contains development comparisons and selected snapshots. [Final test results](../final/RESULTS.md) have a separate authoritative location.

| Data | Purpose |
|---|---|
| [dati_figure.json](dati_figure.json) | Historical development values |
| [varianti_sviluppo_7pct.csv](varianti_sviluppo_7pct.csv) | Eleven initial memory outputs |
| [Initial source report](fonti/sviluppo_7pct.txt) | Original sample, methods and limits |
| [Extended source report](fonti/sviluppo_30pct.txt) | Corrected object-return definition and 89-case comparison |
| [Snapshot data](fonti/tagliere_istantanee.npz) | Four saved chopping-board memories |
| [Snapshot provenance](fonti/tagliere_provenienza.json) | Original hashes and data selection |
| [Manifest](PROVENIENZA.json) | Included sources and canonical-summary hashes |

Original source extracts remain verbatim as evidence; their local paths and language are not repository navigation. The [English development account](../../docs/STORIA_E_PROVENIENZA.md) explains the findings.

`python assets/readme/genera_figure.py` redraws figures using NumPy, Matplotlib and Times New Roman. Final values are read directly from canonical raw summaries, with a shared-sample hash check. It does not rerun inference, bootstrap estimation or selection. [Figure catalogue](../../assets/readme/README.md).
