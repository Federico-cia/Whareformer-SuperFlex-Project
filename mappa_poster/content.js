const REPO='https://github.com/Federico-cia/Whareformer-SuperFlex-Project/blob/pipeline-finale/';
const VIEWS={
  "method": {
    "nodes": [
      {
        "id": "cloud",
        "title": "Observed object cloud",
        "text": "Align Depth Anything estimates to the EPIC-Fields scene with depth_scene ≈ α · depth_DA + β, then backproject valid object-mask pixels.",
        "output": "One partial cloud per observation. The final source policy uses all valid DA pixels.",
        "limit": "Scene units are not certified in metres. The evaluated run reuses preproduced clouds; it does not validate the full chain from RGB.",
        "source": "docs/METODO.md#representation",
        "input": "RGB observations, VISOR masks, estimated depth and camera geometry."
      },
      {
        "id": "d2",
        "title": "D2 view descriptor",
        "text": "Select 1,024 points by deterministic farthest-point sampling, centre them and normalize their RMS radius. Sort 16,384 sampled point-pair distances.",
        "output": "A vector describing the visible shape. Two views are compared by mean absolute difference between their sorted vectors.",
        "limit": "Translation, rotation and absolute scale are removed; partial visibility can still change the descriptor.",
        "source": "docs/METODO.md#representation"
      },
      {
        "id": "memory",
        "title": "Previous-frame view bank",
        "text": "Each track stores descriptors of separate accepted observations: at most one key view every 0.5 s, without forgetting. Every query in frame t reads only earlier memory.",
        "output": "A track can match an older visible surface rather than only its most recent observation.",
        "limit": "Admission checks cloud validity and support, not identity. Wrong assignments can contaminate the bank; there is no fusion or ICP in this final path.",
        "source": "docs/METODO.md#representation",
        "image": "view_bank.png",
        "imageFolder": "map",
        "caption": "Conceptual bank comparison; no experimental distances or object identities are depicted.",
        "related": [
          [
            "history",
            "h8",
            "Why we selected this memory →"
          ],
          [
            "calibration",
            "c1",
            "How its distances enter calibration →"
          ]
        ]
      },
      {
        "id": "distance",
        "title": "Minimum distance to each track",
        "text": "For each candidate track, compare the current D2 descriptor with all stored views and retain the minimum distance.",
        "output": "Distance d and validity mask m aligned with the actual candidate track IDs and detection keys used by Whareformer.",
        "limit": "Geometric compatibility is not an identity probability. Bank size and similar partial surfaces affect the minimum.",
        "source": "docs/METODO.md#causal-integration",
        "related": [
          [
            "results",
            "r2",
            "Test the geometric ranking →"
          ]
        ]
      },
      {
        "id": "correction",
        "title": "Calibrated score correction",
        "text": "The calibrated additive correction enters through an inference-time adapter around the frozen matcher, before its original softmax and assignment.",
        "output": "For m=1, b is a shared offset for valid pairs; w sets the penalty per unit distance d supplied by the memory. The fitted b=−0.619513 and w=14.661816 lower every valid-pair score, even at d=0. Larger d strengthens the penalty and can favour another track or New Track.",
        "limit": "Partial views and depth errors can also increase d; rejecting a correct match may fragment identities. New Track and pairs without geometry receive no direct correction. Logit shifts are not proportional probability changes.",
        "source": "docs/METODO.md#causal-integration",
        "input": "Original logits z, distance d from the observation to each track memory, and fixed coefficients b,w. The mask is m=1 when both sides provide valid geometry, otherwise 0.",
        "extra": "<pre class=\"formula\">z′ = z + m · (b − w · d)</pre>",
        "image": "matcher_integration.png",
        "imageFolder": "map",
        "caption": "The correction replaces model-output logits; the original softmax and assignment are reused.",
        "related": [
          [
            "calibration",
            "c2",
            "How b and w are fitted →"
          ],
          [
            "calibration",
            "c4",
            "From the pilot to the final system →"
          ],
          [
            "results",
            "r4",
            "What happened to tracking →"
          ]
        ]
      },
      {
        "id": "update",
        "title": "Update the bank after assignment",
        "text": "Use the predicted assignments to update accepted track views, subject to the configured publication gate. Updated descriptors become visible at t + 1.",
        "output": "A causal loop: score with earlier memory, assign, then publish. No detection reads another detection’s same-frame update.",
        "limit": "Diagnostic replay follows W0 assignments; active correction follows its own predictions. Their memory trajectories can diverge.",
        "source": "pipeline/sections/tracking.py",
        "related": [
          [
            "method",
            "memory",
            "Return to the previous-frame bank →"
          ],
          [
            "results",
            "r4",
            "Evaluate assignment feedback →"
          ]
        ]
      }
    ]
  },
  "history": {
    "nodes": [
      {
        "id": "h1",
        "title": "Two-view SuperFlex pilot",
        "text": "The pilot compared each query with the two latest earlier SuperFlex views of an oracle-associated track, using minimum D2 distance.",
        "input": "Single-observation reconstructions with oracle associations.",
        "output": "66 exported examples, split chronologically into 53 training and 13 validation rows, supported the original b,w calibration reference.",
        "limit": "Oracle associations determine the candidate memory; this does not demonstrate performance with erroneous predicted assignments.",
        "image": "superflex_tagliere_poster.png",
        "caption": "Single-view chopping-board example, frame 3,608. Reconstruction illustration, not an accuracy measurement.",
        "source": "contributi/federico_calibrazione_bw_20261128/LEGGIMI.md",
        "related": [
          [
            "calibration",
            "c4",
            "How the pilot became the final integration →"
          ]
        ]
      },
      {
        "id": "h2",
        "title": "Single shape with learned admission - prototype",
        "text": "Register new observations, verify whether they can enter memory, and accumulate weighted points into one shape.",
        "input": "Registered observations and an admission model.",
        "output": "An implemented persistent-shape prototype.",
        "limit": "Admission reliability on real video remained unvalidated.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs"
      },
      {
        "id": "h3",
        "title": "Position-state memory - discontinued",
        "text": "Separate position states, reprojection checks and a persistent object shape aimed to handle changes of location.",
        "output": "A more elaborate state and verification architecture.",
        "limit": "Architectural complexity and difficult error recovery motivated the move to a simpler representation.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs"
      },
      {
        "id": "h4",
        "title": "Fused point memory",
        "text": "Object-centred points combine camera-pose initialization, ICP/global registration and DenStream-style point weights.",
        "output": "An accumulated shape for geometric comparison.",
        "limit": "Motion could leave persistent confirmed duplicates. A fused shape can also be poorly matched to a partial query.",
        "image": "fusione_tagliere.png",
        "caption": "Same chopping board, frame and update across four saved memories. Cleaner surfaces do not by themselves establish better association.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs"
      },
      {
        "id": "h5",
        "title": "Visibility-aware memory - diagnostic",
        "text": "Visibility-aware variants count observed versus expected surface support, using depth or mask evidence.",
        "output": "Reconstruction diagnostics for persistent point memories.",
        "limit": "These diagnostics were not retained in the final association path.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs"
      },
      {
        "id": "h6",
        "title": "Confirmation and forgetting variants",
        "text": "Variants changed confirmation delay, decay, weight caps, object-frame clocks, global-registration threshold and top50 point output.",
        "output": "Some variants reduced persistent duplicates; separate descriptors ranked better overall on development data.",
        "limit": "Other fused variants were not recomputed under the corrected object-return definition.",
        "extra": "<details><summary>All initial comparison outputs</summary><table><tr><th>Initial replay output</th><th>Overall top-1</th></tr><tr><td>Latest / bank / fused reference</td><td>90.6 / 76.4 / 46.7%</td></tr><tr><td>Object clock y = 60 / 180 / 360</td><td>55.1 / 39.7 / 45.7%</td></tr><tr><td>τ = 0.95 / confirmation 3 s</td><td>53.3 / 48.4%</td></tr><tr><td>top50</td><td>47.9%</td></tr><tr><td>3 s + cap 30 + λ = 0.01/s</td><td>44.9%</td></tr><tr><td>3 s + λ = 0.03/s</td><td>44.4%</td></tr></table><p>7,176 common eligible detections; 7,088 followed a target-track observation within 2 s. These aggregate results mainly measure continuity. The extended replay also tested τ = 0.95 + y = 60.</p></details>",
        "source": "docs/STORIA_E_PROVENIENZA.md#evidence-behind-selection"
      },
      {
        "id": "h7",
        "title": "Latest view - comparator",
        "text": "Represent each track only by the descriptor of its most recent observation.",
        "output": "A strong reference for immediate continuity, but weaker geometric ranking on eligible returns.",
        "limit": "Development and test results refer to different samples and must be kept separate.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs"
      },
      {
        "id": "h8",
        "title": "View bank - selected",
        "text": "Store separate key-view descriptors and use the minimum query distance. Keep at most one accepted key view every 0.5 s, without forgetting.",
        "output": "On 89 corrected development returns: bank 38.2%, latest 23.6%, fused memory 11.2%. This motivated selection before the temporal test.",
        "limit": "After development inspection, return was corrected from track absence to annotation-name absence across all tracks.",
        "image": "scelta_memoria_sviluppo.png",
        "caption": "Development selection evidence. Historical intervals resample cases, unlike the stretch bootstrap used for the final test.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs",
        "related": [
          [
            "method",
            "memory",
            "Locate the selected memory →"
          ],
          [
            "calibration",
            "c1",
            "Fit calibration on its development export →"
          ]
        ]
      },
      {
        "id": "h9",
        "title": "Bank + latest - ablation",
        "text": "Take the minimum distance over the bank and the most recent descriptor, including observations not admitted as key views.",
        "output": "On the final eligible returns, 46/99, matching the bank’s observed aggregate.",
        "limit": "Equal aggregate accuracy does not establish equivalence. No retrospective selection on the test was made.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs"
      },
      {
        "id": "h10",
        "title": "Descriptor forgetting - not adopted",
        "text": "A proposed FeatureDenStream variant would cluster or forget D2 descriptors in feature space.",
        "output": "A proposed direction, not an evaluated final memory.",
        "limit": "Forgetting could discard old views needed after long absences. No final result is claimed.",
        "source": "docs/STORIA_E_PROVENIENZA.md#memory-designs"
      }
    ]
  },
  "calibration": {
    "nodes": [
      {
        "id": "c1",
        "title": "Construct development targets",
        "text": "Export W0 (uncorrected Whareformer) logits, candidate IDs, view-bank distances and geometry masks. Include a detection only when it has a valid distance and an annotation-name-to-track match.",
        "output": "54,389 development rows, including 940 New Track targets. The target is the matched candidate when present; otherwise it is New Track.",
        "limit": "Fit matching uses development frames before 52,741 only. Annotation names are identity proxies, not independent physical-instance labels.",
        "source": "docs/METODO.md#calibration-data-and-objective",
        "related": [
          [
            "calibration",
            "c2",
            "Fit the two coefficients →"
          ],
          [
            "method",
            "distance",
            "Locate the distance export →"
          ]
        ]
      },
      {
        "id": "c2",
        "title": "Fit bias and distance weight",
        "text": "Learn only two scalars on development data; keep the networks frozen and coefficients fixed during test. L-BFGS-B is a numerical optimizer that iteratively reduces the objective while enforcing parameter bounds. Starting at zero, it minimizes corrected-softmax cross-entropy plus L2 (0.001), with unrestricted b and w ≥ 0 so larger distances cannot earn a reward.",
        "output": "Final b = −0.619513 and w = 14.661816. A separate bias-only fit gives b = −1.046264; it is not an ablation at fixed bias.",
        "limit": "The optimized weight is u = w · s, with s the median positive development distance. Regularization acts on b² + u², not unscaled w².",
        "source": "docs/METODO.md#calibration-data-and-objective",
        "extra": "<pre class=\"formula\">mean[−log softmax(z′)[target]]\n+ 0.001 · (b² + u²)\nu = w · s;  w ≥ 0</pre>",
        "related": [
          [
            "calibration",
            "c3",
            "Check development and test loss →"
          ],
          [
            "method",
            "correction",
            "Use fixed coefficients in the matcher →"
          ]
        ]
      },
      {
        "id": "c3",
        "title": "Evaluate without refitting",
        "text": "Freeze the development-fitted coefficients. Separately matched test targets are used only for retrospective diagnostics, never for fitting or online tracker decisions.",
        "output": "Development cross-entropy decreases, while test cross-entropy does not. Active tracking is evaluated separately because its assignments feed back into memory.",
        "limit": "These rows use fixed W0 candidates. Their eligibility includes New Track targets and differs from the 30,519-observation ranking cohort.",
        "source": "results/final/raw/p01_01_finale/correzione/correzione.json",
        "image": "calibration_loss.png",
        "imageFolder": "map",
        "caption": "Cross-entropy (CE) penalizes low probability for the correct assignment; lower is better. Each row is one eligible object observation with fixed baseline candidates, not an active tracking outcome.",
        "related": [
          [
            "results",
            "r4",
            "Compare active tracking results →"
          ],
          [
            "results",
            "r1",
            "Read the temporal-test protocol →"
          ]
        ],
        "extra": "<table><tr><th>Fixed W0 sample</th><th>Observations</th><th>Baseline CE</th><th>Bias + D2 CE</th></tr><tr><td>Development</td><td>54,389</td><td>0.4355</td><td>0.4136</td></tr><tr><td>Test</td><td>30,701</td><td>1.1120</td><td>1.1136</td></tr></table>"
      },
      {
        "id": "c4",
        "title": "Initial pilot and final refit",
        "text": "The initial integration linked Whareformer observations to geometry through calibrated score correction. This external interface allowed shape evidence to be tested without retraining the matcher.",
        "output": "The final system replaced the pilot’s two-view SuperFlex representation with the selected DA view bank, built new W0 development examples and refitted the supplied fit/ce estimator for causal tracking.",
        "limit": "The supplied estimator was reconstructed after the original pilot. Its original row-construction program and original environment were not supplied.",
        "source": "contributi/federico_calibrazione_bw_20261128/LEGGIMI.md",
        "related": [
          [
            "history",
            "h1",
            "Read the original pilot →"
          ],
          [
            "method",
            "correction",
            "Locate the final integration →"
          ]
        ]
      }
    ]
  },
  "results": {
    "nodes": [
      {
        "id": "r1",
        "title": "Protocol and coverage",
        "text": "Memory selection uses blocks 0–55; calibration uses blocks 0–118. Test blocks 119–192 cover frames 52,741–87,915, retaining earlier tracker history.",
        "output": "Test: 38,015 object observations across 11,953 annotated frames. Of these observations, 30,519 (80.28%) allow geometric ranking. Across the full processed prefix, valid clouds are available for 95,799 of 99,209 observations (96.56%).",
        "limit": "P01_01 was used to train Whareformer. This temporal test does not establish generalization to unseen videos. The processed prefix is not the full video.",
        "image": "protocollo.png",
        "caption": "Development and temporal test have distinct roles; network weights remain frozen.",
        "source": "pipeline/PROTOCOLLO_VALUTAZIONE.md"
      },
      {
        "id": "r2",
        "title": "Eligible object returns",
        "text": "The 99 cases are object observations after >2 s annotation-name absence across all tracks, with the correct track among at least two geometrically valid candidates. Top-1 counts how often geometry ranks that track first, using identical cases for each memory.",
        "output": "The 99 observations span 31 temporal segments, not 99 distinct objects or independent events. Choosing uniformly among candidates gives ≈ 2.6% expected top-1.",
        "limit": "Targets use retrospective W0 matching and annotation names as identity proxies. First occurrences have infinite gap in code; the published evaluation does not separately quantify their possible inclusion.",
        "extra": "<table><tr><th>Memory</th><th>Correct first / observations</th><th>95% interval</th></tr><tr><td>View bank</td><td>46/99 = 46.5%</td><td>36.4–56.8%</td></tr><tr><td>Latest view</td><td>21/99 = 21.2%</td><td>12.1–31.7%</td></tr><tr><td>Bank + latest</td><td>46/99 = 46.5%</td><td>36.4–56.8%</td></tr></table>",
        "image": "ranking_test.png",
        "caption": "Bars show correct-first percentages; intervals estimate uncertainty by resampling 31 segments (2,000 draws). No paired interval for the bank–latest difference is available.",
        "source": "results/final/RESULTS.md"
      },
      {
        "id": "r3",
        "title": "Continuity versus return",
        "text": "Across all 30,519 geometrically eligible test observations, the correct track ranks first in 46.48% with the bank, 54.9% with latest view and 50.4% with bank + latest.",
        "output": "The bank is better on the defined return subset; latest view is better on the aggregate dominated by continuity.",
        "limit": "The return subset contains only 99 of these 30,519 observations. After >60 s absence, the bank ranks the correct track first in 7 of 26 observations (26.9%).",
        "source": "results/final/RESULTS.md",
        "extra": "<table><tr><th>Object absence</th><th>Observations</th><th>Bank top-1</th><th>Latest top-1</th></tr><tr><td>≤2 s</td><td>30,420</td><td>46.5%</td><td>55.0%</td></tr><tr><td>>2 s and ≤60 s</td><td>73</td><td>53.4%</td><td>26.0%</td></tr><tr><td>>60 s</td><td>26</td><td>26.9%</td><td>7.7%</td></tr></table>"
      },
      {
        "id": "r4",
        "title": "Active tracking",
        "text": "W0 is Whareformer without geometric correction. IDF1 (identity F1) measures identity preservation across observations, penalizing fragmented or confused identities. mPCL (mean Percentage of Correct Locations) measures 3D localization: positions within 30 cm of the reference count as correct, averaged across temporal offsets; missing tracks count as incorrect. Higher is better for both.",
        "extra": "<table><tr><th>Tracker</th><th>IDF1 ↑</th><th>mPCL ↑</th></tr><tr><td>W0</td><td>73.12%</td><td>56.47%</td></tr><tr><td>Refitted bias only</td><td>71.07%</td><td>57.67%</td></tr><tr><td>Bias + D2</td><td>68.68%</td><td>55.84%</td></tr></table>",
        "output": "Bias + D2 changes IDF1 by −4.44 percentage points and mPCL by −0.63 points relative to W0.",
        "limit": "No tracking confidence intervals are available. mPCL restricts anchors and targets to test while retaining history; 117/145 timescales have support, the others contribute zero.",
        "image": "tracking_test.png",
        "caption": "Independent bias refitting prevents interpretation as an ablation of distance at fixed bias.",
        "source": "results/final/RESULTS.md",
        "related": [
          [
            "method",
            "correction",
            "Locate the live score correction →"
          ],
          [
            "calibration",
            "c3",
            "Compare offline calibration loss →"
          ]
        ]
      },
      {
        "id": "r6",
        "title": "Real view-bank success and failure",
        "text": "Two real spatula observations from the 99 eligible test returns: the first bank-only success and the first bank failure in chronological order, without visual-quality filtering.",
        "output": "The bank retrieves an older target view in the success case. In the failure case it ranks the target sixth: a W0 track last labelled knife is geometrically closer. Geometry alone does not establish identity.",
        "limit": "These two examples are illustrations, not a representative sample. They use fixed W0 associations and retrospective annotation-name targets; they do not demonstrate improved active tracking.",
        "image": "bank_qualitative.png",
        "caption": "Original 1,024-point normalized FPS samples, common projection and scale, without registration or completion. Target distances are recomputed from earlier stored views and match exports within 1e-12. Enlarge to inspect the point clouds and candidate distances.",
        "extra": "<table><tr><th>Query frame</th><th>Absence</th><th>Target rank - bank / latest</th></tr><tr><td>54,260</td><td>13.68 s</td><td>1 / 2</td></tr><tr><td>53,207</td><td>16.95 s</td><td>6 / 21</td></tr></table>",
        "source": "results/final/qualitative/README.md",
        "related": [
          [
            "results",
            "r2",
            "Return to the complete 99-case comparison →"
          ],
          [
            "results",
            "r4",
            "Compare active tracking →"
          ]
        ]
      },
      {
        "id": "r5",
        "title": "Interpretation and limits",
        "text": "Shape memory provides evidence for conditional candidate ranking, but the tested integration reduces tracking IDF1. No causal mechanism for that loss has been established.",
        "output": "Future integration could test learned combination of appearance, position and geometry, with independent videos and a stronger evaluation of identity.",
        "limit": "Single video prefix; name-based identities; only 99 eligible returns. Complete external outputs are now linked and numerically rechecked; a full raw-RGB end-to-end rerun remains unverified. Future training is a proposal, not a completed experiment.",
        "source": "results/reproduction/README.md"
      }
    ]
  }
};
