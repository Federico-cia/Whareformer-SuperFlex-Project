# Development decisions and attribution

The initial question was whether reconstructed 3D shape could improve object association beyond Whareformer's appearance and position. Development changed the representation, not the requirement for causal memory. The final method retains observed views rather than one reconstructed shape.

## Memory designs

| Design | Evidence and decision |
|---|---|
| Two-view SuperFlex FIFO | Two recent meshes per oracle-associated track; minimum D2. A 66-example calibration pilot established a historical reference, not predicted-tracking performance. |
| Single shape with learned admission | Registration, learned verification and weighted accumulation formed a prototype. Real-video admission reliability remained unvalidated. |
| Position-state memory, option A | Reprojection and separate position states aimed to handle relocation. Complexity and difficult recovery from errors motivated replacement. |
| Fused point memory | Camera-pose initialization, ICP/global registration and DenStream-style point weights accumulated surfaces. Motion could leave confirmed duplicates; fused-shape D2 was weak against partial observations. |
| Visibility-aware memory | Depth/mask evidence counted observed versus expected support. Retained as reconstruction diagnostics, not the final association path. |
| Confirmation/forgetting variants | Delays, weight caps, decay, object clocks, registration threshold and top50 output altered retained points. Visual cleanup did not establish stronger association. |
| Latest view | A strong short-term-continuity reference; weaker after eligible absence. |
| **View bank, selected** | Separate key-view descriptors, minimum distance, ≤1 accepted key view per 0.5 s, no forgetting. Selected on development returns before the temporal test. |
| Bank + latest | A declared comparator, not a retrospective test-selected replacement. |
| Descriptor forgetting | FeatureDenStream-style forgetting was proposed but not adopted; old views may be needed after long absence. No final evaluation is claimed. |

## Evidence behind selection

The initial replay used 8,106 clouds and 7,176 common eligible detections. Latest-view, bank and fused-reference overall top-1 were 90.6%, 76.4% and 46.7%; uniform-candidate chance was 15.0%. However, 7,088/7,176 cases followed a target-track observation within 2 s. This aggregate mainly measured continuity.

[All eleven initial outputs](../results/readme_20261130/varianti_sviluppo_7pct.csv) include object clocks y=60/180/360, τ=0.95, confirmation after 3 s, top50 and the two faster-decay/cap variants. The extended replay used 39,938 clouds and also tested τ=0.95 + y=60.

Inspection showed that 89.7% of 845 apparent track returns occurred while the same annotation name was visible on another track within 2 s. Return was therefore corrected to **annotation-name absence across all tracks** after development inspection and before test.

![Corrected development returns](../assets/readme/scelta_memoria_sviluppo.png)

On 89 corrected development returns, bank top-1 was 38.2%, latest 23.6% and fused memory 11.2%; chance was 6.6%. Historical intervals resample cases, unlike the final stretch bootstrap. Other fused variants were not recomputed under the corrected definition. These data motivated selection; they are not final-test results.

![Fused-memory comparison at a common observation](../assets/readme/fusione_tagliere.png)

Saved memories share the object, frame, update, projection and scale. Confirmed and tentative points are shown without filtering. Their appearance illustrates reconstruction behaviour, not ground-truth 3D accuracy.

## Final evaluation changes

The protocol separates development-only calibration targets from retrospective test diagnostics. Test IDF1 restricts observations; mPCL restricts both anchors and targets while retaining pre-test history and unsupported-scale conventions. The temporal split and selected bank were fixed before the final test. [Protocol](../pipeline/PROTOCOLLO_VALUTAZIONE.md).

Final results show useful return ranking but poorer tracking with the tested score correction. The learned combination of shape, appearance and position remains a research direction, not a completed experiment. [Final results](../results/final/RESULTS.md).

## Contributions and records

Marco developed geometric memory and P01_01 production/analysis. Federico contributed Whareformer integration and the calibration estimator. [Calibration provenance](../contributi/federico_calibrazione_bw_20261128/LEGGIMI.md) distinguishes supplied reconstructed code from the missing original row-construction program and environment. Original author reports and numerical records remain unchanged.

The final lightweight route excludes MoGE and SuperFlex inference, but these methods remain part of the development history. Earlier `common` pixels and final DA `source` pixels are different preprocessing policies; their results are not silently pooled.

Operational diaries, obsolete plans and repeated memory snapshots are no longer maintained as public instructions. Their full text remains in the [pre-review Git snapshot](https://github.com/Federico-cia/Whareformer-SuperFlex-Project/tree/c81ae7fcd42561612a3af4154fb94b7db5ae6ab1/context), with [a per-document disposition](../context/documentation_audit.csv). The [historical option-A map](../mappa_interattiva/README.md) retains its approved original data; the [current map](https://federico-cia.github.io/Whareformer-SuperFlex-Project/) explains the final design in English. Removing duplicate prose does not remove original experiments, comments or Git history.
