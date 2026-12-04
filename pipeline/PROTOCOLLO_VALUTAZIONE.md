# Evaluation protocol

This protocol applies to the geometric view bank and external Whareformer score correction. The [method](../docs/METODO.md) explains their purpose; [final results](../results/final/RESULTS.md) define the evaluated extent.

## Split and calibration

P01_01 development precedes the first frame of production block 119; test begins at that frame. `valutazione.blocco_inizio_test: 119` resolves the boundary from metadata before computation and saves it in the effective configuration. The acquired test ends at block 192. Available coverage never moves the boundary. All detections of a frame share its split, including frames crossing a block boundary. If block 119 is unavailable, supply a verified `valutazione.frame_inizio_test`; otherwise inference stops.

Fit targets use name-to-track IDF1 matching of development W0 only. A gap between calibration end and test is excluded from both fit and calibration test. Separately constructed test targets measure retrospective CE/oracle accuracy; they never enter the estimator or tracker. Annotation names are identity proxies.

Valid geometric pairs receive `b − w*d`. New-track and missing-geometry pairs receive no direct correction; `w=0` is valid. `tracking.calibrazione: solo_b` uses an independently refitted bias, so comparison with bias + distance does not isolate distance at fixed bias.

## Tracking

Full-prefix metrics use the original evaluator functions. Test metrics are a declared temporal restriction, not a full-video benchmark:

- IDF1 includes test observations only, without resetting or renumbering predicted tracks.
- mPCL requires both anchor and target in test, retaining earlier histories, lifespans and last-known-position conventions. Original functions receive boundary-shifted times, including negative pre-test history.
- All 145 original timescales, 0–720 s, remain. Unsupported scales contribute zero; supported-only means are separate diagnostics.
- Tracking proceeds causally with development state retained. P01_01 was used to train Whareformer; this temporal test does not establish unseen-video generalization.

An unavailable metric causes failure rather than a successful evaluation receipt.

## Geometric ranking and uncertainty

Diagnostic targets use retrospective W0 matching. An observation is eligible only when its target is among at least two geometrically valid candidates; report exclusions and coverage. A return requires the annotation name to be absent across all tracks for more than 2 s. First occurrences have infinite gap in code; their possible inclusion cannot be quantified from the available extract.

Top-1/top-3 award fractional credit for exact ties. Bootstrap samples continuous stretches containing an eligible example for the metric. Fewer than two stretches yield `null` intervals. Final intervals use 2,000 draws over 31 eligible stretches. Inference remains within one video.

Comparison plots require the same split and detection/candidate/target fingerprint. Different cohorts require a paired reevaluation before comparison.

## Integrity

Schema-2 receipts verify transitive code, environment, configuration, products and external-input signatures, including cross-run reuse. Local contents use SHA-256; remote TAR size/MD5 is checked against the consumed stream. MD5 here detects transfer corruption, not adversarial substitution. Preserve old outputs when regenerating receipts.

Final prefix results and environment exports are acquired. A new CPU environment has been checked on a small real downstream execution; numerical metrics have also been recomputed from verified external outputs. [Validation scope and numerical differences](../results/reproduction/README.md). Complete upstream GPU/renderer validation and a full-prefix rerun on the new environment remain unverified.
