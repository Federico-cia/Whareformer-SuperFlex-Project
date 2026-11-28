"""Extended variant replay, parallel per (variant, track) (27 November 2026).

Same rules as replay_memory_variants.py (imported: variants, publication rule, analysis), for the
larger set of aligned clouds produced block by block (build_aligned_blocks.py). Track memories are
independent, so each (variant, track) is replayed on its own along the tracker's actual associations
(export of run 794374): this spreads the work over the CPUs and lets a per-unit deadline stop the
heaviest tracks (e.g. fridge) without losing the others; the analysis then uses only the pairs
available to every variant. D2 descriptors are stored as float32 (ranking only; the exact
reproduction of the live run is checked by replay_memory_variants.py on the original set).

Usage: python replay_memory_variants_tracks.py --export export_pm.jsonl --w0 W0.jsonl
       --aligned DIR [DIR ...] --out NEW [--workers 8] [--variants a,b] [--deadline-minutes 450]
"""
import argparse, json, os, sys, time
from dataclasses import asdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay_memory_variants as R     # noqa: E402

G = R.G
SNAP_MAX_POINTS = 100_000   # per saved snapshot (visual report)

# Candidates of the extended run (27 Nov, Marco): same rules as the 7% run, plus tau 0.95 combined with
# the object-frame clock (y = 60) and a bank of key views that also holds the most recent view. top50 dropped.
V = dict(R.VARIANTS)
V['riferimento'] = (dict(), ('ultima_vista', 'banco_viste', 'banco_recente'))
V['tau_0.95_frame_oggetto_y60'] = (dict(tau=0.95, clock='object_frames', decay_rate=1 / 60, confirm_after=180.0), ())


class MultiAligned:
    """Several aligned-cloud folders (v2 + one per block); the first folder wins on duplicate keys."""
    def __init__(self, folders):
        self.rows, self.where, self.npz = {}, {}, {}
        for i, folder in enumerate(map(Path, folders)):
            for line in (folder / 'per_observation.jsonl').read_text().splitlines():
                r = json.loads(line)
                if r.get('status') == 'ok' and r['key'] not in self.rows:
                    self.rows[r['key']], self.where[r['key']] = r, i
            self.npz[i] = folder / 'world_clouds_aligned_fullres.npz'
        self._open = {}

    def points(self, key):
        i = self.where[key]
        if i not in self._open:
            self._open[i] = np.load(self.npz[i], allow_pickle=False)
        return self._open[i][key.replace('/', '__')].astype(float)


def query_worker(key):
    from point_memory_pipeline import shape_feature
    if 'aligned' not in G:
        G['aligned'] = MultiAligned(G['aligned_dirs'])
    p = G['aligned'].points(key)
    return key, shape_feature(p)[1].astype(np.float32), R.rms_radius(p)


