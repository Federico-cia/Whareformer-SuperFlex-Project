# Reproduction

## Install the supported CPU environment

Use Python 3.11. From the repository root, create a new virtual environment:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell, instead:
# .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements-cpu.txt
python -m pip check
```

Alternatively use `conda env create -f environment.yml` and `conda activate cv-memoria-geometrica`. Conda delegates to the same pip requirements; it is an alternative launcher, not the historical CUDA environment. The direct venv route is the installation validation target. For reevaluation without neural inference, install `requirements-evaluation.txt` instead. Keep the [original CUDA exports](../results/final/environment/) as provenance, not as the CPU installation recipe.

For a small real installation check, prepare the bundle and source cloud TARs `0000.tar` and `0001.tar`, then run:

```bash
python -m pipeline --config configs/smoke_cpu.yaml
```

This runs frozen W0 inference and causal view-bank replay through frame 1,400. It does not evaluate the temporal test or validate upstream depth production.

## Choose a starting stage

The [data guide](../pipeline/DATI_E_RIPRODUZIONE.md) gives official dataset/weight links, the pinned author source, direct intermediate links and the expected folder layout. Download only inputs required by your entry point.

| Task | Inputs | Command |
|---|---|---|
| Verify four final tables | Included summaries; Python standard library | `python tools/reproduce_results.py --check` |
| Recompute ranking and bootstrap | W0 and three geometric exports; evaluation environment | `python tools/reevaluate_results.py --runs data/final_runs --whareformer-src data/Whareformer/src --only ranking --output runs/ranking_check.json` |
| Refit calibration | Development/test example JSONLs; evaluation environment | Same command with `--only calibration` and a new output file |
| Recompute IDF1/mPCL | W0, two corrected prediction JSONLs and pinned evaluator source | Same command with `--only tracking` and a new output file |
| Recompute all reported numerical quantities supported by the tool | Eleven manifest products and pinned source | Omit `--only`; select a new output file |
| Rerun memory/calibration/tracking | Bundle plus aligned source cloud blocks | Commands below |
| Rebuild selected qualitative panel | Included selected samples | `python tools/render_bank_qualitative.py` |

The reevaluation tool verifies input hashes and compares recomputed values with original summaries. It preserves pre-test history and the published split. It does not rerun networks or modify historical run receipts. The summary-table check alone does not establish metric reproduction.

## Rerun the evaluated prefix

The four final configurations share `source` geometry, final frame 87,915 and test boundary 52,741. After preparing the bundle and verifying cloud blocks:

```bash
python -m pipeline --config configs/p01_01_finale.yaml --controlla
python -m pipeline --config configs/p01_01_finale.yaml
python -m pipeline --config configs/p01_01_solo_bias.yaml
python -m pipeline --config configs/p01_01_ultima_vista.yaml
python -m pipeline --config configs/p01_01_banco_recente.yaml
python -m pipeline --config configs/p01_01_finale.yaml --imposta sezioni.figure=on
```

Run comparisons before comparative figures. Compatible W0/intermediate outputs are reused; the bias-only configuration reuses calibration including its separately fitted intercept. New outputs go to `runs/`; published snapshots remain unchanged.

**Resume from downloaded inference outputs:** use the standalone reevaluation tool above. Original HPC receipts identify original code and environment; they must not be bypassed or represented as receipts for current source. To test a memory on downloaded W0 candidates, run:

```bash
python tools/replay_memory.py --runs data/final_runs --clouds data/P01_01/nuvole_da_source --memory banco_viste --output runs/bank_replay
```

Choose `ultima_vista` or `banco_recente` for a comparator. Input fingerprints are checked before replay; original exports are preserved.

`configs/p01_01.yaml` describes the full video; `configs/esempio_video_nuovo.yaml` is a new-video template. The acquired result uses preproduced geometry, not a fresh raw-RGB execution. Complete upstream GPU/renderer validation remains separate.

## Software checks

```bash
python -m pip install -r requirements-test.txt
python -m pip install -e ./SuperFlex
python tools/run_tests.py --suite pipeline --strict-skips
python -m unittest discover -s SuperFlex/tests
python tools/reproduce_results.py --check
node tools/check_map.cjs
node tools/check_poster_map.cjs
python tools/check_repository.py
```

Set `WHAREFORMER_SRC` to `data/Whareformer/src` before the evaluator tests. The complete historical integration suite additionally needs `SUPERFLEX_SRC` pointing to the original reconstruction authors' source tree; use `python tools/run_tests.py --strict-skips` when both sources are available. Missing-source skips are not passed checks.

[Installation and reevaluation evidence](../results/reproduction/README.md) records the exact checks and their limits. New code/configuration hashes do not change the provenance of the published experiment.
