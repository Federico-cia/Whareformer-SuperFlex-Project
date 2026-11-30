"""Collaudo delle sezioni a monte (profondita, scala, nuvole) contro la produzione esistente di P01_01.

Confronta, osservazione per osservazione (chiave), quanto rifatto da zero dalla pipeline su un sottoinsieme di frame
con quanto prodotto dalla catena di P01_01:
  osservazioni  immagine (sha), pixel della maschera (sha), intrinseci, posa, categoria   vs task P01_01 (batches)
  profondita    mappe Depth Anything                                                      vs 02_profondita/da su Drive
  scala         alpha, beta, c2w per immagine                                             vs alpha/beta della catena (o v2)
  nuvole        nuvole DA complete allineate e campioni                                   vs nuvole_da_source su Drive
Uscita: un JSON con conteggi e differenze massime; l'esito atteso è «identico» per osservazioni, nuvole (a parità di
profondità) e campioni; per profondità e alpha/beta si riportano le differenze numeriche (GPU e librerie possono
introdurre scarti minimi) e la loro propagazione.

Uso: python -m pipeline.collaudo_monte --run RUN_DIR --vecchio-task TASK_P01_01 --blocchi-vecchi 3,120
       --alpha-beta-vecchi DIR [DIR] --rclone RCLONE --drive-produzione BASE --drive-nuvole DEST --out esito.json
"""
import argparse
import io
import json
import subprocess
import tarfile
from pathlib import Path

import numpy as np


