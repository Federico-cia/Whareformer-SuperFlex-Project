"""Alpha/beta per frame: profondità Depth Anything (relativa) -> profondità della scena EPIC-Fields.

Stessa procedura della catena di P01_01 (strumenti_hpc/alpha_beta_p01/alpha_beta_p01.py, job 786174/786275 e
catena notturna), resa indipendente da file specifici di P01_01: per ogni frame del blocco, profondità della mesh
della scena renderizzata con la posa EPIC-Fields (PyrenderScene e colmap_pose_to_c2w del sorgente originale di
Whareformer, importati senza modifiche), sfondo statico = fuori dall'unione delle maschere di tutti gli oggetti del
frame (tutte le osservazioni del task con la stessa immagine), minimi quadrati depth_scena ~ alpha*depth_DA + beta
sui pixel statici con profondità della scena > 1e-6 (almeno 32). align_valid se alpha > 0 e finiti.

Uscita: OUT/block_NNNN.jsonl, una riga per frame (rgb_sha256, alpha, beta, c2w, static_pixels, align_valid,
mask_source, masks_in_union, depth_shape, prediction_sha256), ingresso di produzione_nuvole.py.

Uso: python produzione_scala.py --task TASK --mesh mesh.ply --whareformer-src ORIGINAL_SRC --out DIR --blocchi 0-215
     [--profondita-da-drive RCLONE BASE]  (mappe DA archiviate su Drive invece che nel task)
"""
import argparse
import ast
import hashlib
import io
import json
import math
import subprocess
import tarfile
import time
from pathlib import Path

import numpy as np


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def symbols(path, names, ns):
    """Importa solo le funzioni/classi indicate dal sorgente originale (senza le sue dipendenze non usate)."""
    tree = ast.parse(Path(path).read_text())
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    if {n.name for n in nodes} != set(names):
        raise SystemExit(f'STOP: {names} non trovati in {path}')
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), ns)


def read_mask(path, shape):
    import cv2
    m = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if m is None:
        raise FileNotFoundError(path)
    if m.ndim == 3:
        m = m[..., 0]
    if m.shape != shape:
        m = cv2.resize((m > 0).astype(np.uint8), (shape[1], shape[0]), interpolation=cv2.INTER_NEAREST)
    return m > 0


def fit(depth, scene_depth, union):
    static = (~union) & (scene_depth > 1e-6)
    n = int(static.sum())
    if n < 32:
        return None, None, n
    A = np.stack([depth[static], np.ones(n)], -1)
    alpha, beta = (float(v) for v in np.linalg.lstsq(A, scene_depth[static], rcond=None)[0])
    return alpha, beta, n


def depth_source(a, B):
    """nome -> bytes delle prediction.npz del blocco (dal task o dall'archivio su Drive)."""
    if a.profondita_da_drive is None:
        return lambda h: (a.task / 'geometry' / B / 'da' / h[:24] / 'prediction.npz').read_bytes() \
            if (a.task / 'geometry' / B / 'da' / h[:24] / 'prediction.npz').is_file() else None
    rclone, base = a.profondita_da_drive
    proc = subprocess.Popen([rclone, 'cat', f'{base}/02_profondita/da/blocco_{B}.tar', '--retries', '3'], stdout=subprocess.PIPE)
    data = {}
    with tarfile.open(fileobj=proc.stdout, mode='r|') as tar:
        for m in tar:
            if m.name.endswith('/prediction.npz'):
                data[m.name.split('/')[-2]] = tar.extractfile(m).read()
    proc.wait()
    return lambda h: data.get(h[:24])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--task', type=Path, required=True)
    ap.add_argument('--mesh', type=Path, required=True)
    ap.add_argument('--whareformer-src', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--blocchi')
    ap.add_argument('--profondita-da-drive', nargs=2, metavar=('RCLONE', 'BASE'))
    a = ap.parse_args()
    import pyrender, trimesh
    ns = dict(np=np, pyrender=pyrender, trimesh=trimesh)
    utils = a.whareformer_src / 'feature_extraction/utils'
    symbols(utils / 'epic_utils.py', ['qvec2rotmat', 'colmap_pose_to_c2w'], ns)
    symbols(utils / 'models.py', ['PyrenderScene'], ns)
    mesh_sha = sha(a.mesh)
    batches = json.loads((a.task / 'batches.json').read_text())
    by_rgb = {}
    for path in batches:                      # maschere di tutti gli oggetti di ogni immagine
        for r in json.loads(Path(path).read_text())['observations']:
            by_rgb.setdefault(Path(r['rgb']).name, set()).add(r['mask'])
    lo, hi = (map(int, a.blocchi.split('-')) if a.blocchi else (0, len(batches) - 1))
    a.out.mkdir(parents=True, exist_ok=True)
    scene, params = None, None
    for b in range(lo, min(hi, len(batches) - 1) + 1):
        B = f'{b:04d}'; target = a.out / f'block_{B}.jsonl'
        if target.exists():
            continue
        started, records = time.time(), []
        rows = json.loads(Path(batches[b]).read_text())['observations']
        frames = {}
        for r in rows:
            frames.setdefault(r['rgb_sha256'], r)
        get = depth_source(a, B)
        for key, r in sorted(frames.items(), key=lambda kv: kv[1]['frame_index']):
            rec = dict(block=b, frame_index=r['frame_index'], rgb_sha256=key, rgb=r.get('rgb'), intrinsics=r['intrinsics'],
                       expected_frame_objects=r.get('expected_frame_objects'))
            try:
                data = get(key)
                if data is None:
                    rec['status'] = 'dense_map_missing'; records.append(rec); continue
                with np.load(io.BytesIO(data), allow_pickle=False) as z:
                    depth = z['depth'].astype(float)
                pose = np.asarray(r['camera_pose'], float)
                c2w = ns['colmap_pose_to_c2w'](pose[:4], pose[4:], 1.0)
                H, W = depth.shape
                p = [W, H] + [float(v) for v in r['intrinsics']]
                if p != params:
                    scene, params = ns['PyrenderScene'](str(a.mesh), p, 1.0), p
                paths = by_rgb.get(Path(r['rgb']).name, set())
                union = np.zeros(depth.shape, bool)
                for m in paths:
                    union |= read_mask(m, depth.shape)
                alpha, beta, n = fit(depth, scene.get_scene_depth(c2w), union)
                valid = alpha is not None and alpha > 0 and math.isfinite(alpha) and math.isfinite(beta)
                rec.update(status='ok', alpha=alpha, beta=beta, static_pixels=n, align_valid=bool(valid),
                           mask_source='all_objects' if paths else 'none', masks_in_union=len(paths),
                           depth_shape=list(depth.shape), c2w=np.asarray(c2w).tolist(),
                           prediction_sha256=hashlib.sha256(data).hexdigest(), mesh_sha256=mesh_sha)
            except Exception as e:
                rec.update(status='failed', error=repr(e)[:300])
            records.append(rec)
        tmp = target.with_suffix('.tmp')
        tmp.write_text(''.join(json.dumps(x) + '\n' for x in records))
        tmp.replace(target)
        print(json.dumps(dict(block=B, frames=len(records), ok=sum(x.get('status') == 'ok' for x in records),
                              align_valid=sum(bool(x.get('align_valid')) for x in records),
                              seconds=round(time.time() - started, 1))), flush=True)


if __name__ == '__main__':
    main()
