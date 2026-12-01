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

`m` marks a valid geometric pair. New-track and unavailable-geometry pairs receive no direct correction. The [attributed calibration estimator](../contributi/federico_calibrazione_bw_20261128/LEGGIMI.md) fits only `b,w` on development data. Bias-only is independently refitted.

Diagnostic replay follows W0 assignments. Active correction follows its own predictions, which affect future memory. Every detection reads the memory preceding its frame; accepted updates become visible only afterwards.

## Evaluation and limits

The [protocol](../pipeline/PROTOCOLLO_VALUTAZIONE.md) fixes targets, split and uncertainty. On P01_01, the temporal test covers blocks 119–192 while retaining earlier tracker history. This video was used to train Whareformer; the evaluation does not establish unseen-video generalization. Annotation names are identity proxies.

The [results](../results/final/RESULTS.md) show stronger ranking on eligible returns but lower tracking IDF1 with the tested correction. Partial surfaces, geometry errors, bank size and incorrect assignments limit interpretation. [Memory development](STORIA_E_PROVENIENZA.md) explains why separate views replaced fused shapes.
