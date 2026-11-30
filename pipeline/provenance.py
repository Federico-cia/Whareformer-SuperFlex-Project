"""Impronte degli input esterni: contenuti, non soltanto percorsi o date."""
import json
import subprocess
from pathlib import Path

from .util import hash_file, resolve, bundle_dir


def files(paths):
    out = {}
    for path in paths:
        p = Path(path).resolve()
        if not p.exists():
            raise SystemExit(f'STOP: input esterno mancante: {p}')
        selected = sorted(q for q in p.rglob('*') if q.is_file() and '__pycache__' not in q.parts) if p.is_dir() else [p]
        out[str(p)] = {str(q.relative_to(p)) if p.is_dir() else '.': hash_file(q) for q in selected}
    return out


def block_source(source, rclone='rclone'):
    source = str(source)
    if ':' in source and not Path(source).exists():
        exe = str(resolve(rclone)) if any(c in str(rclone) for c in '/$~') else rclone
        rows = json.loads(subprocess.run([exe, 'lsjson', source, '--files-only', '--hash', '--include', '*.tar'],
                                        capture_output=True, text=True, check=True).stdout)
        out = {}
        for r in rows:
            if not r['Name'].endswith('.tar') or not r['Name'][:-4].isdigit():
                continue
            md5 = {k.lower(): v for k, v in (r.get('Hashes') or {}).items()}.get('md5')
            if not md5:
                raise SystemExit(f"STOP: hash MD5 assente per {source}/{r['Name']}")
            out[r['Name'][:-4]] = dict(size=r['Size'], md5=md5.lower())
        return out
    p = resolve(source)
    out = {}
    for q in sorted(p.iterdir()):
        if q.is_dir() and q.name.isdigit():
            out[q.name] = files([q])[str(q.resolve())]
        elif q.suffix == '.tar' and q.stem.isdigit():
            if q.stem in out:
                raise SystemExit(f'STOP: blocco duplicato: {q.stem}')
            out[q.stem] = dict(sha256=hash_file(q))
    return out


def ingressi_signature(cfg, run_dir):
    i = cfg['ingressi']
    bundle = bundle_dir(cfg, run_dir)
    out = dict(bundle=files([bundle / n for n in
        ('input_manifest.json', 'frames.json', 'features.npz', 'whareformer.pt', 'effective_config.yaml', 'original_src')]))
    if not i.get('bundle'):
        out['originali'] = files([resolve(i[k]) for k in
            ('feature_ufficiali', 'checkpoint', 'config_whareformer', 'sorgente_whareformer')])
    if i.get('nuvole_blocchi'):
        out['blocchi'] = block_source(i['nuvole_blocchi'], i['rclone'])
    elif i['nuvole_allineate']:
        out['nuvole'] = files([resolve(p) / n for p in i['nuvole_allineate'] for n in
            ('per_observation.jsonl', 'world_clouds_aligned_fullres.npz')])
    return out
