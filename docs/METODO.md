# Method

We test whether observed 3D shape helps rank an object's track after absence, then evaluate an external geometric correction in causal Whareformer tracking. These are separate questions.

![Causal geometry integration](../assets/readme/pipeline.png)

## Representation

Whareformer supplies the pretrained matcher, appearance/position features and evaluator. VISOR supplies masks; Depth Anything estimates depth; EPIC-Fields supplies cameras and the scene reference. Networks remain frozen. Our contribution is memory-system design, integration and evaluation, using existing geometric descriptors.

Per frame, affine alignment maps DA depth into the scene reference. Valid object pixels are backprojected with policy `source`; historical `common` clouds used only pixels also valid for MoGE. Scene units are not certified in metres.

D2 uses 1,024 deterministic farthest-point samples, centring, RMS-radius normalization and 16,384 sorted point-pair distances. Descriptor distance is mean absolute difference. Translation, rotation and absolute scale are removed; partial visibility remains a source of ambiguity.

Each track retains separate view descriptors, at most one accepted key view every 0.5 s, without forgetting. Query-to-track distance is the minimum over the bank. Lightweight admission checks cloud validity and support; publication requires the configured update gate. These checks do not verify identity. The final path uses neither ICP fusion nor SuperFlex completion.

## Causal integration

```text
Read previous memory → compare → correct scores → assign → update for the next frame
z′ = z + m · (b − w · d)
```

`m` marks a valid geometric pair. New-track and unavailable-geometry pairs receive no direct correction. An inference-time adapter uses a temporary forward hook to replace the frozen model's output logits before the original softmax and assignment. Observation keys and actual track IDs preserve matrix ordering; the original matching procedure is reused. This is an online association intervention, not post-processing of completed tracks.

Diagnostic replay follows W0 assignments. Active correction follows its own predictions, which affect future memory. Every detection reads the memory preceding its frame; accepted updates become visible only afterwards.

## From Federico's pilot to the final integration

Federico's earlier work linked Whareformer observations to geometry and developed the calibrated additive correction. His oracle-associated pilot compared each query with the two latest earlier SuperFlex views. Its 66 exported rows used a chronological 53/13 fit/validation split. This established the calibration reference, not the final bank or a demonstration under erroneous predicted associations.

The final system replaces that geometric representation with the development-selected DA view bank, constructs examples from its W0 replay and refits the same supplied `fit`/`ce` estimator. It then applies the fitted correction in the live causal loop. The memory representation, calibration-data construction and active feedback are distinct parts of the group integration. [Estimator attribution and missing original-source details](../contributi/federico_calibrazione_bw_20261128/LEGGIMI.md).

## Calibration data and objective

Each eligible row retains the frozen W0 logits, current candidate track IDs, D2 distances and geometry mask. It requires at least one valid distance and a matched annotation name. The target is its development-matched track when present among candidates; otherwise the first column, New Track. Names without a matching target are excluded. Fit targets use only frames before 52,741. A separate test matching is used exclusively for retrospective diagnostics, never for fitting or tracker decisions.

The estimator minimizes:

```text
mean[−log softmax(z + m · (b − w · d))[target]] + 0.001 · (b² + u²)
u = w · s;  s = median positive development distance;  w ≥ 0
```

L-BFGS-B starts at zero bias and weight. Median-distance scaling conditions optimization; returned `w` is expressed in the original descriptor-distance units. Bias-only is fitted separately with `w=0`. Only these scalar parameters are learned: Whareformer and geometry networks remain frozen.

| Fixed-W0 calibration diagnostic | Rows | Baseline CE | Bias + D2 CE |
|---|---:|---:|---:|
| Development | 54,389, including 940 New Track targets | 0.4355 | 0.4136 |
| Temporal test | 30,701, including 492 New Track targets | 1.1120 | 1.1136 |

These are offline corrected-logit diagnostics on fixed W0 candidates, not active tracking or the return-ranking cohort. New-track targets and eligibility rules differ from the 30,519-observation ranking sample. Lower development loss does not establish improved test associations.

The converged fit gives `b = −0.619513`, `w = 14.661816`; bias-only gives `b = −1.046264`. [Original fitting summary](../results/final/raw/p01_01_finale/correzione/correzione.json) records sample counts, median distance, convergence, losses and accuracy. The [active tracking results](../results/final/RESULTS.md) measure the subsequent assignment/memory feedback and show an IDF1 decrease.

## Evaluation and limits

The [protocol](../pipeline/PROTOCOLLO_VALUTAZIONE.md) fixes targets, split and uncertainty. On P01_01, the temporal test covers blocks 119–192 while retaining earlier tracker history. This video was used to train Whareformer; the evaluation does not establish unseen-video generalization. Annotation names are identity proxies.

The [results](../results/final/RESULTS.md) show stronger ranking on eligible returns but lower tracking IDF1 with the tested correction. Partial surfaces, geometry errors, bank size and incorrect assignments limit interpretation. [Memory development](STORIA_E_PROVENIENZA.md) explains why separate views replaced fused shapes.
