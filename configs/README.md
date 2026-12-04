# Configurations

Files override defaults in `pipeline/config.py`. `--imposta key=value` changes a setting from the command line. Implementation keys retain their original names.

| File | Purpose |
|---|---|
| `smoke_cpu.yaml` | Real CPU installation check through frame 1,400; source blocks 0000 and 0001 |
| `p01_01_finale.yaml` | Evaluated prefix, blocks 0–192; view bank and bias+D2 |
| `p01_01_solo_bias.yaml` | Same prefix, independently fitted bias-only correction |
| `p01_01_ultima_vista.yaml` | Latest-view comparator |
| `p01_01_banco_recente.yaml` | Bank+latest comparator |
| `p01_01.yaml` | Full-video example; not the published result scope |
| `esempio_video_nuovo.yaml` | New-video template; replace placeholders |
| `equivalenza_794374.yaml` | Historical equivalence check through frame 5,300 |
| `collaudo_monte.yaml` | Two-block upstream-production check |

P01_01 paths are clone-relative. Cluster-specific test paths require replacement. Credentials belong in local rclone configuration, not these files. Block 119 fixes the test boundary from metadata before computation. [Protocol](../pipeline/PROTOCOLLO_VALUTAZIONE.md) - [Required data](../pipeline/DATI_E_RIPRODUZIONE.md).
