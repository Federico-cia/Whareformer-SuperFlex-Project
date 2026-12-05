# Final results: P01_01

The view bank improves geometric ranking on eligible returns. The tested external correction reduces tracking IDF1. These conclusions concern different evaluations.

[Raw summaries](raw/) - [CSV tables](tables/) - [Run figures](figures/) - [Environment](environment/) - [Provenance](provenance.json)

| Main visual evidence | Source and interpretation |
|---|---|
| [Return-ranking plot](../../assets/readme/ranking_test.png) | [Ranking table](tables/reidentification_test.csv); 99 eligible observations, stretch-bootstrap intervals |
| [Tracking plot](../../assets/readme/tracking_test.png) | [Tracking table](tables/tracking_test.csv); active W0, independently refitted bias and bias + D2 |
| [Real bank success and failure](../../assets/readme/bank_qualitative.png) | [Samples and selection](qualitative/README.md); two fixed-W0 diagnostic examples, not a tracking comparison |

These figures are also available in the [interactive results view](https://federico-cia.github.io/Whareformer-SuperFlex-Project/#results/r2). Rebuild commands are in the [reproduction guide](../../docs/RIPRODUZIONE.md).

## Evaluated scope

| Quantity | Scope |
|---|---|
| Processed prefix | Blocks 0–192; final frame 87,915 |
| Development / temporal test | Blocks 0–118 / 119–192; boundary frame 52,741 |
| Test size | 11,953 annotated frames; 38,015 observations |
| Prefix cloud availability | 95,799/99,209 = 96.56% |
| Eligible test ranking | 30,519/38,015 = 80.28% |
| Excluded test observations | 7,496 with unmatched or geometrically unavailable target |

This is not the full video, which extends through block 215. The run consumes preproduced DA `source` geometry. It uses lightweight admission and a D2 view bank without forgetting, not fusion/ICP or fresh depth production.

## Geometric return ranking

Return means annotation-name absence across all tracks for >2 s, with the target among at least two geometrically valid candidates. All memories use identical detections, candidates and targets.

| Memory | Correct target ranked first | 95% stretch-bootstrap CI | Top-1 over all eligible test detections |
|---|---:|---:|---:|
| View bank, selected on development | **46/99 = 46.5%** | 36.4–56.8% | 46.5% |
| Latest view | 21/99 = 21.2% | 12.1–31.7% | **54.9%** |
| Bank + latest | 46/99 = 46.5% | 36.4–56.8% | 50.4% |

Uniform-candidate chance is approximately 2.6%. Intervals use 2,000 bootstrap draws over 31 eligible stretches; detections are dependent. No paired interval for the difference is available. The observed bank–latest difference is 25.25 percentage points; equal bank/bank+latest aggregates do not establish equivalence.

Immediate continuity dominates the aggregate, favouring the latest view. Beyond 60 s the bank retrieves only 7/26 targets. Exploratory object-macro accuracy is 27.85%, versus detection-weighted 46.48%, showing heterogeneity without a demonstrated causal explanation.

## Active tracking

| Method | IDF1 | mPCL | Δ IDF1 from W0 | Δ mPCL from W0 |
|---|---:|---:|---:|---:|
| W0 | **73.12%** | 56.47% | — | — |
| Independently refitted bias | 71.07% | **57.67%** | −2.05 pp | +1.20 pp |
| Bias + D2 | 68.68% | 55.84% | −4.44 pp | −0.63 pp |

Bias + D2 does not improve W0. Bias-only is independently fitted, so it does not isolate distance at fixed bias. Tracking confidence intervals are unavailable. Test mPCL retains prior history, with 117/145 supported timescales; unsupported scales contribute zero.

Development fits: `b = −0.619513`, `w = 14.661816`; bias-only `b = −1.046264`. Networks remain frozen. P01_01 was training data for Whareformer: this evaluates our temporal development/test choices, not unseen-video generalization. Names are identity proxies and ranking targets are retrospective W0 diagnostics. First appearances have infinite gap in code; their possible inclusion cannot be quantified from the available extract. [Protocol](../../pipeline/PROTOCOLLO_VALUTAZIONE.md).

## Cost and reproducibility

Recorded stages: W0 119.1 s; bank replay 13,035.8 s; active bias+D2 14,211.9 s; bias-only 14,640.7 s. These include reading/export and exclude cloud production; they are not a controlled speed benchmark. The bank contains 3,457 views, at most 685 on one track.

The original extraction checked 24 local products and omitted 11 external JSONL products. Those eleven are now linked with sizes and SHA-256 in the [external manifest](external_data_manifest.json), downloaded and verified against original receipts; [numerical reevaluation](../reproduction/README.md) reproduces the reported metrics and the fitted coefficients at published precision. The original extraction metadata remains unchanged. [Provenance](provenance.json) records hashes and missing products. Environment exports preserve observed versions without personal prefixes. The original provenance checks do not rerun inference or metrics. Subsequent CPU installation, small real inference, metric/bootstrap recomputation and their limits are recorded separately in the [reproduction checks](../reproduction/README.md).

```bash
python tools/reproduce_results.py --check
python tools/reproduce_results.py
```

These standard-library commands verify or regenerate four tables from original summaries; they do not themselves recompute metrics. For the latter, use `tools/reevaluate_results.py` with the external products. [Manifest mapping](manifest.json) records configuration-path substitutions. [Reproduction guide](../../docs/RIPRODUZIONE.md).
