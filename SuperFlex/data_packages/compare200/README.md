# Compare200 observation package

[Download the versioned ZIP](https://github.com/Federico-cia/Whareformer-SuperFlex-Project/raw/refs/heads/main/SuperFlex/data_packages/compare200/compare200_tracking_inputs_v1.zip). [Archive checksum](SHA256SUMS.txt).

The package contains 200 selected frames from P01_01, P02_03, P03_04, P08_09 and P22_01; 299 VISOR masks; and 598 original clouds, 299 raw DA and 299 MoGE. Copies were checked against experiment inputs/outputs by SHA-256. Extract into an empty working directory without changing paths.

| Entry | Contents |
|---|---|
| `data/compare200/` | RGB, annotations, cameras and selection |
| `outputs/compare200_749968/` | Masks and NPZ clouds |
| `scripts/acquire_compare200.py` | Original acquisition script |
| `observations_for_tracking.json` | Observation-to-RGB/mask/cloud index |
| `SHA256.json` | Extracted-file checksums |

Clouds are in camera coordinates, without comparison normalization. The archive itself assigns no track IDs. The separate historical Whareformer linkage is described in [its guide](../../../Whareformer/README.md). The package is data evidence, not the final view-bank test. Use it under EPIC-KITCHENS/VISOR terms; its internal original documentation remains part of the frozen archive.
