"""Visibility test on one object (pan or chopping board), oracle identity, real aligned clouds.

Runs one variant per call (base PointShapeMemory, visibility 'depth', visibility 'mask')
and saves snapshots; --render draws the comparison once all variants exist.
Inputs: aligned v2 clouds (per_observation.jsonl + world_clouds_aligned_fullres.npz) and the
HPC extraction (visibility_inputs_<name>.npz + manifest_<name>.json, name = identity with _: raw DA depth, other objects' masks).
Scene depth = alpha * d_DA + beta with the alpha/beta of the observation.

  python3 replay_visibility_pan.py --aligned A --inputs DIR --out OUT --variant base|depth|mask
  python3 replay_visibility_pan.py --out OUT --render
"""
import argparse
import json
from pathlib import Path
import time

import numpy as np

from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory
from visibility_memory import VisibilityConfig, VisibilityObservation, VisibilityPointMemory

CHECKPOINTS = (10, 20, 50, 100, 150, 200, 300)


def safe(name):
    return ''.join(c if c.isalnum() else '_' for c in name)


def run(a):
    rows = [json.loads(l) for l in (a.aligned / 'per_observation.jsonl').read_text().splitlines()]
    rows = sorted([r for r in rows if r.get('status') == 'ok' and r['identity'] == a.identity], key=lambda r: r['frame'])
    clouds = np.load(a.aligned / 'world_clouds_aligned_fullres.npz', allow_pickle=False)
    name = safe(a.identity)
    inputs = np.load(a.inputs / f'visibility_inputs_{name}.npz', allow_pickle=False)
    manifest = {r['key']: r for r in json.loads((a.inputs / f'manifest_{name}.json').read_text())}
    wanted = set(manifest)
    if a.variant == 'base':
        memory = PointShapeMemory('P01_01', a.identity, PointMemoryConfig())
    else:
        memory = VisibilityPointMemory('P01_01', a.identity, PointMemoryConfig(), VisibilityConfig(variant=a.variant))
    snaps, log, skipped, started = {}, [], 0, time.perf_counter()
    rows = [r for r in rows if r['key'] in wanted]          # the tested segment only
    for r in rows:
        tag = r['key'].replace('/', '__')
        info = manifest.get(r['key'], {})
        if info.get('status') != 'ok':
            skipped += 1
            continue
        points = clouds[tag].astype(np.float64)
        depth = r['alpha'] * inputs[tag + '__depth'].astype(np.float64) + r['beta']
        shape = tuple(info['depth_shape'])
        others = np.unpackbits(inputs[tag + '__others'])[:shape[0] * shape[1]].reshape(shape).astype(bool)
        w2c = np.linalg.inv(np.asarray(r['c2w'], float))
        if a.variant == 'base':
            o = PointObservation(r['key'], int(r['frame']), r['frame'] / 60.0, points)
        else:
            o = VisibilityObservation(r['key'], int(r['frame']), r['frame'] / 60.0, points,
                                      camera=dict(world_to_camera=w2c, intrinsics=r['intrinsics']),
                                      depth=depth, other_objects=others)
        ok, d = memory.update(o)
        log.append(dict(key=r['key'], frame=r['frame'], accepted=ok, **{k: v for k, v in d.items()}))
        n = memory.valid_updates
        if ok and (n in CHECKPOINTS or r is rows[-1]):
            s = memory.stream
            shown = (s.confirmed if a.variant == 'base' else memory.reliable_mask())
            snaps[f'{n:04d}_points'] = s.centers.astype(np.float32)
            snaps[f'{n:04d}_shown'] = shown.copy()
            snaps[f'{n:04d}_frame'] = np.array(r['frame'])
    if memory.initialized and f'{memory.valid_updates:04d}_points' not in snaps:
        s = memory.stream
        snaps[f'{memory.valid_updates:04d}_points'] = s.centers.astype(np.float32)
        snaps[f'{memory.valid_updates:04d}_shown'] = (s.confirmed if a.variant == 'base' else memory.reliable_mask()).copy()
        snaps[f'{memory.valid_updates:04d}_frame'] = np.array(rows[-1]['frame'])
    a.out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(a.out / f'{safe(a.identity)}_{a.variant}.npz', **snaps)
    with open(a.out / f'{safe(a.identity)}_{a.variant}_log.jsonl', 'w', encoding='utf-8') as f:
        for row in log:
            f.write(json.dumps(row, default=float) + '\n')
    summary = dict(variant=a.variant, updates=memory.valid_updates, skipped_without_inputs=skipped,
                   active=len(memory.stream) if memory.initialized else 0,
                   shown=int(snaps[f'{memory.valid_updates:04d}_shown'].sum()) if memory.initialized else 0,
                   seconds=round(time.perf_counter() - started, 1))
    (a.out / f'{safe(a.identity)}_{a.variant}_summary.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))


def render(a):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    name = safe(a.identity)
    variants = [v for v in ('base', 'depth', 'mask') if (a.out / f'{name}_{v}.npz').exists()]
    data = {v: np.load(a.out / f'{name}_{v}.npz') for v in variants}
    steps = sorted({int(k[:4]) for k in data['base'].files if k.endswith('_points')})
    last = data['base'][f'{steps[-1]:04d}_points'].astype(float)
    c = last.mean(0)
    _, vec = np.linalg.eigh(np.cov((last - c).T))
    basis = vec[:, ::-1]
    lim = np.quantile(np.abs((last - c) @ basis), 0.995, axis=0) * 1.1
    titles = dict(base='base: punti confermati', depth='visibilità, profondità: affidabili',
                  mask='visibilità, maschera: affidabili')
    fig, ax = plt.subplots(len(variants), len(steps), figsize=(3.0 * len(steps), 3.0 * len(variants)), squeeze=False)
    for i, v in enumerate(variants):
        for j, n in enumerate(steps):
            key = f'{n:04d}_points'
            ax[i, j].set_xticks([]); ax[i, j].set_yticks([]); ax[i, j].set_aspect('equal')
            ax[i, j].set_xlim(-lim[0], lim[0]); ax[i, j].set_ylim(-lim[1], lim[1])
            if key not in data[v].files:
                continue
            p = (data[v][key].astype(float) - c) @ basis
            shown = data[v][f'{n:04d}_shown']
            ax[i, j].scatter(p[~shown, 0], p[~shown, 1], s=0.2, c='#d9d9d9', linewidths=0)
            ax[i, j].scatter(p[shown, 0], p[shown, 1], s=0.2, c='#08306b', linewidths=0)
            if i == 0:
                ax[i, j].set_title(f'aggiornamento {n}\nframe {int(data[v][f"{n:04d}_frame"])}', fontsize=8)
            ax[i, j].text(0.02, 0.02, f'{int(shown.sum())}/{len(p)}', transform=ax[i, j].transAxes, fontsize=7)
        ax[i, 0].set_ylabel(titles[v], fontsize=8)
    fig.suptitle(f'{a.identity}: blu = punti usati come ricostruzione, grigio = altri punti in memoria', fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out / f'confronto_{name}.png', dpi=110)
    print(a.out / f'confronto_{name}.png')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--aligned', type=Path)
    ap.add_argument('--inputs', type=Path)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--identity', default='pan')
    ap.add_argument('--variant', choices=('base', 'depth', 'mask'))
    ap.add_argument('--render', action='store_true')
    a = ap.parse_args()
    if a.render:
        render(a)
    else:
        if not (a.aligned and a.inputs and a.variant):
            raise SystemExit('--aligned, --inputs and --variant required')
        run(a)


if __name__ == '__main__':
    main()
