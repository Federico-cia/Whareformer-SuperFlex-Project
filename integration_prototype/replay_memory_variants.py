"""Memory variants replayed along the tracker's actual associations (27 November 2026).

In diagnostic mode (w = 0) the point memory never changes the associations, so every memory
variant can be evaluated without re-running the tracker: the associations, candidate tracks and
timestamps of run 794374 (export_pm.jsonl) are replayed, each variant rebuilds the memory of every
track from the aligned clouds, publishes its D2 descriptor after each accepted update (same rules
as PointMemoryPipeline) and is scored on the same detection-track pairs.

Variants (decided with Marco, 27 Nov): reference; tau 0.95; confirmation after 3 s; 3 s + weight
cap 30 + lambda 1e-2; 3 s + lambda 3e-2; object-frame clock with half-life y = 60, 180, 360 frames and
confirmation after 180 object frames; top-50% strength+recency output; last view and bank of views
(no fusion; one key view at most every 0.5 s per track, nearest view wins). The reference must reproduce the distances exported by the live run: checked.

Analysis: label = the track paired with the detection's object name by the IDF1 matching of the W0
run (diagnostic, after the fact). Main metric fixed before the run: share of detections whose
correct track is the nearest candidate (top-1), on the pairs available to every variant; also
top-3, chance level, AUC, per object, per time since the correct track was last associated, and
with an absolute-scale term added to D2.

Usage: python replay_memory_variants.py --export export_pm.jsonl --w0 W0.jsonl --aligned ALIGNED
       --out NEW_FOLDER [--workers 8] [--max-frames N] [--variants a,b]
"""
import argparse, json, os, sys, time
from dataclasses import asdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

VARIANTS = {   # name -> (memory config overrides, extra outputs of the same worker)
    'riferimento': (dict(), ('top50', 'ultima_vista', 'banco_viste')),
    'tau_0.95': (dict(tau=0.95), ()),
    'conferma_3s': (dict(confirm_after=3.0), ()),
    'conferma_3s_tetto30_lambda1e-2': (dict(confirm_after=3.0, weight_cap=30.0, decay_rate=1e-2), ()),
    'conferma_3s_lambda3e-2': (dict(confirm_after=3.0, decay_rate=3e-2), ()),
    'frame_oggetto_y60': (dict(clock='object_frames', decay_rate=1 / 60, confirm_after=180.0), ()),
    'frame_oggetto_y180': (dict(clock='object_frames', decay_rate=1 / 180, confirm_after=180.0), ()),
    'frame_oggetto_y360': (dict(clock='object_frames', decay_rate=1 / 360, confirm_after=180.0), ()),
}
G = {}   # globals shared with forked workers: frames, queries, args
SNAP_NAMES = ('chopping board', 'pan', 'carrot')     # moved objects: memory saved for visual checks
SNAP_UPDATES = (50, 100, 200, 300, 500, 800, 1200)  # valid updates of the track at which to save


def rms_radius(points):
    p = np.asarray(points, float)
    return float(np.sqrt(np.mean(np.sum((p - p.mean(0)) ** 2, 1))))


def load_export(path, max_frames=None):
    frames = []
    for n, line in enumerate(open(path, encoding='utf-8')):
        if max_frames is not None and n >= max_frames:
            break
        r = json.loads(line)
        frames.append(dict(frame=int(r['frame_index']), t=float(r['timestamp']), keys=r['keys'], names=r['names'],
                           geo=r['has_geometry'], tids=[str(t) for t in r['track_ids']],
                           assign={k: str(v) for k, v in r['assignments'].items()},
                           dist=r['distances'] if any(r['has_geometry']) else None))
    return frames


def query_worker(key):
    from point_memory_pipeline import shape_feature
    if 'aligned' not in G:
        from tracking_inputs import AlignedClouds
        G['aligned'] = AlignedClouds(G['aligned_dir'])
    p = G['aligned'].points(key)
    return key, shape_feature(p)[1], rms_radius(p)