def drive_members(rclone, path, suffix):
    proc = subprocess.Popen([rclone, 'cat', path, '--retries', '3'], stdout=subprocess.PIPE)
    out = {}
    with tarfile.open(fileobj=proc.stdout, mode='r|') as tar:
        for m in tar:
            if m.isfile() and m.name.endswith(suffix):
                out[m.name] = tar.extractfile(m).read()
    proc.wait()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--vecchio-task', type=Path, required=True)
    ap.add_argument('--blocchi-vecchi', required=True)
    ap.add_argument('--alpha-beta-vecchi', type=Path, nargs='+', required=True)
    ap.add_argument('--rclone', required=True)
    ap.add_argument('--drive-produzione', required=True)
    ap.add_argument('--drive-nuvole', required=True)
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    task = Path(json.loads((a.run / 'profondita' / 'profondita.json').read_text(encoding='utf-8'))['task'])
    new_rows = {r['observation_key']: r for r in json.loads((task / 'inputs' / 'manifest.json').read_text(encoding='utf-8'))['observations']}
    report = {}
    # 1) osservazioni
    old_rows, old_block = {}, {}
    batches = json.loads((a.vecchio_task / 'batches.json').read_text(encoding='utf-8'))
    for b in map(int, a.blocchi_vecchi.split(',')):
        for r in json.loads(Path(batches[b]).read_text(encoding='utf-8'))['observations']:
            old_rows[r['observation_key']] = r; old_block[r['observation_key']] = f'{b:04d}'
    common = sorted(set(old_rows) & set(new_rows))
    fields = ('rgb_sha256', 'mask_pixel_sha256', 'intrinsics', 'camera_pose', 'category')
    diff = {f: [k for k in common if old_rows[k].get(f) != new_rows[k].get(f)] for f in fields}
    report['osservazioni'] = dict(vecchie=len(old_rows), nuove_nei_frame=len(new_rows), comuni=len(common),
                                  solo_vecchie=sorted(set(old_rows) - set(new_rows))[:20],
                                  diverse={f: dict(n=len(v), esempi=v[:5]) for f, v in diff.items()})
    # 2) profondità
    depth_diff, compared = [], 0
    by_block_rgb = {}
    for k in common:
        by_block_rgb.setdefault(old_block[k], set()).add(old_rows[k]['rgb_sha256'])
    new_pred = {p.parent.name: p for p in task.glob('geometry/*/da/*/prediction.npz')}
    for B, hashes in by_block_rgb.items():
        old = drive_members(a.rclone, f'{a.drive_produzione}/02_profondita/da/blocco_{B}.tar', 'prediction.npz')
        for name, data in old.items():
            h = name.split('/')[-2]
            if not any(x[:24] == h for x in hashes) or h not in new_pred:
                continue
            with np.load(io.BytesIO(data)) as z1, np.load(new_pred[h]) as z2:
                d1, d2 = z1['depth'], z2['depth']
            compared += 1
            depth_diff.append(float(np.abs(d1.astype(float) - d2.astype(float)).max()) if d1.shape == d2.shape else float('inf'))
    report['profondita'] = dict(immagini_confrontate=compared, identiche=sum(d == 0 for d in depth_diff),
                                differenza_massima=max(depth_diff) if depth_diff else None)
    # 3) alpha/beta
    old_ab = {}
    for d in a.alpha_beta_vecchi:
        for f in d.glob('block_*.jsonl'):
            for line in f.read_text(encoding='utf-8').splitlines():
                r = json.loads(line)
                if r.get('status') == 'ok':
                    old_ab.setdefault(r['rgb_sha256'], r)
    new_ab = {}
    for f in (a.run / 'scala' / 'alpha_beta').glob('block_*.jsonl'):
        for line in f.read_text(encoding='utf-8').splitlines():
            r = json.loads(line)
            if r.get('status') == 'ok':
                new_ab[r['rgb_sha256']] = r
    ab_common = sorted(set(old_ab) & set(new_ab) & {old_rows[k]['rgb_sha256'] for k in common})
    da = [abs(old_ab[h]['alpha'] - new_ab[h]['alpha']) for h in ab_common]
    db = [abs(old_ab[h]['beta'] - new_ab[h]['beta']) for h in ab_common]
    dc = [float(np.abs(np.asarray(old_ab[h]['c2w']) - np.asarray(new_ab[h]['c2w'])).max()) for h in ab_common]
    report['scala'] = dict(immagini_confrontate=len(ab_common), identiche=sum(x == 0 and y == 0 for x, y in zip(da, db)),
                           alpha_diff_max=max(da) if da else None, beta_diff_max=max(db) if db else None,
                           c2w_diff_max=max(dc) if dc else None,
                           align_valid_diversi=sum(bool(old_ab[h].get('align_valid')) != bool(new_ab[h].get('align_valid')) for h in ab_common))
    # 4) nuvole e campioni
    new_clouds = {}
    for d in (a.run / 'nuvole' / 'blocchi').glob('[0-9][0-9][0-9][0-9]'):
        z = np.load(d / 'world_clouds_aligned_fullres.npz'); s = np.load(d / 'campioni.npz')
        for k in z.files:
            new_clouds[k] = (z, s)
    cl_same, cl_diff, cl_max, sm_same = 0, 0, 0.0, 0
    for B in sorted(set(old_block[k] for k in common)):
        old = drive_members(a.rclone, f'{a.drive_nuvole}/{B}.tar', '.npz')
        oz = next((np.load(io.BytesIO(v)) for n, v in old.items() if n.endswith('world_clouds_aligned_fullres.npz')), None)
        os_ = next((np.load(io.BytesIO(v)) for n, v in old.items() if n.endswith('campioni.npz')), None)
        if oz is None:
            report.setdefault('nuvole_note', []).append(f'blocco {B} non presente su Drive')
            continue
        for k in common:
            name = k.replace('/', '__')
            if old_block[k] != B or name not in oz.files or name not in new_clouds:
                continue
            p1, p2 = oz[name], new_clouds[name][0][name]
            if p1.shape == p2.shape and np.array_equal(p1, p2):
                cl_same += 1
            else:
                cl_diff += 1
                if p1.shape == p2.shape:
                    cl_max = max(cl_max, float(np.abs(p1.astype(float) - p2.astype(float)).max()))
            if os_ is not None and np.array_equal(os_[name + '__campione'], new_clouds[name][1][name + '__campione']):
                sm_same += 1
    report['nuvole'] = dict(identiche=cl_same, diverse=cl_diff, differenza_massima=cl_max, campioni_identici=sm_same)
    a.out.write_text(json.dumps(report, indent=1), encoding='utf-8')
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
