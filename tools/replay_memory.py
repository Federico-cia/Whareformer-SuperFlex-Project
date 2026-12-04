"""Run a memory comparison from downloaded frozen W0 candidates and source clouds.

New outputs are independent of historical receipts. No neural inference is run.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--runs', type=Path, required=True)
    ap.add_argument('--clouds', type=Path, required=True)
    ap.add_argument('--memory', choices=('banco_viste', 'ultima_vista', 'banco_recente'), default='banco_viste')
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    if a.output.exists():
        ap.error('Output exists; choose a new directory')
    from tools.verify_external_data import verify
    source = 'p01_01_finale/whareformer/whareformer.jsonl'
    checks = [verify(a.runs, 'runs', [source]), verify(a.clouds, 'clouds')]
    if any(c['errors'] for c in checks):
        raise SystemExit(json.dumps(checks, indent=2))
    from pipeline import config
    from pipeline.util import use_prototype
    from pipeline.clouds import open_clouds
    from pipeline.sections.memoria import replay, code_hashes
    use_prototype()
    cfg = config.load(ROOT / 'configs/p01_01_finale.yaml', [])
    cfg['ingressi']['nuvole_blocchi'] = str(a.clouds.resolve())
    cfg['memoria']['uscita'] = a.memory
    a.output.mkdir(parents=True)
    clouds = open_clouds(cfg)
    try:
        with (a.runs / source).open(encoding='utf-8') as stream:
            summary = replay((json.loads(line) for line in stream), clouds, cfg, a.output / 'export_pm.jsonl')
    finally:
        clouds.close()
    summary['input_verification'] = checks
    summary['provenance_note'] = 'New replay from downloaded W0 candidates; not an original HPC receipt.'
    summary['memory'] = a.memory
    from pipeline.util import hash_file
    from importlib.metadata import version
    summary['source_sha256'] = dict(code_hashes(), **{'tools/replay_memory.py': hash_file(Path(__file__))})
    summary['configuration'] = cfg
    summary['versions'] = {name: version(name) for name in ('numpy', 'scipy', 'PyYAML', 'trimesh')}
    (a.output / 'riepilogo.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print('Memory replay complete; outputs preserved in the selected directory')


if __name__ == '__main__':
    main()
