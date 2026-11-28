"""Offline analysis of export_pm.jsonl (run_point_memory_tracking.py, diagnostic mode, w = 0).

Questions, answered on the decisions the real tracker faced (no new tracking run):
  1. separation: does the D2 distance detection -> track memory separate same-name tracks from
     the others (AUC), on all valid pairs and on hard detections (small appearance margin or
     wrong original choice)?
  2. ranking: among the candidate tracks with a valid distance, is the same-name track the
     nearest one, compared with appearance alone?
  3. first-order effect: with logit' = logit + w (d0 - d) (New Track column unchanged, as in
     PointMemoryLogitAdapter), how many per-detection argmax decisions change, and how many go
     wrong -> right versus right -> wrong. Per-detection argmax ignores the tracker's joint
     assignment and the feedback on later frames: the agreement with the real assignments at
     w = 0 is reported to judge how far the approximation can be trusted.
Labels (two rules):
  name  -- same object name as the track's last associated detection (the authors' evaluation
           grouping); detections with two or more same-name candidate tracks are excluded.
  idf1  -- (with --idf1-reference W0.jsonl) the track that the IDF1 matching pairs with the
           detection's object name (one-to-one assignment maximising shared detections, as in
           the authors' IDF1 over name-grouped ground truth). Positive = that track; detections
           whose matched track is not a candidate are excluded from ranking and flips. This label
           is computed after the fact from the run's own output: diagnostic, not a training target.

Usage: python analyze_point_memory_export.py --export export_pm.jsonl --out NEW_FOLDER
"""
import argparse, json
from pathlib import Path
import numpy as np


