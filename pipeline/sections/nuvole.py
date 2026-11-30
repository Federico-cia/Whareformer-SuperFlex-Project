"""Produzione di nuvole DA allineate e campioni D2 con pixel_policy=source.

Legge mappe DA, maschere, intrinseci e alpha/beta dal task e dagli input configurati.
I prodotti sono blocchi locali o archivi condivisi esplicitamente selezionati.
Per partire da intermedi acquisiti, spegnere la sezione e indicare ingressi.nuvole_blocchi.
L'esistenza del codice e il percorso dell'archivio non attestano che la produzione remota
sia già completa: copertura e checksum appartengono alla run effettivamente valutata.
"""
import subprocess
import sys

from ..util import hash_modules, resolve, ROOT, section_dir, python_paths

def RICHIEDE(cfg):
    return () if cfg['produzione'].get('alpha_beta') else ('scala',)


def config_part(cfg):
    return dict(video=cfg['video'], produzione=cfg['produzione'])



def code_hashes():
    return hash_modules('nuvole.py', 'produzione_nuvole.py')


def input_signature(cfg, run_dir):
    from ..provenance import files
    from .scala import task_dir
    p = cfg['produzione']
    paths = [task_dir(cfg, run_dir)] + [resolve(a) for a in (p.get('alpha_beta') or [])]
    if p.get('archivi_locali'):
        paths.append(resolve(p['archivi_locali']))
    # Profondità locale nel task; su Drive, attestare hash e dimensioni degli archivi raw.
    result = dict(locali=files(paths))
    if p.get('drive_base') and not p.get('profondita_locale'):
        import json
        rc = cfg['ingressi']['rclone']
        exe = str(resolve(rc)) if any(c in str(rc) for c in '/$~') else rc
        rows = json.loads(subprocess.run([exe, 'lsjson', f"{p['drive_base']}/02_profondita/da", '--files-only', '--hash', '--include', '*.tar'],
                                       capture_output=True,text=True,check=True).stdout)
        result['drive'] = {
            r['Name']: dict(size=r['Size'], md5={k.lower(): v for k, v in (r.get('Hashes') or {}).items()}.get('md5'))
            for r in rows
        }
        if any(not r['md5'] for r in result['drive'].values()):
            raise SystemExit('STOP: hash mancanti negli archivi di profondità')
    return result


def esegui(cfg, run_dir, out):
    p = cfg['produzione']
    ab = list(p.get('alpha_beta') or [])
    if not ab and (section_dir(cfg, run_dir, 'scala') / 'alpha_beta').is_dir():
        ab = [str(section_dir(cfg, run_dir, 'scala') / 'alpha_beta')]     # prodotti della sezione «scala»
    from .scala import task_dir
    task = task_dir(cfg, run_dir)
    missing = [k for k, v in (('alpha_beta', ab),) if not v]
    if missing or not (p.get('drive_base') or p.get('archivi_locali') or p.get('profondita_locale')):
        raise SystemExit(f'STOP: la sezione «nuvole» richiede alpha/beta (sezione «scala» o produzione.alpha_beta) e le '
                         f'mappe DA (produzione.profondita_locale, drive_base o archivi_locali); mancano: {missing}')
    cmd = [sys.executable, '-u', str(ROOT / 'pipeline' / 'produzione_nuvole.py'), '--task-root', str(task),
           '--alpha-beta-dir', *[str(resolve(a)) for a in ab], '--out', str(out / 'blocchi'),
           '--workers', str(p.get('processi', 6)), '--pythonpath', *python_paths()]
    if p.get('profondita_locale'):
        cmd.append('--depth-local')
    elif p.get('drive_base'):
        cmd += ['--rclone', str(cfg['ingressi']['rclone']), '--drive-base', p['drive_base']]
        if p.get('drive_dest'):
            cmd += ['--drive-dest', p['drive_dest']]
    else:
        cmd += ['--tar-dir', str(resolve(p['archivi_locali']))]
    if p.get('verifica_common'):
        cmd.append('--verifica-common')
    subprocess.run(cmd, check=True)
    produced = sorted(str(q.relative_to(out)) for q in (out / 'blocchi').rglob('*') if q.is_file())
    return produced
