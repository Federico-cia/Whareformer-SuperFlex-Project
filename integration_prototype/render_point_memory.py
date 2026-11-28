"""Render point-memory snapshots (from replay_point_memory.py) as PNG sheets.

For each identity: one column per snapshot (fixed update counts, final, and the
first global-search events). Row 1-2: memory in the object frame from two fixed
viewpoints (principal axes of the final memory), confirmed points dark, weak points
light. Row 3: the view fused at that update (red) over the memory (grey).

Example: python3 render_point_memory.py --replay ../outputs/point_memory_replay_X --out figures
"""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

MAX_POINTS = 15000


def subsample(p, n, seed=0):
    if len(p) <= n:
        return np.arange(len(p))
    return np.sort(np.random.default_rng(seed).choice(len(p), n, replace=False))


def axes_of(points):
    c = points.mean(0)
    _, v = np.linalg.eigh(np.cov((points - c).T))
    v = v[:, ::-1]
    if np.linalg.det(v) < 0:
        v[:, -1] *= -1
    return c, v


def render(npz_path, out_dir, max_columns):
    d = np.load(npz_path)
    meta = json.loads(str(d['meta_json']))
    snaps = meta['snapshots']
    if not snaps:
        return None
    fixed = [s for s in snaps if s['label'].startswith('update_') or s['label'] == 'final']
    events = [s for s in snaps if 'global' in s['label']]
    chosen = fixed[:max_columns] + events[:max(0, max_columns + 4 - len(fixed[:max_columns]))]
    chosen = sorted(chosen, key=lambda s: (s['update'], s['label'].startswith('post')))
    last = fixed[-1] if fixed else snaps[-1]
    center, basis = axes_of(d[f"{last['index']:03d}_points"].astype(float))
    proj = lambda p: (p - center) @ basis
    final_extent = proj(d[f"{last['index']:03d}_points"].astype(float))
    lim = np.quantile(np.abs(final_extent), 0.995, axis=0) * 1.15 + 1e-9
    cols = len(chosen)
    fig, ax = plt.subplots(3, cols, figsize=(3.0 * cols, 8.4), squeeze=False)
    for j, s in enumerate(chosen):
        i = s['index']
        pts = proj(d[f'{i:03d}_points'].astype(float))
        conf = d[f'{i:03d}_confirmed']
        view = d[f'{i:03d}_view'].astype(float)
        ids = subsample(pts, MAX_POINTS)
        for row, (a, b) in enumerate(((0, 1), (0, 2))):
            weak, strong = ids[~conf[ids]], ids[conf[ids]]
            ax[row, j].scatter(pts[weak, a], pts[weak, b], s=0.3, c='#9ecae1', linewidths=0)
            ax[row, j].scatter(pts[strong, a], pts[strong, b], s=0.3, c='#08306b', linewidths=0)
            ax[row, j].set_xlim(-lim[a], lim[a]); ax[row, j].set_ylim(-lim[b], lim[b])
            ax[row, j].set_aspect('equal'); ax[row, j].set_xticks([]); ax[row, j].set_yticks([])
        ax[2, j].scatter(pts[ids, 0], pts[ids, 1], s=0.3, c='#bdbdbd', linewidths=0)
        if len(view):
            v = proj(view)
            vid = subsample(v, MAX_POINTS // 2, 1)
            ax[2, j].scatter(v[vid, 0], v[vid, 1], s=0.3, c='#cb181d', linewidths=0)
        ax[2, j].set_xlim(-lim[0], lim[0]); ax[2, j].set_ylim(-lim[1], lim[1])
        ax[2, j].set_aspect('equal'); ax[2, j].set_xticks([]); ax[2, j].set_yticks([])
        ax[0, j].set_title(f"{s['label']}\nframe {s['frame']} · {s['points']} pt\n{s['confirmed']} confermati", fontsize=8)
    ax[0, 0].set_ylabel('asse 1 – asse 2', fontsize=8)
    ax[1, 0].set_ylabel('asse 1 – asse 3', fontsize=8)
    ax[2, 0].set_ylabel('vista fusa (rosso)\nsu memoria', fontsize=8)
    fig.suptitle(f"{meta['identity']} — r = {meta['radius']:.4f} unità scena; blu scuro confermati, celeste deboli", fontsize=10)
    fig.tight_layout()
    path = Path(out_dir) / f'{npz_path.stem}.png'
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--replay', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--max-columns', type=int, default=8)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for npz_path in sorted((a.replay / 'snapshots').glob('*.npz')):
        print(render(npz_path, a.out, a.max_columns), flush=True)


if __name__ == '__main__':
    main()
