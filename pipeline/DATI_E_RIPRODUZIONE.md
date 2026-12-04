# Data and intermediate entry points

Choose the earliest stage you want to test. Official data and weights remain at the authors' download locations; our intermediate products remain on Drive.

| Start from | Download | What can be run |
|---|---|---|
| Published summaries | Nothing | `python tools/reproduce_results.py --check` checks four CSV tables, without recomputing metrics |
| Predictions and geometry exports | [Final run outputs](https://drive.google.com/drive/folders/137LtNptrGHoaid4ekyD5GBRNsdxsKqeC), preserving run/stage folders | Recompute ranking/bootstrap, calibration or tracking metrics, without networks or cloud production |
| DA depth and alignment | `da/` in [depth archives](https://drive.google.com/drive/folders/1tfDYWIdnubR_6Pfp-3A425mfUXkULdtU), `alpha_beta/` in [indices](https://drive.google.com/drive/folders/1pVd0Njg7XhWrke8LTUZVsB1tQ7wVPIMQ), with blocks 0000-0014 in [initial alignment records](https://drive.google.com/drive/folders/1JMCYQ_SNCyH7pWj_tWEREox_SKofS4yE), and official masks/cameras | Inspect alignment or rebuild clouds using upstream task settings |
| Aligned clouds | `nuvole_da_source/` in [pipeline intermediates](https://drive.google.com/drive/folders/17_APzpSW7h1Y-9mQS6PaiLDa24JJq7cC), plus Whareformer inputs below | Rerun memory/calibration/tracking from precomputed geometry |
| Original observations | Official RGB, VISOR, EPIC-Fields and pretrained weights below | Produce depth/alignment/clouds before the downstream pipeline; separate GPU/renderer environment |

## Official sources

Links below are from the [pinned Whareformer README](https://github.com/JacobChalk/Whareformer/blob/82dd349957e1f04f92a2979b4c92c2f3fed445c5/README.md). Provider access and usage terms apply; some downloads may require registration or institutional access.

- [EPIC-KITCHENS RGB download instructions](https://github.com/epic-kitchens/epic-kitchens-100-annotations).
- [VISOR dense interpolations](https://data.bris.ac.uk/data/dataset/2v6cgv1x04ol22qp9rm9x2j6a7).
- [EPIC-Fields sparse reconstructions](https://www.dropbox.com/scl/fo/0wtphqqyp4fu6bd7dhbfs/h?rlkey=ju21graeixi6vpecrf7rqurpt) and [EPIC-Fields](https://epic-kitchens.github.io/epic-fields/) for cameras and geometry.
- [Dense VISOR frame mapping](https://uob-my.sharepoint.com/:u:/g/personal/jc17360_bristol_ac_uk/IQCvI5tqyE96RZ6EcCmMaYXjAbj_IW1x2TxVhWP0A2z9d3I?e=qljt2g).
- [Whareformer pre-extracted features](https://uob-my.sharepoint.com/:f:/g/personal/jc17360_bristol_ac_uk/IgA46O5x-kvGT4CqSfdx1DWCAUmq1H2IWLoN1qWGtzj9au0?e=XJQtvu).
- [Whareformer pretrained checkpoints](https://uob-my.sharepoint.com/:f:/g/personal/jc17360_bristol_ac_uk/IgBNUQ7Ibh8LRY1nl5diqeyqAYJm8-ctCTzuIPBmwzUl83Q?e=ZhORgN).
- [Depth Anything V2 author code and weights](https://github.com/DepthAnything/Depth-Anything-V2), for upstream depth production only.

Pin the source instead of following the moving default branch:

```bash
git clone https://github.com/JacobChalk/Whareformer.git data/Whareformer
git -C data/Whareformer checkout --detach 82dd349957e1f04f92a2979b4c92c2f3fed445c5
```

For P01_01, obtain `object_annotations.json`, `2D_feat_masked_PCA_256d.pkl` and `3D_feat_aligned.pkl` from `epic_osnom/observations/P01_01/` in the feature archive. Keep the original detection order. Use the EPIC checkpoint; the experiment checkpoint SHA-256 is `5b2e6692461f837ec662d0ac75a5f8c08e4fa9778e5c1b9833598cf90a58ee1d`. A different checkpoint is a different experiment. Only load trusted original pickle files.

```bash
python pipeline/prepara_bundle.py --video P01_01 --feature data/P01_01/feature_whareformer --checkpoint data/whareformer.pt --config configs/whareformer_inferenza.yaml --sorgente data/Whareformer/src --out data/P01_01/bundle
```

The preparer records input hashes. Manifest formatting need not match the historical bundle byte for byte.

## Download and verify our intermediates

The [external-data manifest](../results/final/external_data_manifest.json) supplies individual Drive links, exact relative paths, sizes and SHA-256 for **193 depth TARs, 193 alignment JSONLs, 193 cloud TARs and 11 run products**. Run-product hashes match the original experiment receipts. Folder access was checked without signing in; provider availability can change.

Download only the products needed for your entry point. Browser downloads suffice; rclone is optional and uses your own configuration. No project account or credentials are supplied. Keep final `source` geometry separate from historical `common` clouds.

For geometric reruns, place `0000.tar` through `0192.tar` directly in `data/P01_01/nuvole_da_source/` (about 8.78 GiB). Each TAR contains `per_observation.jsonl`, `world_clouds_aligned_fullres.npz`, `campioni.npz` and `summary.json` under its four-digit block folder. Keep the TARs for archive-level verification:

```bash
python tools/verify_external_data.py --group clouds --root data/P01_01/nuvole_da_source
```

For metric recomputation, download run products under `data/final_runs/`, retaining paths such as `p01_01_finale/whareformer/W0.jsonl`. All eleven manifest products cover every mode below; a mode verifies only its required subset.

```bash
python tools/verify_external_data.py --group runs --root data/final_runs
python tools/reevaluate_results.py --runs data/final_runs --whareformer-src data/Whareformer/src --output runs/recomputed_results.json
```

The latter checks external input hashes, recomputes quantities with the published protocol and compares them with canonical summaries. It writes a new report and leaves original receipts untouched. It does not attribute historical inference to current code.

For upstream geometry inspection, depth archives use `blocco_NNNN.tar` and alignment records use `block_NNNN.jsonl`. Keep each collection in its own local folder. The verifier accepts `--group depth` and `--group alignment`. These manifests cover blocks 0000-0192 even where Drive contains later blocks. Initial alignment records are portable copies with only the absolute RGB path removed; numerical fields are unchanged. [Copy provenance](../results/reproduction/alignment_initial_provenance.json). Rebuilding clouds additionally needs the original task observations, masks, cameras and paths; the external files alone do not constitute a validated raw-data installation.

## Original-data production

`configs/collaudo_monte.yaml` and `configs/esempio_video_nuovo.yaml` describe the upstream entry point. Fill paths for RGB, masks, dense frame mapping, cameras, scene mesh and depth weights. Depth requires CUDA; alignment requires OSMesa. These upstream environments are separate from CPU installation and remain unvalidated as a fresh end-to-end execution. The final experiment consumed precomputed clouds. See [reproduction](../docs/RIPRODUZIONE.md) for run order and validation limits.

Intermediates inherit original dataset terms. Links and integrity checks do not grant redistribution rights over video, masks, weights or other third-party assets.
