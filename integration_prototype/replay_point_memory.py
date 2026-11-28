"""Offline replay of the point memory on real aligned clouds, with snapshots for visual checks.

Uses GT identities as an ORACLE association: it checks the memory fusion on real
data (alignment path, overlap f, growth, confirmation, cost) and saves the memory
point cloud at fixed update counts and around global-search events, together with
the aligned view, so that the memory can be inspected visually. Not a tracking result.

Example (from integration_prototype/):
  python3 replay_point_memory.py --aligned ../outputs/aligned_fullres_p01_20261122_v2 \
      --out ../outputs/point_memory_replay_X --workers 4 [--identities pan,fridge]
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import time

import numpy as np

from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory, voxelize

FIXED_CHECKPOINTS = (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def quantiles(values):
    v = np.asarray([x for x in values if x is not None], float)
    if not len(v):
        return None
    return {q: round(float(np.quantile(v, q / 100)), 4) for q in (5, 25, 50, 75, 95)}


def safe(name):
    return ''.join(c if c.isalnum() else '_' for c in name)


def snapshot(memory, cells_object, label, update, frame):
    """Memory output state + the view just fused (object frame), float32."""
    s = memory.stream
    return dict(label=label, update=update, frame=frame,
                points=s.centers.astype(np.float32), confirmed=s.confirmed.copy(),
                weights=s.decayed_weights(memory.last_timestamp).astype(np.float32),
                view=cells_object.astype(np.float32),
                rotation=memory.rotation.astype(np.float32), translation=memory.translation.astype(np.float32))


def run_identity(job):
    identity, obs_rows, aligned, fps, out, max_global_snapshots = job
    npz = np.load(Path(aligned) / 'world_clouds_aligned_fullres.npz', allow_pickle=False)
    config = PointMemoryConfig()
    memory = PointShapeMemory('P01_01', identity, config)
    paths, statuses, f_cam, f_final, seconds, chosen, angles, gaps = (Counter(), Counter(), [], [], [], Counter(), [], [])
    snaps, logs, previous_frame, globals_saved = [], [], None, 0
    last_accepted = None
    for r in obs_rows:
        points = npz[r['key'].replace('/', '__')].astype(np.float64)
        before = None
        if memory.initialized and globals_saved < max_global_snapshots:
            before = (memory.stream.centers.copy(), memory.stream.confirmed.copy())
        o = PointObservation(r['key'], int(r['frame']), r['frame'] / fps, points,
                             alignment_valid=bool(r.get('align_valid', True)))
        ok, d = memory.update(o)
        gap = None if previous_frame is None else r['frame'] - previous_frame
        previous_frame = r['frame']
        statuses[d['status'] if ok else d['reason']] += 1
        if ok:
            n = memory.valid_updates
            cells = voxelize(points, config.cell_fraction * memory.radius) @ memory.rotation + memory.translation
            last_accepted = (cells, n, r['frame'])
            paths[d['path']] += 1
            seconds.append(d['seconds'])
            if d['path'] != 'init':
                f_cam.append(d['f_camera'])
                f_final.append(d['f'])
            if d['path'] == 'global':
                chosen[d['chosen']] += 1
                angles.append(d['rotation_change_deg'])
                gaps.append(gap)
                if before is not None:
                    pre = dict(label=f'pre_global_{globals_saved}', update=n - 1, frame=r['frame'],
                               points=before[0].astype(np.float32), confirmed=before[1],
                               weights=np.zeros(len(before[1]), np.float32), view=np.empty((0, 3), np.float32),
                               rotation=np.eye(3, dtype=np.float32), translation=np.zeros(3, np.float32))
                    snaps.append(pre)
                    snaps.append(snapshot(memory, cells, f'post_global_{globals_saved}', n, r['frame']))
                    globals_saved += 1
            if n in FIXED_CHECKPOINTS:
                snaps.append(snapshot(memory, cells, f'update_{n}', n, r['frame']))
        logs.append(dict(identity=identity, key=r['key'], frame=r['frame'], gap_frames=gap,
                         raw_points=len(points), accepted=ok, **d))
    if last_accepted is not None and not any(s['label'] == f'update_{last_accepted[1]}' for s in snaps):
        snaps.append(snapshot(memory, last_accepted[0], 'final', last_accepted[1], last_accepted[2]))
    name = safe(identity)
    with open(Path(out) / 'logs' / f'{name}.jsonl', 'x', encoding='utf-8') as f:
        for row in logs:
            f.write(json.dumps(row, default=float) + '\n')
    arrays = {}
    for i, s in enumerate(snaps):
        for k in ('points', 'confirmed', 'weights', 'view', 'rotation', 'translation'):
            arrays[f'{i:03d}_{k}'] = s[k]
    meta = [dict(index=i, label=s['label'], update=s['update'], frame=s['frame'],
                 points=int(len(s['points'])), confirmed=int(s['confirmed'].sum())) for i, s in enumerate(snaps)]
    with open(Path(out) / 'snapshots' / f'{name}.npz', 'xb') as f:
        np.savez_compressed(f, meta_json=json.dumps(dict(identity=identity, radius=memory.radius, snapshots=meta)), **arrays)
    final = memory.snapshot()
    return identity, dict(
        observations=len(obs_rows), statuses=dict(statuses), paths=dict(paths), global_chosen=dict(chosen),
        radius=memory.radius, f_camera=quantiles(f_cam), f_final=quantiles(f_final),
        global_rotation_change_deg=quantiles(angles), global_gap_frames=quantiles(gaps),
        seconds_per_update=quantiles(seconds), seconds_total=round(float(sum(seconds)), 2),
        final_active=final.get('active'), final_confirmed=final.get('confirmed'), final_gate=final['gate'],
        snapshots=len(snaps))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--aligned', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--identities', help='Comma-separated identities (default: all)')
    ap.add_argument('--max-updates', type=int, default=0, help='Per identity, 0 = all')
    ap.add_argument('--fps', type=float, default=60.0)
    ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--max-global-snapshots', type=int, default=10)
    a = ap.parse_args()
    rows = [json.loads(line) for line in (a.aligned / 'per_observation.jsonl').read_text().splitlines()]
    rows = [r for r in rows if r.get('status') == 'ok']
    wanted = None if not a.identities else set(a.identities.split(','))
    by_identity = defaultdict(list)
    for r in rows:
        if wanted is None or r['identity'] in wanted:
            by_identity[r['identity']].append(r)
    missing = sorted((wanted or set()) - set(by_identity))
    if missing:
        raise ValueError(f'Identities not found: {missing}')
    jobs = []
    for identity, obs_rows in by_identity.items():
        obs_rows = sorted(obs_rows, key=lambda r: r['frame'])
        if len({r['frame'] for r in obs_rows}) != len(obs_rows):
            raise ValueError(f'{identity}: more than one observation per frame')
        if a.max_updates:
            obs_rows = obs_rows[:a.max_updates]
        jobs.append((identity, obs_rows, str(a.aligned), a.fps, str(a.out), a.max_global_snapshots))
    jobs.sort(key=lambda j: -sum(r['points'] for r in j[1]))       # largest first
    a.out.mkdir(parents=True, exist_ok=False)
    (a.out / 'logs').mkdir()
    (a.out / 'snapshots').mkdir()
    summary = dict(purpose='oracle-identity replay of point-memory fusion; not a tracking result',
                   aligned=str(a.aligned), inputs_sha256={n: sha(a.aligned / n) for n in ('per_observation.jsonl', 'summary.json')},
                   fps=a.fps, config=asdict(PointMemoryConfig()), max_updates=a.max_updates, identities={})
    started = time.perf_counter()
    with Pool(a.workers) as pool:
        for identity, result in pool.imap_unordered(run_identity, jobs):
            summary['identities'][identity] = result
            print(json.dumps(dict(identity=identity, observations=result['observations'], paths=result['paths'],
                                  seconds=result['seconds_total'], active=result['final_active'],
                                  confirmed=result['final_confirmed'], elapsed=round(time.perf_counter() - started))), flush=True)
    summary['seconds'] = round(time.perf_counter() - started, 1)
    (a.out / 'summary.json').write_text(json.dumps(summary, indent=2))
    print('REPLAY_OK', len(summary['identities']), 'identities', summary['seconds'], 's')


if __name__ == '__main__':
    main()
