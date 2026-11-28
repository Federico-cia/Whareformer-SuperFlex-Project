"""Inputs for testing SuperFlex on point-memory clouds (request of 26 November).

For one identity (oracle association, aligned v2 clouds) the point memory is replayed and,
at the last update, four clouds are written:
  top50      top 50% of rank(decayed weight) + rank(recency)  (strength_recency_selection)
  all        all active memory points
  confirmed  confirmed points (empty if none)
  best_view  the single observed cloud with most points (scene frame), as a one-view baseline
Memory clouds are in the object frame; SuperFlex normalises position and scale itself.
`--merge` collects all identities into a folder in the aligned format read by
prepare_observation_superflex.py (keys TEST/<identity>__<variant>).

  python3 build_superflex_memory_test.py --aligned A --identity pan --out DIR [--max-frame N]
  python3 build_superflex_memory_test.py --out DIR --merge
"""
import argparse
import json
from pathlib import Path

import numpy as np

from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory, strength_recency_selection


def safe(name):
    return ''.join(c if c.isalnum() else '_' for c in name)


def build(a):
    rows = [json.loads(l) for l in (a.aligned / 'per_observation.jsonl').read_text().splitlines()]
    rows = sorted([r for r in rows if r.get('status') == 'ok' and r['identity'] == a.identity
                   and (a.max_frame is None or r['frame'] <= a.max_frame)], key=lambda r: r['frame'])
    clouds = np.load(a.aligned / 'world_clouds_aligned_fullres.npz', allow_pickle=False)
    memory = PointShapeMemory('P01_01', a.identity, PointMemoryConfig())
    best, best_key = None, None
    for r in rows:
        p = clouds[r['key'].replace('/', '__')].astype(np.float64)
        if best is None or len(p) > len(best):
            best, best_key = p, r['key']
        memory.update(PointObservation(r['key'], int(r['frame']), r['frame'] / 60.0, p))
    s = memory.stream
    top = strength_recency_selection(memory, 0.5)
    variants = dict(top50=s.centers[top], all=s.centers, confirmed=s.centers[s.confirmed], best_view=best)
    a.out.mkdir(parents=True, exist_ok=True)
    name = safe(a.identity)
    np.savez_compressed(a.out / f'clouds_{name}.npz', **{k: v.astype(np.float32) for k, v in variants.items()})
    info = dict(identity=a.identity, observations=len(rows), last_frame=rows[-1]['frame'], updates=memory.valid_updates,
                radius=memory.radius, best_view_key=best_key, max_frame=a.max_frame,
                points={k: int(len(v)) for k, v in variants.items()},
                rule='top50 = top 50% of percentile(decayed weight) + percentile(-(t - last_seen))')
    (a.out / f'info_{name}.json').write_text(json.dumps(info, indent=1))
    print(json.dumps(info))


def merge(a):
    rows, arrays = [], {}
    for path in sorted(a.out.glob('clouds_*.npz')):
        name = path.stem[len('clouds_'):]
        with np.load(path) as z:
            for variant in z.files:
                if len(z[variant]) < 64:
                    continue
                key = f'TEST/{name}__{variant}'
                arrays[key.replace('/', '__')] = z[variant]
                rows.append(dict(key=key, frame=0, identity=name, variant=variant, status='ok', points=int(len(z[variant]))))
    target = a.out / 'aligned_format'
    target.mkdir(exist_ok=False)
    np.savez(target / 'world_clouds_aligned_fullres.npz', **arrays)
    (target / 'per_observation.jsonl').write_text('\n'.join(json.dumps(r) for r in rows) + '\n')
    print(json.dumps(dict(clouds=len(rows), keys=[r['key'] for r in rows])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--aligned', type=Path)
    ap.add_argument('--identity')
    ap.add_argument('--max-frame', type=int)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--merge', action='store_true')
    a = ap.parse_args()
    merge(a) if a.merge else build(a)


if __name__ == '__main__':
    main()
