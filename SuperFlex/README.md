# Geometric utilities

`src/shape_tools` supplies geometry utilities used by the final pipeline. SuperFlex neural completion and paired DA/MoGE comparison are historical experiments, distinct from the final view bank. Author networks and weights are external.

```bash
pip install -e ./SuperFlex
shape-tools compare observations.json --root /path/to/geometry --output distances.csv
shape-tools evaluate distances.csv identity_review.csv --output evaluation.json
python -m unittest discover -s SuperFlex/tests
```

`compare` computes D2 and covariance-spectrum distances; `--registration` adds 24-start bidirectional ICP/Chamfer on 512 points. Comparison uses 1,024 centred RMS-normalized samples, 16,384 D2 distances and seed `20261109`. Absolute scale and position are discarded.

The manifest is a JSON list. Each observation contains `observation_key`, `video`, `rgb_frame`, `category` and `representations`. A representation has `status`, relative geometry `path` and optional `sha256`; NPZ clouds contain `camera_points[N,3]`. Pairing uses different frames from the same video; unavailable predictions stay explicit.

`evaluate` reads identity-review CSV columns `observation_key`, `video`, `rgb_frame`, `category`, `physical_identity`, `identity_status`, `evidence`. It uses evidenced `visually_verified` identities and common successful pairs. Dependent pairs are not independent samples.

Backprojection assumes perspective Z depth and matching-resolution intrinsics; camera axes are X right, Y down, Z forward. SuperFlex preparation uses 4,096 samples with mean/max-extent normalization, distinct from comparison RMS normalization. Neither preprocessing fixes completion-network orientation sensitivity.

[Compare200 package](data_packages/compare200/README.md) - [Current method](../docs/METODO.md) - [Development history](../docs/STORIA_E_PROVENIENZA.md).
