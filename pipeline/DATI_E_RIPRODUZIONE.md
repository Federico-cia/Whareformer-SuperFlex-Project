# External data and dependencies

The clone contains code and selected evidence, not complete datasets or model weights. Configurations use clone-relative paths; no project HPC account is required.

## Official inputs

Obtain RGB from [EPIC-KITCHENS](https://epic-kitchens.github.io/), masks/mapping from [VISOR](https://epic-kitchens.github.io/VISOR/) and cameras/scene geometry from [EPIC-Fields](https://epic-kitchens.github.io/epic-fields/), under their original terms.

Use [Whareformer](https://github.com/jacobchalk/Whareformer) source at `82dd349957e1f04f92a2979b4c92c2f3fed445c5`, its checkpoint and author-provided features. Required feature files are `object_annotations.json`, `2D_feat_masked_PCA_256d.pkl` and `3D_feat_aligned.pkl`. Preserve detection names and order. Use only trusted original pickle archives.

```bash
python pipeline/prepara_bundle.py --video P01_01 --feature data/P01_01/feature_whareformer --checkpoint data/whareformer.pt --config configs/whareformer_inferenza.yaml --sorgente data/Whareformer/src --out data/P01_01/bundle
```

The preparer records feature, checkpoint and configuration hashes. Input-stage checks also cover external source files.

## Project intermediates

The [shared archive](https://drive.google.com/drive/folders/1BNBphXd0lV0aXZ3KFEZuWxxlX9cP5nv2) stores project data. Complete DA clouds use `pipeline_intermedi_20261128/nuvole_da_source/NNNN.tar`. Place acquired blocks in `data/P01_01/nuvole_da_source/`, retaining four-digit names, or use extracted `NNNN/` folders. Each block contains:

```text
per_observation.jsonl
world_clouds_aligned_fullres.npz
campioni.npz
summary.json
```

For rclone access, set `ingressi.nuvole_blocchi` and `ingressi.rclone` for your own account. The project-specific remote name is not public authentication. The reader checks archive sizes/hashes and consumed streams. Current remote availability and licenses/manifests for the complete intermediate collection still require verification; local summaries do not replace inference inputs.

The published prefix covers blocks 0–192; test is 119–192. A missing test-boundary block stops inference rather than changing the split. Compare memories on the same `source` geometry.

For a new video, fill all placeholders in `configs/esempio_video_nuovo.yaml`. Depth production requires CUDA and the configured DA weights; alignment requires OSMesa. These upstream environments are distinct from the CPU tests. [Observed environment exports](../results/final/environment/) are available, but a fresh-machine reinstall has not been verified. See [reproduction](../docs/RIPRODUZIONE.md) for run order.