def auc(pos, neg):
    """Probability that a random positive has a smaller distance than a random negative (ties 1/2)."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return None
    allv = np.concatenate([pos, neg]); order = allv.argsort(kind='mergesort')
    ranks = np.empty(len(allv)); ranks[order] = np.arange(1, len(allv) + 1)
    for v in np.unique(allv):                       # average ranks of ties
        m = allv == v
        if m.sum() > 1: ranks[m] = ranks[m].mean()
    r_pos = ranks[:len(pos)].sum()
    return float(1 - (r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def idf1_match(reference, frame_min=None, frame_max=None):
    """name -> predicted track id, one-to-one, maximising shared detections (scipy assignment)."""
    import collections
    from scipy.optimize import linear_sum_assignment
    c = collections.Counter()
    for line in open(reference, encoding='utf-8'):
        row = json.loads(line)
        if frame_min is not None and row['frame_index'] < frame_min:
            continue
        if frame_max is not None and row['frame_index'] >= frame_max:
            continue
        for o in row['evaluation_observations']:
            c[(o['obj_name'], str(o['track_id']))] += 1
    names = sorted({n for n, _ in c}); tracks = sorted({t for _, t in c})
    m = np.zeros((len(names), len(tracks)))
    for (n, t), k in c.items(): m[names.index(n), tracks.index(t)] = k
    r, col = linear_sum_assignment(-m)
    return {names[i]: tracks[j] for i, j in zip(r, col) if m[i, j] > 0}


def load(path, match=None):
    dets = []      # one record per detection with >= 1 valid comparable candidate
    stats = dict(frames=0, detections=0, with_geometry=0, no_candidates=0, ambiguous=0, unlabelled=0)
    for line in open(path, encoding='utf-8'):
        r = json.loads(line); stats['frames'] += 1
        L = r['original_logits']; tids = r['track_ids']
        for i, key in enumerate(r['keys']):
            stats['detections'] += 1
            if L is None or not tids:
                stats['no_candidates'] += 1; continue
            logits = np.array([np.nan if v is None else v for v in L[i]], float)   # [New Track, tracks...]
            d = np.array([np.nan if v is None else v for v in (r['distances'][i] if r['distances'] else [None] * len(tids))], float)
            lab = r['labels_same_name'][i] if match is None else [int(str(t) == match.get(r['names'][i])) for t in tids]
            gate = np.array(r['track_gate'], bool)
            if r['has_geometry'][i]: stats['with_geometry'] += 1
            labels = np.array([np.nan if v is None else v for v in lab], float)
            if match is not None and np.nansum(labels) == 0:
                stats['unlabelled'] += 1; continue
            if np.nansum(labels) > 1:
                stats['ambiguous'] += 1; continue
            assigned = r['assignments'].get(key)
            col = 0 if assigned is None or assigned not in tids else 1 + tids.index(assigned)
            dets.append(dict(frame=r['frame_index'], name=r['names'][i], logits=logits, d=d, gate=gate,
                             labels=labels, assigned_col=col, valid=np.isfinite(d) & gate))
    return dets, stats


def correct_col(rec):
    """1 + index of the same-name track, or 0 (New Track) when no candidate track has the name."""
    lab = np.nan_to_num(rec['labels'], nan=0)
    return 1 + int(lab.argmax()) if lab.sum() == 1 else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--export', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--idf1-reference', type=Path, help='W0.jsonl: use the IDF1 name->track matching as label')
    ap.add_argument('--weights', default='0.5,1,2,5,10,20,50,100')  # D2 distances are ~1e-2: wide grid
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=False)
    match = idf1_match(a.idf1_reference) if a.idf1_reference else None
    dets, stats = load(a.export, match)
    # appearance margin of each detection: best minus second best original logit
    for rec in dets:
        s = np.sort(rec['logits'][np.isfinite(rec['logits'])])[::-1]
        rec['margin'] = float(s[0] - s[1]) if len(s) > 1 else np.inf
        rec['correct'] = correct_col(rec)
        rec['orig_ok'] = rec['assigned_col'] == rec['correct']
    comparable = [r for r in dets if r['valid'].any() and np.isfinite(r['labels'][r['valid']]).all()]
    margins = np.array([r['margin'] for r in comparable])
    q = float(np.quantile(margins[np.isfinite(margins)], 0.2)) if len(comparable) else None
    subsets = {'all': comparable,
               'hard_margin_q20': [r for r in comparable if r['margin'] <= q],
               'original_wrong': [r for r in comparable if not r['orig_ok']]}
    report = dict(input=str(a.export), counts=stats, detections_with_valid_distance=len(comparable),
                  hard_margin_threshold=q, label_rule='idf1 matching of names to tracks (diagnostic)' if match else 'same name as the track last associated detection; ambiguous excluded',
                  idf1_match=match)
    sep = {}
    for name, sub in subsets.items():
        pos = [d for r in sub for d, l, v in zip(r['d'], r['labels'], r['valid']) if v and l == 1]
        neg = [d for r in sub for d, l, v in zip(r['d'], r['labels'], r['valid']) if v and l == 0]
        rank_geo = [r for r in sub if (np.nan_to_num(r['labels'])[r['valid']] == 1).any() and r['valid'].sum() > 1]
        geo_top1 = np.mean([np.nan_to_num(r['labels'])[np.where(r['valid'])[0][np.nanargmin(r['d'][r['valid']])]] == 1 for r in rank_geo]) if rank_geo else None
        app_top1 = np.mean([np.nan_to_num(r['labels'])[np.where(r['valid'])[0][np.nanargmax(r['logits'][1:][r['valid']])]] == 1 for r in rank_geo]) if rank_geo else None
        sep[name] = dict(detections=len(sub), positive_pairs=len(pos), negative_pairs=len(neg), auc_distance=auc(pos, neg),
                         median_d_positive=float(np.median(pos)) if pos else None, median_d_negative=float(np.median(neg)) if neg else None,
                         ranking_detections=len(rank_geo), top1_geometry=None if geo_top1 is None else float(geo_top1),
                         top1_appearance_same_candidates=None if app_top1 is None else float(app_top1))
    report['separation'] = sep
    # first-order effect
    all_d = np.concatenate([r['d'][r['valid']] for r in comparable]) if comparable else np.array([])
    d0s = {'d0_median_all': float(np.median(all_d)) if len(all_d) else 0.0,
           'd0_median_positive': sep['all']['median_d_positive'] or 0.0}
    agree0 = np.mean([int(np.nanargmax(r['logits'])) == r['assigned_col'] for r in comparable]) if comparable else None
    report['argmax_agreement_with_tracker_w0'] = None if agree0 is None else float(agree0)
    effects = []
    for d0n, d0 in d0s.items():
        for w in map(float, a.weights.split(',')):
            flips = to_right = to_wrong = other = 0
            for r in comparable:
                base = int(np.nanargmax(r['logits']))
                L = r['logits'].copy(); v = np.where(r['valid'])[0]
                L[1 + v] = L[1 + v] + w * (d0 - r['d'][v])
                new = int(np.nanargmax(L))
                if new != base:
                    flips += 1
                    if new == r['correct'] and base != r['correct']: to_right += 1
                    elif base == r['correct'] and new != r['correct']: to_wrong += 1
                    else: other += 1
            effects.append(dict(neutral=d0n, d0=d0, weight=w, changed=flips, wrong_to_right=to_right,
                                right_to_wrong=to_wrong, wrong_to_wrong=other, net=to_right - to_wrong))
    report['first_order_effect'] = effects
    (a.out / 'analysis.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: report[k] for k in ('counts', 'detections_with_valid_distance', 'hard_margin_threshold',
                                              'argmax_agreement_with_tracker_w0')}, indent=1))
    for n, s in sep.items(): print(n, json.dumps(s))
    for e in effects: print(json.dumps(e))


if __name__ == '__main__':
    main()