def replay(name):
    """One memory configuration (plus the cheap extra outputs for the reference worker)."""
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory, strength_recency_selection
    from point_memory_pipeline import shape_feature, d2_distance
    from tracking_inputs import AlignedClouds
    aligned = AlignedClouds(G['aligned_dir'])
    overrides, extras = VARIANTS[name]
    cfg = PointMemoryConfig(**overrides)
    outputs = (name,) + extras
    memories, published = {}, {o: {} for o in outputs}       # output -> tid -> (d2, scale)
    views, bank_times = {}, {}       # tid -> accepted views (d2, scale); key-view times for the bank
    BANK_SPACING = 0.5               # seconds between key views of the bank
    pairs = {o: [] for o in outputs}
    last_assigned, stats, started = {}, dict(accepted=0, rejected={}, unpublished=0, publications=0), time.perf_counter()
    snaps, snap_tracks = {}, {}

    def snapshot(m, tid, label, frame):
        s = m.stream
        snaps[f'{tid}__{label}__points'] = s.centers.astype(np.float32)
        snaps[f'{tid}__{label}__confirmed'] = s.confirmed.copy()
        snaps[f'{tid}__{label}__weights'] = s.decayed_weights(m.last_clock).astype(np.float32)
        snaps[f'{tid}__{label}__top50'] = strength_recency_selection(m, 0.5)
        snaps[f'{tid}__{label}__meta'] = np.array(json.dumps(dict(frame=frame, updates=m.valid_updates,
                                                                   name=snap_tracks.get(tid), gate=m.gate())))
    queries = G['queries']
    for n, f in enumerate(G['frames']):
        # 1) scoring with descriptors published after previous frames
        for i, key in enumerate(f['keys']):
            q = queries.get(key)
            if q is None:
                continue
            for tid in f['tids']:
                gap = f['t'] - last_assigned[tid] if tid in last_assigned else np.inf
                for o in outputs:
                    if o == 'banco_viste':
                        bank = published[o].get(tid)
                        if bank is None:
                            continue
                        ds = np.abs(bank[0] - q[0]).mean(1)
                        j = int(np.argmin(ds))
                        pairs[o].append((f['frame'], key, tid, float(ds[j]), float(bank[1][j]), gap))
                    else:
                        e = published[o].get(tid)
                        if e is not None:
                            pairs[o].append((f['frame'], key, tid, d2_distance(q[0], e[0]), e[1], gap))
        # 2) memory updates with the actual associations, then publication (after the commit)
        for key, tid in f['assign'].items():
            last_assigned[tid] = f['t']
            if key not in aligned.rows:
                continue
            row = aligned.rows[key]
            obs = PointObservation(key, f['frame'], f['t'], aligned.points(key), bool(row.get('align_valid', True)))
            m = memories.get(tid)
            if m is None:
                m = PointShapeMemory('P01_01', tid, cfg)
            ok, diag = m.update(obs)
            if not ok:
                stats['rejected'][diag['reason']] = stats['rejected'].get(diag['reason'], 0) + 1
                continue
            memories[tid] = m
            stats['accepted'] += 1
            nm = f['names'][f['keys'].index(key)]
            if nm in SNAP_NAMES:
                snap_tracks.setdefault(tid, nm)
            if tid in snap_tracks and m.valid_updates in SNAP_UPDATES:
                snapshot(m, tid, f'u{m.valid_updates:04d}', f['frame'])
            new_key_view = False
            if 'ultima_vista' in outputs or 'banco_viste' in outputs:
                q = queries.get(key)
                if q is not None:
                    views[tid] = (q[0], q[1])
                    if f['t'] - bank_times.get(tid, [-np.inf])[-1] >= BANK_SPACING:
                        bank_times.setdefault(tid, []).append(f['t'])
                        views.setdefault(('bank', tid), []).append((q[0], q[1]))
                        new_key_view = True
            if not m.gate():
                continue
            for o in outputs:
                try:
                    if o == name:
                        pts = m.output_points()
                        published[o][tid] = (shape_feature(pts)[1], rms_radius(pts))
                    elif o == 'top50':
                        pts = m.stream.centers[strength_recency_selection(m, 0.5)]
                        published[o][tid] = (shape_feature(pts)[1], rms_radius(pts))
                    elif o == 'ultima_vista' and tid in views:
                        published[o][tid] = views[tid]
                    elif o == 'banco_viste' and views.get(('bank', tid)) and (new_key_view or tid not in published[o]):
                        b = views[('bank', tid)]
                        published[o][tid] = (np.stack([x[0] for x in b]), np.array([x[1] for x in b]))
                    stats['publications'] += 1
                except ValueError:
                    stats['unpublished'] += 1       # degenerate output: keep the previous descriptor
        if n % 2000 == 0:
            print(json.dumps(dict(variant=name, frame=n, of=len(G['frames']), s=round(time.perf_counter() - started))), flush=True)
    out = G['out']
    for tid in snap_tracks:
        if tid in memories and memories[tid].initialized:
            snapshot(memories[tid], tid, 'finale', memories[tid].last_frame)
    np.savez_compressed(out / f'snapshots_{name}.npz', **snaps)
    for o in outputs:
        p = pairs[o]
        np.savez_compressed(out / f'pairs_{o}.npz', frame=np.array([x[0] for x in p], np.int64),
                            key=np.array([x[1] for x in p]), tid=np.array([x[2] for x in p]),
                            d=np.array([x[3] for x in p], np.float64), s_track=np.array([x[4] for x in p], np.float64),
                            gap=np.array([x[5] for x in p], np.float64))
    final = {t: dict(active=len(m.stream), confirmed=int(m.stream.confirmed.sum()), updates=m.valid_updates)
             for t, m in memories.items() if m.initialized}
    summary = dict(variant=name, config=asdict(cfg), outputs=list(outputs), seconds=round(time.perf_counter() - started, 1),
                   pairs={o: len(pairs[o]) for o in outputs}, final_memories=final, **stats)
    (out / f'summary_{name}.json').write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps(dict(variant=name, done=True, seconds=summary['seconds'], pairs=summary['pairs'])), flush=True)
    return summary


