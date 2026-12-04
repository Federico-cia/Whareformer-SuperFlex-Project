# Final view-bank examples

[Panel](../../../assets/readme/bank_qualitative.png) - [Vector PDF](../../../assets/readme/bank_qualitative.pdf) - [Selection and source hashes](cases.json) - [Original selected samples](samples.npz)

Two real cases are selected from the same 99 eligible temporal-test returns used for final ranking: the first bank failure, and the first bank success where latest-view retrieval fails, in chronological export order. No visual-quality filtering is used. Both queries are annotated as spatula; these two examples are not a representative sample or a new estimate of performance.

| Case | Query frame | Object absence | Target-bank view | Latest target view | Target rank: bank / latest |
|---|---:|---:|---:|---:|---:|
| Bank succeeds, latest fails | 54,260 | 13.68 s | 17,712 | 53,439 | 1 / 2 |
| Bank fails | 53,207 | 16.95 s | 46,310 | 52,164 | 6 / 21 |

Each cloud is the original 1,024-point FPS sample, already centred and RMS normalized during production. Every point is displayed with a common fixed orthographic projection and scale. No registration, completion, smoothing or hand correction is applied. The bank view is an earlier published view realizing the exported minimum distance to the target track. Its distance and the latest-target distance are recomputed from samples and must agree with the original exports within 1e-12.

The fourth column contrasts the target distance with the minimum candidate distance for each memory. In the failure case, the bank's nearest candidate is W0 track 6, whose last annotation name is knife; the retrospective target is track 2. A closer geometric distance does not establish physical identity. Candidate names describe W0 tracks, which may contain association errors.

These are fixed-W0 diagnostic rankings with retrospective annotation-name-to-track targets. They do not demonstrate improved active tracking. The final tested logit correction reduces IDF1: see [canonical results](../RESULTS.md).

## Rebuild

With the evaluation dependencies installed:

```bash
python tools/render_bank_qualitative.py
```

The renderer needs only included samples and verifies their distances before plotting. To repeat selection from complete external outputs and cloud TARs, use a new directory:

```bash
python tools/build_bank_qualitative.py --runs data/final_runs --clouds data/P01_01/nuvole_da_source --output runs/qualitative_reselection
```

The builder verifies source hashes, checks complete cohort counts and reads actual block observation manifests. It does not infer block membership from a presumed batch size. Only earlier-frame published target-bank views are considered. If they cannot reproduce the exported minimum, generation fails rather than substituting an unverified example.

`cases.json` records all consulted source cloud archives and the three original output files. This is post-test illustration of the fixed method; it does not select a new configuration.
