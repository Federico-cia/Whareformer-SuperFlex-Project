"""Sezione «profondita»: task del video (osservazioni con maschera VISOR e camera EPIC-Fields, blocchi) e mappe
Depth Anything per blocco (GPU). Codice: pipeline/produzione_task.py (procedura del produttore solo-DA verificato
per P01_02, senza la dipendenza da SuperFlex). Parametri: produzione.impostazioni (settings.json: video, task,
frames = frames.json del bundle, fields, mapping, annotations, rgb_tar, config_profondita con modello e revisione
DA, python_da) e produzione.blocchi ("lo-hi"; vuoto = tutti).
"""
import json
import subprocess
import sys

from ..util import hash_modules, resolve, ROOT, bundle_dir, python_paths

RICHIEDE = ('ingressi',)


def config_part(cfg):
    return dict(video=cfg['video'], impostazioni=cfg['produzione']['impostazioni'], blocchi=cfg['produzione']['blocchi'])


def code_hashes():
    return hash_modules('profondita.py', 'produzione_task.py')


def input_signature(cfg, run_dir):
    from ..provenance import files
    from ..produzione_task import settings
    path = resolve(cfg['produzione']['impostazioni'])
    raw = json.loads(path.read_text(encoding='utf-8'))
    s = settings(path, None if 'frames' in raw else bundle_dir(cfg, run_dir) / 'frames.json')
    return files([path] + [s[k] for k in ('task', 'frames', 'fields', 'mapping', 'annotations', 'rgb_tar', 'config_profondita')])


def esegui(cfg, run_dir, out):
    p = cfg['produzione']
    if not p.get('impostazioni'):
        raise SystemExit('STOP: la sezione «profondita» richiede produzione.impostazioni (settings.json)')
    script, imp = ROOT / 'pipeline' / 'produzione_task.py', str(resolve(p['impostazioni']))
    paths = python_paths()
    py = str(resolve(p['python_prepara'])) if p.get('python_prepara') else sys.executable
    # senza «frames» nelle impostazioni si usa frames.json del bundle (anche quello costruito dalla sezione «ingressi»)
    frames = [] if 'frames' in json.loads(open(imp, encoding='utf-8').read()) else ['--frames', str(bundle_dir(cfg, run_dir) / 'frames.json')]
    subprocess.run([py, '-u', str(script), 'prepara', '--impostazioni', imp, *frames], check=True)
    cmd = [sys.executable, '-u', str(script), 'profondita', '--impostazioni', imp, *frames, '--pythonpath', *paths]
    if p.get('blocchi'):
        cmd += ['--blocchi', str(p['blocchi'])]
    subprocess.run(cmd, check=True)
    s = json.loads(open(imp, encoding='utf-8').read())
    task = (resolve(p['impostazioni']).parent / s['task']).resolve()
    (out / 'profondita.json').write_text(json.dumps(dict(task=str(task), blocchi=p.get('blocchi'),
                                                         copertura=json.loads((task / 'coverage.json').read_text(encoding='utf-8'))), indent=1), encoding='utf-8')
    return ['profondita.json']
