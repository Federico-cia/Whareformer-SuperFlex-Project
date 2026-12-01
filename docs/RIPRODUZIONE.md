# Reproduction

## Verify the published tables

```bash
python tools/reproduce_results.py --check
python tools/reproduce_results.py
```

Python 3.11+ and this clone suffice. The first command checks source hashes and four CSV tables; the second regenerates those tables. Neither reruns inference, tracking metrics or bootstrap estimation. [Canonical results](../results/final/RESULTS.md).

## Rerun the evaluated prefix

Obtain the [external inputs and author sources](../pipeline/DATI_E_RIPRODUZIONE.md). The four final configurations share `source` geometry, final frame 87,915 and test boundary 52,741. From the repository root:

```bash
python -m pipeline --config configs/p01_01_finale.yaml --controlla
python -m pipeline --config configs/p01_01_finale.yaml
python -m pipeline --config configs/p01_01_solo_bias.yaml
python -m pipeline --config configs/p01_01_ultima_vista.yaml
python -m pipeline --config configs/p01_01_banco_recente.yaml
python -m pipeline --config configs/p01_01_finale.yaml --imposta sezioni.figure=on
```

Run the comparisons before generating comparative figures. Compatible W0/intermediate outputs are reused; the bias-only run also reuses the fitted calibration. New outputs go to `runs/`; published snapshots remain unchanged.

Old HPC receipts identify their original code. Current source changes require new receipts, even when only documentation inside Python changes. Reuse between new runs is checked normally. Recorded stage durations are hours, not an interactive runtime guarantee.

`configs/p01_01.yaml` describes the full video; `configs/esempio_video_nuovo.yaml` is a template for another video. The acquired result uses preproduced geometry, not a fresh raw-RGB execution. Fresh-machine installation and the complete upstream GPU/renderer chain remain unverified.

## Software and publication checks

```bash
python -m pip install -r requirements-test.txt
python -m pip install -e ./SuperFlex
python tools/run_tests.py --strict-skips
python -m unittest discover -s SuperFlex/tests
python tools/reproduce_results.py --check
node tools/check_map.cjs
node tools/check_poster_map.cjs
python tools/build_publication_inventory.py --date YYYY-MM-DD
python tools/check_repository.py
```

Set `WHAREFORMER_SRC` and `SUPERFLEX_SRC` to the external author source trees. Missing-source skips are not passed checks. `environment.yml` is a CPU recipe; the [observed CUDA exports](../results/final/environment/) are a separate record. The inventory date identifies the editorial revision, not an experiment date.
