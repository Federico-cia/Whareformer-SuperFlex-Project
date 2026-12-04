# Reproduction checks

Checks performed on 4 December 2026 against published commit `72ba4e5`; the historical experiment and its raw summaries are unchanged. This folder contains software/numerical validation, not new tracking experiments.

## Installation and real CPU execution

A new Python 3.11.9 virtual environment on Windows was populated from the supported CPU dependency versions; `pip check` reported no broken requirements. The [complete observed package list](requirements-lock-win-py311.txt) includes transitive dependencies. The Conda recipe delegates to the same pip files, but the Conda solver itself was not tested.

[Real CPU smoke check](cpu_smoke.json): original checkpoint, official feature bundle, source cloud blocks 0000/0001, W0 inference and lightweight view-bank replay through frame 1,400. The check covers **391 annotated frames and 642 observations**. Assignments match the original exported prefix; every available geometric distance matches exactly (maximum difference zero). Memory accepted 641 observations; one had no cloud. This validates installation and a small real downstream execution, not the complete evaluated prefix or upstream RGB/depth/alignment production.

The recorded invocation used clone-relative overrides to the final configuration; [smoke_cpu.yaml](../../configs/smoke_cpu.yaml) provides the same scientific settings with standard public input paths. Recipe hashes are included in the smoke record. See [installation and commands](../../docs/RIPRODUZIONE.md).

## Numerical results

- [Ranking](ranking.json): 18 comparisons passed, including cohort fingerprint, coverage, 99 return cases, 46/99 and 21/99 outcomes and published bootstrap intervals. All three geometric exports were read and verified by SHA-256.
- [Tracking](tracking.json): 15 comparisons passed for W0, separately fitted bias-only and bias+D2 predictions. Test IDF1/mPCL, counts and supported timescales match canonical summaries within 1e-8.
- [Calibration](calibration.json): original `fit`/`ce` functions were rerun on the full development/test exports. Coefficients match at the **six decimals reported in the README**. Maximum coefficient difference is 3.814e-7 for b; maximum loss difference is 3.595e-9, and accuracies are identical. The initial uniform 1e-8 coefficient comparison failed for b and w and is preserved in [the strict record](calibration_strict_initial.json). The reported-precision record reclassifies those same computed values explicitly; it is not another fit or a change to the original experiment. Python/package environments differ; no single cause of the last-digit difference was isolated.

The reevaluation tool uses 1e-8 for numerical metrics and six published decimals for fitted coefficients, retaining full values. This is numerical reproduction at the stated precision, not bitwise equivalence of complete new tracking runs. Re-fitting the original row-wise estimator may take tens of minutes on CPU.

## External products and qualitative evidence

The [external manifest](../final/external_data_manifest.json) identifies 193 depth archives, 193 alignment records, 193 source-cloud archives and 11 final run products. All eleven run products were downloaded and their SHA-256 matched both Drive metadata and original experiment receipts. Folder access was checked without signing in. The full depth collection was listed, not downloaded or recomputed.

The initial 15 alignment records were missing from the shared `alpha_beta/` folder. Portable copies were made from preserved originals (restored records for blocks 0000-0003), dropping only absolute RGB paths, and uploaded separately. Numerical fields remain unchanged. [Copy provenance](alignment_initial_provenance.json) records original/portable hashes; 7,156 alpha/beta pairs from available cloud observations were found in the corresponding source records. This is not a new alignment-accuracy test.

The [qualitative panel](../final/qualitative/README.md) uses real samples, with source hashes, chronological selection and D2 checks. Fifty-six consulted cloud archives were verified during selection. The renderer verifies distances before producing PNG, SVG and PDF.

## Software scope

[Pipeline/integration tests](tests.json): **137 passed**, no failures/errors/skips; the original Whareformer evaluator and reconstruction source were supplied. After the final tool changes, [two targeted tests](targeted_checks.json) passed, including a new check that coefficient rounding never relaxes metric tolerances. The separate geometric library suite passed **11 tests**. Both map checks and four canonical-table checks passed. No source weights, scientific method or final configuration was changed.

Full-prefix inference on the new environment, the complete raw-RGB GPU/renderer chain and installation on other operating systems remain unverified. Official provider links were taken from the pinned Whareformer README; this does not certify every external provider's future availability. Report-to-repository correspondence is checked after the report is finalized.
