# Geometric View Memory for Whareformer

**Marco Lazzeri and Federico Ciacio** - Computer Vision project, Bocconi University

**[Explore the interactive map - method, memory evolution and results](https://federico-cia.github.io/Whareformer-SuperFlex-Project/)**

![Geometric view memory for Whareformer - shape-based association in egocentric video.](assets/readme/copertina.png)

[Overview](#overview) - [Interactive map](#interactive-map) - [Method](#method) - [Memory development](#memory-development) - [Evaluation](#evaluation) - [Results](#results) - [Reproduction](#reproduction) - [Limitations](#limitations) - [Repository](#repository)

## Overview

This project investigates whether observed 3D shape provides useful evidence for object association in long egocentric videos. We extend pretrained [Whareformer](https://github.com/JacobChalk/Whareformer), which associates objects through appearance and 3D position, with a causal memory of geometric view descriptors. All neural networks remain frozen.

The final representation is a **view bank**: each track stores descriptors of individual observations, and a query is compared with its closest stored view. On the evaluated temporal test, the bank ranks the target track first for **46/99 eligible returns (46.5%)**, compared with **21/99 (21.2%)** for the latest view alone. However, the fitted geometric score correction reduces tracking IDF1 from **73.12% to 68.68%**. The experiments therefore distinguish the discriminative value of shape memory from the effectiveness of the tested integration.

**Evaluation scope:** one video, P01_01, through frame 87,915. The test is a held-out temporal segment of a video used to train Whareformer. It evaluates our memory and calibration choices within that video, rather than generalization to unseen videos. Target identities follow annotation names.

## Interactive map

The [interactive research map](https://federico-cia.github.io/Whareformer-SuperFlex-Project/) separates the original tracker from our additions, follows the ten memory designs and explains how `b,w` are fitted and applied. Its results view brings together quantitative tables, plots and real view-bank successes and failures, with links to their evidence. [Poster QR codes](assets/qr/README.md) are available as SVG and PNG; their URLs are unchanged. For offline use, open [mappa_poster/index.html](mappa_poster/index.html) in a clone; [map guide](mappa_poster/README.md).

## Method

![Geometry extraction, comparison with previous-frame view banks, score correction, assignment and subsequent memory update.](assets/readme/pipeline.png)

### Geometry and view descriptors

Object point clouds are obtained from RGB frames, VISOR masks and Depth Anything depth estimates, using EPIC-Fields cameras and scene geometry. An affine transformation aligns monocular depth to the scene reference for each frame: `depth_scene ≈ α · depth_DA + β`. Valid object pixels are then backprojected. EPIC-Fields units are not certified in metres.

Each cloud is represented by a D2 shape descriptor. We select **1,024 points by deterministic farthest-point sampling**, centre the sample, normalize its RMS radius, and sort **16,384 sampled point-pair distances**. Descriptor distance is the mean absolute difference between the two sorted vectors. This construction removes translation, rotation and absolute scale; it remains sensitive to visibility and partial surface coverage.

The final run uses all valid DA pixels (`source`). Earlier paired DA/MoGE experiments used their common valid pixels (`common`); results from these preprocessing policies are kept separate.

### Causal view memory

For each track, the bank retains at most one accepted descriptor every **0.5 s**, without forgetting. Query-to-track distance is the minimum distance to that bank. Lightweight admission checks require a valid cloud and sufficient support; descriptor publication also depends on the configured update gate. These checks do not independently verify identity.

Every detection in frame `t` reads the memory available before that frame. Accepted views are inserted **after assignment** and become available at `t+1`. Diagnostic replay follows W0 associations; active tracking updates memory along its own predicted associations. The final lightweight path uses neither ICP registration nor point-cloud fusion.

### Whareformer integration and calibration

The initial integration linked observations to geometry through calibrated score correction. The pilot used two recent SuperFlex views per oracle-associated track, with 66 exported examples split chronologically into 53 training and 13 validation rows. The final pipeline reuses the supplied `fit` and `ce` functions, but refits them on the selected DA view bank; the pilot rows are not final training or test data. [Estimator provenance](contributi/federico_calibrazione_bw_20261128/LEGGIMI.md).

Geometry enters **before Whareformer's original softmax and assignment**, through an inference-time adapter around the frozen matcher. Detection keys and actual candidate track IDs align the geometric-distance matrix with the original logits. This changes association scores during tracking, rather than relabelling completed tracks afterwards:

```text
z′ = z + m · (b − w · d)
```

Here `d` is the distance produced by the memory, and `m=1` marks a valid geometric comparison. Bias `b` is a shared offset for valid pairs; it can be positive or negative. Weight `w` sets the penalty per unit distance; `w ≥ 0` prevents rewarding larger shape mismatches. New Track and pairs without geometry receive no direct correction.

With the fitted `b = −0.619513` and `w = 14.661816`, every valid pair loses score, even at zero distance. Larger distances strengthen the penalty and can redirect assignment to another track or New Track. Partial views or depth errors can also increase distance, so rejecting a correct match may fragment identities. These are **logit shifts before softmax**, not proportional changes in probability.

| Calibration step | Final implementation |
|---|---|
| Examples | W0 candidate logits, view-bank distances and validity masks; 54,389 development rows |
| Targets | Development-only annotation-name-to-track matching; target candidate if present, otherwise New Track |
| Learned parameters | Only `b,w`; neural network weights stay frozen |
| Objective | Mean corrected-softmax cross-entropy + L2 regularization 0.001; L-BFGS-B, `w ≥ 0` |
| Numerical scaling | Optimize `u = w · s`, where `s` is the median positive development distance; penalize `b² + u²` |
| Evaluation | Separate temporal test; independently refitted bias-only control and full causal tracking |

**L-BFGS-B** is the numerical optimizer: it iteratively adjusts the scalar coefficients to minimize the stated objective while respecting parameter bounds. Here it enforces `w ≥ 0`; `b` is unrestricted. Fitting uses development data only, and the coefficients stay fixed during test.

The original assignment procedure receives the corrected logits. Its predicted assignments then determine memory updates for the next frame, so active correction can change both future candidates and stored views. Diagnostic replay retains W0 assignments. [Full fitting procedure and offline diagnostics](docs/METODO.md#calibration-data-and-objective).

Implementation: [view memory](pipeline/memoria_leggera.py), [calibration](pipeline/sections/correzione.py), [tracking](pipeline/sections/tracking.py). The [evaluation protocol](pipeline/PROTOCOLLO_VALUTAZIONE.md) specifies target construction and metric conventions.

## Memory development

The initial plan was to reconstruct a persistent object shape with SuperFlex and use it to improve association. Development moved through learned admission, position-dependent states and point-cloud fusion before selecting separate view descriptors. The change addressed two observed difficulties: persistent surface duplicates after motion, and the mismatch between a partial query and an accumulated shape.

The table records all memory designs, including proposals that were not adopted. These stages are not a controlled factorial study; numerical comparisons are reported separately below.

| Design | Representation | Evidence and subsequent decision |
|---|---|---|
| **1. Two-view SuperFlex FIFO** | The two latest meshes per oracle-associated track; minimum D2 distance | Initial calibration pilot on 66 examples. Preserved as a historical experiment. |
| **2. Single shape with learned admission** | Register observations, verify admission, accumulate weighted points | Implemented prototype; admission reliability on real video remained unvalidated. |
| **3. Position-state memory, option A** | Separate position states, reprojection checks and a persistent shape | Discontinued because of architectural complexity and difficult error recovery. |
| **4. Fused point memory** | Object-centred points, camera-pose initialization, ICP/global registration and DenStream-style point weights | Motion could leave persistent confirmed duplicates; fused-shape D2 performed poorly in the extended comparison. |
| **5. Visibility-aware point memory** | `depth` and `mask` variants count observed versus expected visibility | Retained as reconstruction diagnostics; excluded from the final association path. |
| **6. Confirmation and forgetting variants** | Delayed confirmation, faster decay, weight caps, object-frame clocks, registration threshold and top50 output | Some variants removed duplicates, but separate-view descriptors achieved better overall development ranking. |
| **7. Latest view** | D2 of the most recent observation | Strong reference for immediate continuity; weaker on eligible returns. |
| **8. View bank - selected** | Separate key-view descriptors; minimum distance; no forgetting | Selected on development returns and fixed before the temporal test. |
| **9. Bank + latest view** | Minimum over the bank and the most recent observation | Retained as an ablation; not selected retrospectively from test results. |
| **10. Descriptor bank with appearance-style forgetting** | Proposed `FeatureDenStream` clustering of D2 descriptors | Not adopted: forgetting could discard old views needed after long absences. |

### Reconstruction diagnostics

![Single-view SuperFlex example: RGB, observed cloud and reconstructed mesh for a chopping board.](assets/readme/superflex_tagliere_poster.png)

*Single-observation output, frame 3,608. Cloud and mesh use the same view and scale. The example documents reconstruction behaviour, not 3D accuracy or tracking performance. [Selection procedure and provenance](results/readme_20261130/fonti/esempi_superflex.txt).*

<details>
<summary>Additional SuperFlex example</summary>

![Single-view SuperFlex example for a tap at frame 4,092.](assets/readme/superflex_rubinetto_poster.png)

Examples were selected in hash order without quality filtering; they do not represent the full dataset or isolate reconstruction errors.

</details>

![Four fused chopping-board memories at the same frame and update, using common projection and scale.](assets/readme/fusione_tagliere.png)

*Development snapshots under identical W0 associations, frame 4,894, update 1,200. All saved points are shown: dark blue denotes confirmed points; light blue denotes tentative points. Forgetting changes the retained surface, but visual cleanup alone does not establish better association. [Snapshot provenance](results/readme_20261130/fonti/tagliere_provenienza.json).*

### Experiments behind the final choice

The initial replay used **8,106 clouds** and **7,176 common eligible detections**, approximately 7% of the video’s observations. Latest-view and view-bank descriptors achieved 90.6% and 76.4% overall top-1 ranking, versus 46.7% for the fused reference. However, 7,088/7,176 cases followed a target-track observation within 2 s: the aggregate mainly measured short-term continuity.

[All initial variants and their interpretation](docs/STORIA_E_PROVENIENZA.md#evidence-behind-selection).

The extended replay used **39,938 clouds** and also tested **τ = 0.95 + object clock y = 60**. Inspection showed that 89.7% of 845 apparent track returns occurred while the same annotation name had been observed on another track within 2 s. We therefore corrected the definition to **absence of the object name across all tracks**. This correction was made after inspecting development data and before the final test.

![Development ranking on 89 eligible object returns: fused memory 11.2%, latest view 23.6%, view bank 38.2%.](assets/readme/scelta_memoria_sviluppo.png)

On the corrected **89 eligible returns**, the bank achieved **38.2%**, latest view **23.6%**, and fused memory **11.2%**; uniform-candidate chance was 6.6%. Historical intervals resample cases, rather than the stretches used in the final test. Other fused variants were not reevaluated under the corrected definition. These results motivated the bank selection; they are development evidence, not final test results. [Extended analysis](results/readme_20261130/fonti/sviluppo_30pct.txt).

## Evaluation

![Temporal protocol: development blocks 0–118 and evaluated test blocks 119–192, with tracker history retained.](assets/readme/protocollo.png)

| Quantity | Evaluated scope |
|---|---|
| Memory selection | Development blocks 0–55 |
| Calibration | Blocks 0–118; frames < 52,741 |
| Temporal test | Blocks 119–192; frames 52,741–87,915 |
| Processed prefix | 29,617 annotated frames; 99,209 observations |
| Cloud availability, prefix | 95,799 / 99,209 = **96.56%** |
| Tracking test | 11,953 annotated frames; **38,015 observations** |
| Eligible geometric ranking, test | 30,519 / 38,015 = **80.28%** |
| Eligible returns, test | **99 detections in 31 stretches**, object absent > 2 s |

Ranking requires the target among at least two candidates with valid geometric distances. The 7,496 excluded test observations have an unmatched or geometrically unavailable target. Cloud availability and ranking eligibility therefore measure different coverage conditions.

Ranking targets use a retrospective name-to-track matching of W0 on the processed prefix. Calibration targets are constructed separately from development data only. Name-based targets are proxies for identity, rather than independent annotations of persistent physical instances. Final ranking intervals use **2,000 stretch-level bootstrap samples**, with fractional credit for exact ties.

**IDF1 (identity F1)** measures identity preservation across observations: it balances identity precision and recall after globally matching predicted tracks to annotated identities. Fragmenting one object into multiple tracks or confusing different objects lowers the score.

**mPCL (mean Percentage of Correct Locations)** measures 3D localization over time: a query is correct when the tracked location is within **30 cm** of the reference; a missing track counts as incorrect. Correct-location percentages are averaged across temporal offsets. This is spatial localization, not D2 shape similarity. **Higher is better for both metrics.**

Our evaluation restricts observations and localization queries to the temporal test while retaining pre-test history. Unsupported mPCL timescales contribute zero under the original convention. These temporally restricted values should not be compared directly with full-video scores.

## Results

### Geometric ranking

![Test return ranking for the view bank, latest view and bank plus latest view, with 95% confidence intervals.](assets/readme/ranking_test.png)

| Memory | Return top-1 | 95% CI | All eligible test detections |
|---|---:|---:|---:|
| **View bank - selected** | **46/99 = 46.5%** | 36.4–56.8% | 46.5% |
| Latest view | 21/99 = 21.2% | 12.1–31.7% | **54.9%** |
| Bank + latest view | 46/99 = 46.5% | 36.4–56.8% | 50.4% |
| Uniform-candidate chance | 2.6% expected | — | 2.6% expected |

All three memories share the same detection/candidate/target hash. The observed bank–latest-view difference on returns is **25.25 percentage points**; a paired confidence interval for that difference was not computed. Equal aggregate scores for the two bank variants do not establish equivalent decisions.

Returns account for only **0.324%** of eligible detections. Overall accuracy is consequently dominated by recent observations, where latest-view matching is stronger:

| Object absence | Detections | View bank | Latest view |
|---|---:|---:|---:|
| ≤ 2 s | 30,420 | 46.5% | **55.0%** |
| > 2 s and ≤ 60 s | 73 | **53.4%** | 26.0% |
| > 60 s | 26 | **26.9%** | 7.7% |

The long-gap result is **7/26 successes**. Across all eligible detections, bank top-3 is **73.74%** and distance AUC is **0.8506**; neither is a tracking metric or a return-only result.

<details>
<summary>Per-object analysis</summary>

![View-bank top-1 for all 22 annotation names, with sample counts.](assets/readme/risultati_per_oggetto.png)

Detection-weighted top-1 is **46.48%**, compared with an exploratory equal-name mean of **27.85%** across 22 names; no interval was estimated for the latter. Four names account for 73.62% of detections. This heterogeneity does not identify a single failure mechanism. [Full per-object table](results/final/tables/per_object_test.csv).

</details>

### Qualitative view-bank examples

![Real final-test queries, nearest earlier target-bank views, latest target views and geometric candidate distances.](assets/readme/bank_qualitative.png)

*The first bank-only success and first bank failure in chronological order among the 99 eligible returns, with no visual-quality filtering. Both are spatula observations. All 1,024 points in each original normalized FPS sample are shown with common axes and scale. The displayed target distances are recomputed from the earlier stored samples and match the original exports. Candidate labels refer to the latest annotation name on each W0 track; target IDs use retrospective name-to-track matching. These two examples illustrate geometric ranking, not representative performance or tracking improvement. [Source samples and selection](results/final/qualitative/README.md). [Vector PDF](assets/readme/bank_qualitative.pdf).*

### Active tracking

![Test IDF1 and mPCL for W0, separately fitted bias-only correction, and bias plus D2.](assets/readme/tracking_test.png)

| Method | IDF1 ↑ | mPCL ↑ |
|---|---:|---:|
| **W0** | **73.12%** | 56.47% |
| Refit bias only | 71.07% | **57.67%** |
| Bias + D2 | 68.68% | 55.84% |

The fitted distance correction reduces IDF1 by **4.44 percentage points** and mPCL by **0.63 points** relative to W0. Bias-only and bias-plus-distance models have different fitted intercepts; their difference does not isolate the effect of distance at fixed bias. Tracking confidence intervals are unavailable. The test supports **117 of 145 mPCL timescales**; the remaining 28 contribute zero.

The fit gives `b = −0.619513` and `w = 14.661816`; bias-only gives `b = −1.046264`. With nonnegative distances, the correction is negative on valid pairs, while the new-track candidate receives no direct penalty. This may contribute to altered track creation, but the experiments do not establish a causal explanation for the tracking loss. Lower development cross-entropy did not translate into better test association.

[Result files and provenance](results/final/RESULTS.md) - [Ranking CSV](results/final/tables/reidentification_test.csv) - [Tracking CSV](results/final/tables/tracking_test.csv).

## Reproduction

### Verify the published result tables

```bash
python tools/reproduce_results.py --check
```

This standard-library check verifies source hashes and all four final CSV tables. It does not rerun inference or bootstrap estimation.

### Setup

```bash
git clone --branch pipeline-finale https://github.com/Federico-cia/Whareformer-SuperFlex-Project.git
cd Whareformer-SuperFlex-Project
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell, instead: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements-cpu.txt
```

Use Python 3.11. For Conda or evaluation-only installation, see the [reproduction guide](docs/RIPRODUZIONE.md). The repository includes project code and selected evidence. Datasets, checkpoints and the original Whareformer source are external. The [data guide](pipeline/DATI_E_RIPRODUZIONE.md) specifies inputs, intermediate formats and access conditions; Whareformer source is pinned to `82dd349957e1f04f92a2979b4c92c2f3fed445c5`. Installation and reevaluation checks, with their limits, are recorded in [reproduction evidence](results/reproduction/README.md).

### Start from an intermediate stage

The [data guide](pipeline/DATI_E_RIPRODUZIONE.md) links official datasets, features and weights, then the project Drive folders. The [external manifest](results/final/external_data_manifest.json) lists depth, alignment, 193 source-cloud blocks and 11 final run products with sizes, SHA-256 and individual download links.

After installing `requirements-evaluation.txt`, recompute metrics directly from downloaded run outputs, without rerunning neural inference:

```bash
python tools/reevaluate_results.py --runs data/final_runs --whareformer-src data/Whareformer/src --output runs/recomputed_results.json
```

Use `--only ranking`, `--only tracking` or `--only calibration` for one numerical stage. To test a memory on frozen W0 candidates, use `tools/replay_memory.py`; see the [run order and entry points](docs/RIPRODUZIONE.md).

### Run the pipeline

```bash
# Inspect the execution plan without producing outputs
python -m pipeline --config configs/p01_01_finale.yaml --controlla

# Run after obtaining the required inputs
python -m pipeline --config configs/p01_01_finale.yaml

# Fit and evaluate a separate bias-only run
python -m pipeline --config configs/p01_01_solo_bias.yaml
```

The [final configuration](configs/p01_01_finale.yaml) fixes the evaluated endpoint at frame 87,915 and the test boundary at frame 52,741. It starts from precomputed geometry. Bias-only and alternative-memory runs reuse compatible W0 and calibration outputs. After the main and bias-only runs, execute the alternatives before producing comparative figures:

```bash
python -m pipeline --config configs/p01_01_ultima_vista.yaml
python -m pipeline --config configs/p01_01_banco_recente.yaml
python -m pipeline --config configs/p01_01_finale.yaml --imposta sezioni.figure=on
```

Sections record configuration, source, environment and product hashes. Original HPC receipts are tied to the run package; new inference produces receipts for the current code revision. See the [complete reproduction guide](docs/RIPRODUZIONE.md), [pipeline commands](pipeline/README.md) and [run provenance](results/final/provenance.json).

To regenerate the research figures from included summaries and selected snapshots, with NumPy, Matplotlib and the requested font available:

```bash
python assets/readme/genera_figure.py
python assets/map/render_figures.py
python tools/render_bank_qualitative.py
```

Configuration and recorded stage costs are in the [final result report](results/final/RESULTS.md); exact run order is in the [reproduction guide](docs/RIPRODUZIONE.md).

## Limitations

The main constraints are the single-video temporal split, name-based identity targets, conditional ranking coverage and small return sample. First occurrences receive an infinite gap in the implementation; the available summaries do not establish whether any eligible returns are first occurrences already matched to an existing track.

Geometric ambiguity arises from partial visibility, depth/alignment errors, scale normalization and possible track contamination. Minimum distance also depends on bank size. The reported reconstruction examples provide no ground-truth 3D accuracy assessment, and the acquired run reuses geometry rather than validating the full chain from RGB.

The negative tracking result applies to the tested external correction. Learning to combine shape with appearance and position, comparing visible surfaces, retaining scale, and bounding bank growth are research directions requiring new development and independent evaluation.

## Repository

| Path | Purpose |
|---|---|
| [pipeline/](pipeline/README.md) | Current execution path, memory, calibration and evaluation |
| [configs/](configs/README.md) | Example configurations |
| [tests/](docs/ARCHITETTURA.md) | Pipeline and integration regression tests |
| [tools/](docs/RIPRODUZIONE.md) | Result verification, test runner and publication checks |
| [results/final/](results/final/RESULTS.md) | Canonical final results, raw summaries, tables, environment and provenance |
| [results/readme_20261130/](results/readme_20261130/README.md) | Historical development evidence and selected point snapshots |
| [assets/readme/](assets/readme/README.md) | Figures and rendering script |
| [mappa_poster/](mappa_poster/README.md) | Current interactive research map, memory evolution and evidence |
| [mappa_interattiva/](mappa_interattiva/README.md) | Preserved historical option-A map and approved comments |
| [integration_prototype/](integration_prototype/README.md) | Supporting implementations and reconstruction comparisons |
| [SuperFlex/](SuperFlex/README.md) | Geometry utilities and historical reconstruction tools |
| [contributi/](contributi/federico_calibrazione_bw_20261128/LEGGIMI.md) | Attributed calibration contribution |
| [context/](context/README.md) | Decision history and earlier experiments |

The [historical interactive map](mappa_interattiva/README.md) represents option A and remains unchanged. The [current map](mappa_poster/README.md) describes the final lightweight pipeline. Maintained guides are in English. Original numerical records and approved historical comments remain unchanged as evidence; [development history](docs/STORIA_E_PROVENIENZA.md) provides the English account.

## References

- [Whareformer: Learning to Track What is Where in Long Egocentric Videos](https://github.com/JacobChalk/Whareformer) - pretrained tracker, features, checkpoint and evaluator.
- [SuperFlex: Deformable Superquadrics for Point Cloud Decomposition](https://superflex3d.github.io/) - reconstruction approach explored during development.
- [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2), [EPIC-KITCHENS](https://epic-kitchens.github.io/), [VISOR](https://epic-kitchens.github.io/VISOR/) and [EPIC-Fields](https://epic-kitchens.github.io/epic-fields/) - depth estimation, video, masks and scene geometry.

The final method combines geometric memory, Whareformer integration and a calibration estimator. It reuses reconstructed `fit` and `ce` functions with [documented provenance](contributi/federico_calibrazione_bw_20261128/LEGGIMI.md). External code, weights and data remain subject to their original terms.
