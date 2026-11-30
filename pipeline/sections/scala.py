"""Sezione «scala»: alpha/beta per frame (profondità DA -> scena EPIC-Fields) con la mesh della cucina e il renderer
originale di Whareformer. Codice: pipeline/produzione_scala.py (stessa procedura della catena di P01_01, senza file
specifici di P01_01). Parametri: produzione.task (o quello della sezione «profondita»), produzione.mesh,
ingressi.sorgente_whareformer (o original_src del bundle), produzione.blocchi, facoltativo
produzione.profondita_da_drive = [rclone, radice] per leggere le mappe archiviate.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from ..util import hash_modules, resolve, ROOT, bundle_dir, section_dir

def RICHIEDE(cfg):
    return ('ingressi',) + (() if cfg['produzione']['task'] else ('profondita',))


def input_signature(cfg, run_dir):
    from ..provenance import files
    p = cfg['produzione']
    return files([task_dir(cfg, run_dir), resolve(p['mesh'])])


def config_part(cfg):
    p = cfg['produzione']
    return dict(video=cfg['video'], task=p['task'], mesh=p['mesh'], blocchi=p['blocchi'], drive=p['profondita_da_drive'])


def code_hashes():
    return hash_modules('scala.py', 'produzione_scala.py')


def task_dir(cfg, run_dir):
    p = cfg['produzione']
    if p.get('task'):
        return resolve(p['task'])
    rec = section_dir(cfg, run_dir, 'profondita') / 'profondita.json'
    if rec.exists():
        return resolve(json.loads(rec.read_text(encoding='utf-8'))['task'])
    raise SystemExit('STOP: indicare produzione.task o eseguire la sezione «profondita»')


def esegui(cfg, run_dir, out):
    p = cfg['produzione']
    if not p.get('mesh'):
        raise SystemExit('STOP: la sezione «scala» richiede produzione.mesh (mesh della scena EPIC-Fields)')
    py = resolve(p['python_scala']) if p.get('python_scala') else Path(sys.executable)
    cmd = [str(py), '-u', str(ROOT / 'pipeline' / 'produzione_scala.py'), '--task', str(task_dir(cfg, run_dir)),
           '--mesh', str(resolve(p['mesh'])), '--whareformer-src', str(bundle_dir(cfg, run_dir) / 'original_src'),
           '--out', str(out / 'alpha_beta')]
    if p.get('blocchi'):
        cmd += ['--blocchi', str(p['blocchi'])]
    if p.get('profondita_da_drive'):
        rc, base = p['profondita_da_drive']
        cmd += ['--profondita-da-drive', str(resolve(rc)) if '/' in str(rc) or '$' in str(rc) else rc, base]
    env = dict(os.environ)
    lib = py.parent.parent / 'lib'           # librerie dell'ambiente (OSMesa per il renderer offscreen)
    env['LD_LIBRARY_PATH'] = f"{lib}:{env.get('LD_LIBRARY_PATH', '')}"
    env.setdefault('PYOPENGL_PLATFORM', 'osmesa')
    subprocess.run(cmd, check=True, env=env)
    return sorted(str(q.relative_to(out)) for q in (out / 'alpha_beta').glob('block_*.jsonl'))