def unit(job):
    """One variant, one track: replay its updates and score it against every detection that had it as candidate."""
    name, tid = job
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory, strength_recency_selection
    from point_memory_pipeline import shape_feature
    aligned = MultiAligned(G['aligned_dirs'])
    overrides, extras = V[name]
    cfg = PointMemoryConfig(**overrides)
    outputs = (name,) + extras
    queries, deadline, started = G['queries'], G['deadline'], time.perf_counter()
    pairs = {o: [] for o in outputs}
    published, memory, last_view, bank, bank_t = {}, None, None, [], -np.inf
    last_assigned, complete, last_frame = None, True, None
    stats = dict(accepted=0, rejected={}, unpublished=0)
    snaps, names_seen = {}, {}

    def snapshot(m, label, frame):
        # every track (27 Nov, Marco: visual report of all objects); large memories saved as a
        # fixed random subset of SNAP_MAX_POINTS points (visual check only, counts kept in meta)
        s = m.stream
        keep = np.arange(len(s.centers))
        if len(keep) > SNAP_MAX_POINTS:
            keep = np.sort(np.random.default_rng(0).choice(len(keep), SNAP_MAX_POINTS, replace=False))
        name = max(names_seen, key=names_seen.get) if names_seen else None
        snaps[f'{tid}__{label}__points'] = s.centers[keep].astype(np.float32)
        snaps[f'{tid}__{label}__confirmed'] = s.confirmed[keep].copy()
        snaps[f'{tid}__{label}__weights'] = s.decayed_weights(m.last_clock)[keep].astype(np.float32)
        snaps[f'{tid}__{label}__meta'] = np.array(json.dumps(dict(
            frame=frame, updates=m.valid_updates, name=name, names=names_seen, gate=m.gate(),
            active=int(len(s.centers)), confirmed=int(s.confirmed.sum()), saved=int(len(keep)))))

    for f in G['track_frames'][tid]:
        if time.time() > deadline:
            complete = False
            break
        last_frame = f['frame']
        gap = f['t'] - last_assigned if last_assigned is not None else np.inf
        if tid in f['tids']:
            for key in f['keys']:
                q = queries.get(key)
                if q is None:
                    continue
                for o in outputs:
                    if o == 'banco_recente':      # min over the key views and the most recent view
                        eb, el = published.get('banco_viste'), published.get('ultima_vista')
                        if eb is None or el is None:
                            continue
                        ds = np.abs(eb[0] - q[0]).mean(1); j = int(np.argmin(ds))
                        dl = float(np.abs(el[0] - q[0]).mean())
                        d, s = (dl, el[1]) if dl < ds[j] else (float(ds[j]), float(eb[1][j]))
                        pairs[o].append((f['frame'], key, d, s, gap))
                        continue
                    e = published.get(o)
                    if e is None:
                        continue
                    if o == 'banco_viste':
                        ds = np.abs(e[0] - q[0]).mean(1); j = int(np.argmin(ds))
                        pairs[o].append((f['frame'], key, float(ds[j]), float(e[1][j]), gap))
                    else:
                        pairs[o].append((f['frame'], key, float(np.abs(e[0] - q[0]).mean()), e[1], gap))
        for key, t in f['assign'].items():
            if t != tid:
                continue
            last_assigned = f['t']
            if key not in aligned.rows:
                continue
            row = aligned.rows[key]
            obs = PointObservation(key, f['frame'], f['t'], aligned.points(key), bool(row.get('align_valid', True)))
            m = memory if memory is not None else PointShapeMemory('P01_01', tid, cfg)
            ok, diag = m.update(obs)
            if not ok:
                stats['rejected'][diag['reason']] = stats['rejected'].get(diag['reason'], 0) + 1
                continue
            memory = m
            stats['accepted'] += 1
            nm = f['names'][f['keys'].index(key)]
            names_seen[nm] = names_seen.get(nm, 0) + 1
            if m.valid_updates in R.SNAP_UPDATES:
                snapshot(m, f'u{m.valid_updates:04d}', f['frame'])
            new_key_view = False
            q = queries.get(key)
            if q is not None:
                last_view = (q[0], q[1])
                if f['t'] - bank_t >= 0.5:
                    bank.append((q[0], q[1])); bank_t = f['t']; new_key_view = True
            if not m.gate():
                continue
            for o in outputs:
                try:
                    if o == name:
                        pts = m.output_points()
                        published[o] = (shape_feature(pts)[1].astype(np.float32), R.rms_radius(pts))
                    elif o == 'top50':
                        pts = m.stream.centers[strength_recency_selection(m, 0.5)]
                        published[o] = (shape_feature(pts)[1].astype(np.float32), R.rms_radius(pts))
                    elif o == 'ultima_vista' and last_view is not None:
                        published[o] = last_view
                    elif o == 'banco_viste' and bank and (new_key_view or o not in published):
                        published[o] = (np.stack([b[0] for b in bank]), np.array([b[1] for b in bank]))
                except ValueError:
                    stats['unpublished'] += 1
    if memory is not None and memory.initialized:
        snapshot(memory, 'finale', memory.last_frame)
    return dict(variant=name, tid=tid, outputs=list(outputs), pairs={o: pairs[o] for o in outputs}, snaps=snaps,
                complete=complete, last_frame=last_frame, seconds=round(time.perf_counter() - started, 1),
                config=asdict(cfg), **stats)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--export', type=Path, required=True)
    ap.add_argument('--w0', type=Path, required=True)
    ap.add_argument('--aligned', type=Path, nargs='+', required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--variants', help='comma-separated subset (default: all)')
    ap.add_argument('--deadline-minutes', type=float, default=450.0, help='units stop after this many minutes from start')
    ap.add_argument('--max-frames', type=int)
    a = ap.parse_args()
    names = a.variants.split(',') if a.variants else list(V)
    if 'riferimento' not in names or any(n not in V for n in names):
        raise ValueError('Unknown variant or missing reference')
    a.out.mkdir(parents=True, exist_ok=False)
    t0 = time.time()
    G.update(aligned_dirs=[str(p) for p in a.aligned], out=a.out, deadline=t0 + 60 * a.deadline_minutes)
    G['frames'] = frames = R.load_export(a.export, a.max_frames)
    aligned = MultiAligned(a.aligned)
    keys = sorted({k for f in frames for k in f['keys'] if k in aligned.rows})
    with Pool(a.workers) as pool:
        res = pool.map(query_worker, keys, chunksize=32)
    G['queries'] = {k: (d2, s) for k, d2, s in res}
    G['scales'] = {k: s for k, _, s in res}
    # frames relevant to each track: candidate with at least one cloud, or associated
    track_frames, cost = {}, {}
    for f in frames:
        has_q = any(k in G['queries'] for k in f['keys'])
        for t in set(f['tids']) | set(f['assign'].values()):
            if t in f['assign'].values() or has_q:
                track_frames.setdefault(t, []).append(f)
        for k, t in f['assign'].items():
            if k in aligned.rows:
                cost[t] = cost.get(t, 0) + 1
    G['track_frames'] = track_frames
    jobs = sorted(((n, t) for n in names for t in cost), key=lambda j: -cost[j[1]])
    print(json.dumps(dict(frames=len(frames), clouds=len(keys), tracks=len(cost), units=len(jobs),
                          seconds=round(time.time() - t0))), flush=True)
    merged, units = {}, []
    with Pool(a.workers) as pool:
        for r in pool.imap_unordered(unit, jobs):
            for o, p in r['pairs'].items():
                merged.setdefault(o, []).extend((fr, k, r['tid'], d, s, g) for fr, k, d, s, g in p)
            if r['snaps']:
                np.savez_compressed(a.out / f"snapshots_{r['variant']}_{r['tid']}.npz", **r['snaps'])
            units.append({k: r[k] for k in ('variant', 'tid', 'complete', 'last_frame', 'seconds', 'accepted', 'rejected', 'unpublished')})
            print(json.dumps(units[-1]), flush=True)
    for o, p in merged.items():
        np.savez_compressed(a.out / f'pairs_{o}.npz', frame=np.array([x[0] for x in p], np.int64),
                            key=np.array([x[1] for x in p]), tid=np.array([x[2] for x in p]),
                            d=np.array([x[3] for x in p], np.float64), s_track=np.array([x[4] for x in p], np.float64),
                            gap=np.array([x[5] for x in p], np.float64))
    outputs = [o for n in names for o in (n,) + V[n][1]]
    report = R.analyse(frames, a.w0, a.out, outputs)
    (a.out / 'summary.json').write_text(json.dumps(dict(aligned=[str(p) for p in a.aligned], clouds=len(keys),
                                                         tracks=len(cost), units=units,
                                                         incomplete=[u for u in units if not u['complete']],
                                                         seconds=round(time.time() - t0, 1)), indent=1, default=str))
    print('REPLAY_TRACKS_OK', flush=True)


if __name__ == '__main__':
    main()
