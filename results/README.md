# Results and evidence

The [final result report](final/RESULTS.md) is authoritative for the evaluated view bank and score correction. It links raw summaries, tables, figures, environment and provenance.

| Evidence | Interpretation |
|---|---|
| [Final temporal test](final/RESULTS.md) | Bank top-1 46/99 versus latest 21/99; bias+D2 tracking IDF1 68.68% versus W0 73.12% |
| [Development data](readme_20261130/README.md) | Memory selection and reconstruction illustrations; not final-test evidence |
| [Full-video W0 regression](revisione_20261128/regressione_metriche_w0.json) | Historical evaluator check: IDF1 73.269735%, mPCL 70.465504%; a different scope from the temporal test |
| [Causal prefix regression](revisione_20261128/regressione_prefisso_reale.json) | 964 frames, 1,518 detections, final frame 3,600; diagnostic memory agrees with W0 |

Software regressions establish implementation properties, not scientific improvement. Historical result scopes must not be mixed with the final temporal test. The [protocol](../pipeline/PROTOCOLLO_VALUTAZIONE.md) defines targets, coverage and uncertainty; the [history](../docs/STORIA_E_PROVENIENZA.md) explains earlier designs.