def reference_check(frames, out):
    """The reference must reproduce the live run's distances (same memory, same publication rule)."""
    z = np.load(out / 'pairs_riferimento.npz', allow_pickle=False)
    mine = {(int(f), str(k), str(t)): float(d) for f, k, t, d in zip(z['frame'], z['key'], z['tid'], z['d'])}
    live = {}
    for f in frames:
        if f['dist'] is None:
            continue
        for i, key in enumerate(f['keys']):
            row = f['dist'][i] if f['dist'] else []
            for j, tid in enumerate(f['tids']):
                if j < len(row) and row[j] is not None:
                    live[f['frame'], key, tid] = float(row[j])
    common = set(mine) & set(live)
    diff = np.array([abs(mine[k] - live[k]) for k in common]) if common else np.array([np.nan])
    return dict(live_pairs=len(live), replay_pairs=len(mine), common=len(common),
                only_live=len(set(live) - set(mine)), only_replay=len(set(mine) - set(live)),
                max_abs_difference=float(np.nanmax(diff)), identical=bool(len(common) == len(live) == len(mine)
                                                                         and np.nanmax(diff) < 1e-9))


def analyse(frames, w0, out, variants):
    from analyze_point_memory_export import idf1_match
    from scipy.stats import rankdata

    def auc(pos, neg):           # P(positive distance < negative distance), ties 1/2 (rank form)
        if not len(pos) or not len(neg):
            return None
        r = rankdata(np.concatenate([pos, neg]))
        u = r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2
        return float(1 - u / (len(pos) * len(neg)))
    match = idf1_match(w0)
    name_of = {(f['frame'], k): nm for f in frames for k, nm in zip(f['keys'], f['names'])}
    data = {}
    for v in variants:
        z = np.load(out / f'pairs_{v}.npz', allow_pickle=False)
        data[v] = {(int(f), str(k), str(t)): (float(d), float(s), float(g))
                   for f, k, t, d, s, g in zip(z['frame'], z['key'], z['tid'], z['d'], z['s_track'], z['gap'])}
    q_scale = G['scales']
    common = set.intersection(*(set(x) for x in data.values()))
    # continuous stretches of frames with geometry (gap > 2 s starts a new one): resampling unit
    # (the extended run also has clouds where the live export had none: frames of every scored pair count too)
    pair_frames = {fr for P in data.values() for (fr, _, _) in P}
    geo_t = sorted({(f['frame'], f['t']) for f in frames if any(f['geo']) or f['frame'] in pair_frames})
    stretch, sid, prev = {}, 0, None
    for fr, t in geo_t:
        if prev is not None and t - prev > 2.0:
            sid += 1
        stretch[fr] = sid
        prev = t
    rng = np.random.default_rng(20261127)
    n_boot, n_stretch = 2000, sid + 1
    boot_idx = rng.integers(0, n_stretch, size=(n_boot, n_stretch))

    def rank_table(pairs_by_v, pair_set, use_scale=False):
        res = {}
        for v, P in pairs_by_v.items():
            det = {}
            for (fr, k, t) in pair_set:
                d, s, g = P[fr, k, t]
                det.setdefault((fr, k), []).append((t, d, s, g))
            if use_scale:      # D2 + |log scale ratio|, each divided by its median over the pairs (no fitting)
                allp = [(d, abs(np.log(max(q_scale[k], 1e-12) / max(s, 1e-12)))) for (fr, k), c in det.items()
                        for _, d, s, _ in c]
                md = np.median([a for a, _ in allp]) or 1.0
                ms = np.median([b for _, b in allp]) or 1.0
            top1, top3, chance, pos, neg, by_name, by_gap = [], [], [], [], [], {}, {}
            hits = np.zeros(n_stretch); counts = np.zeros(n_stretch)
            rhits = np.zeros(n_stretch); rcounts = np.zeros(n_stretch)     # re-identification: gap > 2 s
            for (fr, k), cands in det.items():
                m = match.get(name_of[fr, k])
                ids = [c[0] for c in cands]
                if m is None or m not in ids or len(cands) < 2:
                    continue
                score = [(c[1] / md + abs(np.log(max(q_scale[k], 1e-12) / max(c[2], 1e-12))) / ms) if use_scale else c[1]
                         for c in cands]
                i = ids.index(m)
                rank = 1 + sum(sc < score[i] for sc in score)
                top1.append(rank == 1); top3.append(rank <= 3); chance.append(1 / len(cands))
                hits[stretch[fr]] += rank == 1; counts[stretch[fr]] += 1
                pos.append(score[i]); neg.extend(sc for j, sc in enumerate(score) if j != i)
                by_name.setdefault(name_of[fr, k], []).append(rank == 1)
                g = cands[i][3]
                bucket = '<2 s' if g < 2 else ('2-60 s' if g <= 60 else '>60 s')
                if g > 2:
                    rhits[stretch[fr]] += rank == 1; rcounts[stretch[fr]] += 1
                by_gap.setdefault(bucket, []).append(rank == 1)
            bh, bc = hits[boot_idx].sum(1), counts[boot_idx].sum(1)
            boot = bh / np.maximum(bc, 1)
            rboot = rhits[boot_idx].sum(1) / np.maximum(rcounts[boot_idx].sum(1), 1)
            res[v] = dict(detections=len(top1), top1=float(np.mean(top1)) if top1 else None,
                          top1_ci95=[float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))],
                          _boot=boot, stretches=int((counts > 0).sum()),
                          reid_detections=int(rcounts.sum()),
                          top1_reid=float(rhits.sum() / rcounts.sum()) if rcounts.sum() else None,
                          top1_reid_ci95=[float(np.quantile(rboot, 0.025)), float(np.quantile(rboot, 0.975))],
                          _rboot=rboot, reid_stretches=int((rcounts > 0).sum()),
                          top1_count=int(np.sum(top1)), top3=float(np.mean(top3)) if top3 else None,
                          chance_top1=float(np.mean(chance)) if chance else None, auc=auc(pos, neg),
                          by_gap={b: dict(n=len(x), top1=float(np.mean(x))) for b, x in sorted(by_gap.items())},
                          by_object={o: dict(n=len(x), top1=float(np.mean(x))) for o, x in sorted(by_name.items())})
        return res

    def paired(table):                          # paired bootstrap of the differences with the reference
        ref, rref = table['riferimento']['_boot'], table['riferimento']['_rboot']
        for r in table.values():
            diff, rdiff = r['_boot'] - ref, r['_rboot'] - rref
            r['diff_vs_reference_ci95'] = [float(np.quantile(diff, 0.025)), float(np.quantile(diff, 0.975))]
            r['reid_diff_vs_reference_ci95'] = [float(np.quantile(rdiff, 0.025)), float(np.quantile(rdiff, 0.975))]
        for r in table.values():
            r.pop('_boot', None); r.pop('_rboot', None)
        return table

    common_table = paired(rank_table(data, common))
    scale_table = paired(rank_table(data, common, use_scale=True))
    report = dict(label='IDF1 matching of names to tracks in W0 (diagnostic, after the fact)',
                  resampling='bootstrap over continuous geometry stretches (gap > 2 s), 2000 draws, paired across variants',
                  stretches=n_stretch,
                  main_metric=('from 27 Nov (extended run): top-1 on re-identification detections (correct track last '
                               'associated > 2 s before), pairs common to every variant; overall top-1 secondary'),
                  common_pairs=len(common),
                  common=common_table,
                  own_pairs={v: {k: x for k, x in rank_table({v: data[v]}, set(data[v]))[v].items() if not k.startswith('_')} for v in variants},
                  common_with_scale=scale_table)
    (out / 'analysis.json').write_text(json.dumps(report, indent=1))
    lines = ['| Variante | Ri-id. >2 s: n | Ri-id. top-1 (IC 95%) | Diff. ri-id. vs rif. | Ri-id. con scala (diff. vs rif.) | Tutte: top-1 (IC 95%) | Diff. vs rif. | Top-3 | Caso | AUC | <2 s | 2-60 s | >60 s | Tutte con scala |', '|' + '---|' * 14]
    for v in variants:
        c, cs = report['common'][v], report['common_with_scale'][v]
        gb = {b: f"{100 * x['top1']:.1f}% ({x['n']})" for b, x in c['by_gap'].items()}
        lo, hi = c['top1_ci95']; dlo, dhi = c['diff_vs_reference_ci95']
        rlo, rhi = c['top1_reid_ci95']; rdlo, rdhi = c['reid_diff_vs_reference_ci95']; sdlo, sdhi = cs['reid_diff_vs_reference_ci95']
        reid = f"{100 * c['top1_reid']:.1f}% ({100 * rlo:.1f}-{100 * rhi:.1f})" if c['top1_reid'] is not None else '-'
        reid_s = f"{100 * cs['top1_reid']:.1f}% ({100 * sdlo:+.1f} / {100 * sdhi:+.1f})" if cs['top1_reid'] is not None else '-'
        lines.append(f"| {v} | {c['reid_detections']} | {reid} | {100 * rdlo:+.1f} / {100 * rdhi:+.1f} | {reid_s} | "
                     f"{100 * c['top1']:.1f}% ({100 * lo:.1f}-{100 * hi:.1f}) | {100 * dlo:+.1f} / {100 * dhi:+.1f} | {100 * c['top3']:.1f}% | {100 * c['chance_top1']:.1f}% | "
                     f"{c['auc']:.3f} | {gb.get('<2 s', '-')} | {gb.get('2-60 s', '-')} | {gb.get('>60 s', '-')} | {100 * cs['top1']:.1f}% |")
    (out / 'tabella.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines), flush=True)
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--export', type=Path, required=True)
    ap.add_argument('--w0', type=Path, required=True)
    ap.add_argument('--aligned', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--max-frames', type=int)
    ap.add_argument('--variants', help='comma-separated subset (default: all)')
    a = ap.parse_args()
    names = a.variants.split(',') if a.variants else list(VARIANTS)
    if 'riferimento' not in names or any(n not in VARIANTS for n in names):
        raise ValueError('Unknown variant or missing reference')
    a.out.mkdir(parents=True, exist_ok=False)
    t0 = time.perf_counter()
    G.update(aligned_dir=a.aligned, out=a.out)
    G['frames'] = frames = load_export(a.export, a.max_frames)
    from tracking_inputs import AlignedClouds
    rows = AlignedClouds(a.aligned).rows
    keys = sorted({k for f in frames for k in f['keys'] if k in rows})
    with Pool(a.workers) as pool:
        res = pool.map(query_worker, keys, chunksize=16)
    G['queries'] = {k: (d2, s) for k, d2, s in res}
    G['scales'] = {k: s for k, _, s in res}
    print(json.dumps(dict(frames=len(frames), queries=len(keys), seconds=round(time.perf_counter() - t0))), flush=True)
    with Pool(min(a.workers, len(names))) as pool:
        summaries = pool.map(replay, names, chunksize=1)
    check = reference_check(frames, a.out)
    print('REFERENCE_CHECK', json.dumps(check), flush=True)
    outputs = [o for s in summaries for o in s['outputs']]
    report = analyse(frames, a.w0, a.out, outputs)
    (a.out / 'summary.json').write_text(json.dumps(dict(variants=VARIANTS, reference_check=check,
                                                         seconds=round(time.perf_counter() - t0, 1),
                                                         per_variant={s['variant']: {k: s[k] for k in ('seconds', 'accepted', 'rejected', 'unpublished', 'pairs')}
                                                                      for s in summaries}), indent=1, default=str))
    print('REPLAY_VARIANTS_OK', flush=True)


if __name__ == '__main__':
    main()
