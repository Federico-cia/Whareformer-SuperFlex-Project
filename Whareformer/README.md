# Whareformer integration

Whareformer provides the pretrained appearance/position tracker, official features and metric conventions. The [current method](../docs/METODO.md) adds geometric view memory and an external score correction; the supported entry point is [pipeline/](../pipeline/README.md).

Federico's earlier integration linked predicted P01_01 observations to geometry:

| Historical linkage | Result |
|---|---:|
| Tracking observations matched to source annotations | 110,590/110,590 |
| Predicted tracks | 52 |
| Compare200 geometry observations linked | 71/73 |
| Tracks with geometry / multiple observations | 18 / 9 |

Track 9 contained 18 visually consistent pan observations. These predicted identities and sparse, initially unaligned clouds did not establish reconstruction or tracking improvement.

With original Whareformer sources, checkpoint, features and Compare200 data available, the historical scripts are:

```bash
python build_tracks_by_id.py --video P01_01
python link_compare200_tracks.py --video P01_01 --compare-dir ../compare200
```

These scripts run from the original author repository, not as the final pipeline entry point. [Pinned dependencies](../pipeline/DATI_E_RIPRODUZIONE.md) - [Calibration attribution](../contributi/federico_calibrazione_bw_20261128/LEGGIMI.md).
