"""Whareformer + point memory on a real video: W0 and point-memory run, official metrics, export.

Runs the original tracker (verified bundle) twice on the same frames:
  W0  geometry disabled;
  PM  PointMemoryPipeline in the requested mode (default diagnostic, w = 0).
Then scores both with the authors' evaluator, checks that a diagnostic run keeps
every association identical to W0, and writes one JSON line per frame with the
data needed to learn the fusion (point 2): original logits, D2 distances and
validity per detection-track pair, gates, assignments and GT object names.

Labels: names are the original object-name annotations (the authors' evaluation
grouping), not new physical identities. A pair is labelled positive when the
detection name equals the name of the last detection associated to the track
before this frame; the raw fields are exported so other label rules can be built.

Usage (new output folder, never overwritten):
  python run_point_memory_tracking.py --bundle BUNDLE --aligned ALIGNED --out NEW \
         [--final-frame N] [--mode diagnostic|active --weight W --neutral D0]
"""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import time

import numpy as np

HERE = Path(__file__).resolve().parent


def jsonable(value):
    if isinstance(value, np.ndarray):
        return [jsonable(v) for v in value.tolist()]
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, list):
        return [jsonable(v) for v in value]
    return value


def run(frames, factory, video, aligned, queries, mode, weight, neutral, export_path=None, progress=True):
    from frame_coordinator import FrameCoordinator
    from geometry_matcher import GeometryConfig, GeometryMatcher
    from point_memory import PointObservation
    from point_memory_pipeline import PointMemoryPipeline
    from tracking_evaluation import export_observations
    tracker = factory()
    if mode == 'disabled':
        tracker.matcher = GeometryMatcher(tracker.matcher, video, GeometryConfig('disabled', 'da_raw_points'))
        runner = FrameCoordinator(tracker)
    else:
        runner = PointMemoryPipeline(tracker, video, GeometryConfig(mode, 'da_raw_points', weight=weight,
                                                                    neutral_distance=neutral))
    rows, statuses, started = [], {}, time.perf_counter()
    last_name = {}            # track id -> GT name of its last associated detection
    stream = open(export_path, 'x', encoding='utf-8') if export_path else None
    try:
        for n, f in enumerate(frames):
            if mode == 'disabled':
                result = runner.step(f['detections'], f['metadata'], f['keys'])
            else:
                feats = {k: queries.get(k) for k in f['keys']}
                pre_gate = set(runner.matcher.geometry._tracks)      # descriptors readable in this frame
                scene = {k: PointObservation(k, f['metadata']['frame_idx'], f['metadata']['timestamp'],
                                             aligned.points(k), bool(aligned.rows[k].get('align_valid', True)),
                                             provenance=dict(alpha_beta=aligned.rows[k]['alpha_beta_source']))
                         for k in f['keys'] if k in aligned.rows}
                result = runner.step(f['detections'], f['metadata'], f['keys'], feats, scene)
                for e in result['updates']:
                    s = e.get('diagnostics', {}).get('reason', e['status']) if e['status'] != 'accepted' else 'accepted'
                    statuses[s] = statuses.get(s, 0) + 1
                if stream is not None:
                    score = result['matcher_score'] or {}
                    tids = score.get('track_ids', [])
                    gates = {t: int(t in pre_gate) for t in tids}
                    labels = [[None if last_name.get(t) is None else int(name == last_name[t]) for t in tids]
                              for name in f['names']]
                    stream.write(json.dumps(dict(
                        frame_index=f['metadata']['frame_idx'], timestamp=f['metadata']['timestamp'],
                        keys=f['keys'], names=f['names'], has_geometry=[k in scene for k in f['keys']],
                        track_ids=tids, track_last_name=[last_name.get(t) for t in tids],
                        track_gate=[gates[t] for t in tids],
                        original_logits=jsonable(result['original_logits']) if result['original_logits'] is not None else None,
                        distances=jsonable(score.get('distances', np.empty((0, 0)))),
                        labels_same_name=labels, assignments=result['assignments'],
                        published_after_frame=result['published'])) + '\n')
            for key, tid in result['assignments'].items():
                last_name[tid] = f['names'][f['keys'].index(key)]
            row = dict(frame_index=f['metadata']['frame_idx'], assignments=result['assignments'],
                       detections=len(f['keys']),
                       evaluation_observations=export_observations(f['detections'], f['keys'], result['assignments']),
                       evaluation_timestamp=f['metadata']['timestamp'], evaluation_key_order=list(f['keys']))
            rows.append(row)
            if progress and n % 500 == 0:
                print(json.dumps(dict(mode=mode, frame=n, of=len(frames), s=round(time.perf_counter() - started))), flush=True)
    finally:
        if stream is not None:
            stream.close()
    summary = dict(mode=mode, weight=weight, neutral_distance=neutral, frames=len(rows),
                   seconds=round(time.perf_counter() - started, 1), memory_statuses=statuses)
    if mode != 'disabled':
        geometry = runner.snapshot()['geometry']
        summary['tracks_with_memory'] = len(geometry)
        summary['tracks_gate_open'] = sum(e['value'].gate() for e in geometry.values())
        summary['tracks_with_published_d2'] = len(runner.matcher.geometry._tracks)
    return rows, summary


def main():
    from tracking_inputs import AlignedClouds, load_frames, sha, whareformer_factory
    from point_memory import PointMemoryConfig
    from point_memory_pipeline import shape_feature
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--bundle', type=Path, required=True)
    ap.add_argument('--aligned', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--final-frame', type=int, help='Diagnostic prefix: last frame to process (omit for the full video)')
    ap.add_argument('--evaluation-horizon', type=int,
                    help='Full video only: official evaluation horizon (P01_01: 99135, evaluation_full_video.example.json)')
    ap.add_argument('--mode', choices=('diagnostic', 'active'), default='diagnostic')
    ap.add_argument('--weight', type=float, default=0.0)
    ap.add_argument('--neutral', type=float, default=0.0)
    ap.add_argument('--seed', type=int, default=1311)
    ap.add_argument('--torch-threads', type=int, default=4)
    a = ap.parse_args()
    if a.mode == 'diagnostic' and (a.weight or a.neutral):
        raise ValueError('Diagnostic mode requires weight = 0 and neutral = 0')
    if (a.final_frame is None) == (a.evaluation_horizon is None):
        raise ValueError('Give either --final-frame (prefix) or --evaluation-horizon (full video)')
    a.out.mkdir(parents=True, exist_ok=False)
    plan, frames = load_frames(a.bundle, a.final_frame if a.final_frame is not None else 10 ** 12)
    video = plan['video']
    aligned = AlignedClouds(a.aligned)
    names = {}
    for f in frames:
        names.update(zip(f['keys'], f['names']))
    mismatch = [k for k in aligned.rows if k in names and names[k] != aligned.rows[k]['identity']]
    if mismatch:
        raise ValueError(f'Identity mismatch between bundle detections and aligned clouds: {mismatch[:5]}')
    used = [k for k in aligned.rows if k in names]
    t0 = time.perf_counter()
    queries = {k: shape_feature(aligned.points(k)) for k in used}
    query_seconds = round(time.perf_counter() - t0, 1)
    cache = a.out / 'assets'
    cache.mkdir()
    factory = whareformer_factory(a.bundle, cache, a.seed, a.torch_threads)
    from tracking_evaluation import EvaluationPolicy, OriginalTrackingEvaluator, results_from_rows
    last = frames[-1]['metadata']['frame_idx'] if frames else 0
    if a.final_frame is not None:
        final, scope = last, 'diagnostic_prefix'
    else:
        final, scope = a.evaluation_horizon, 'full_video'
        if last > final:
            raise ValueError(f'Last processed frame {last} exceeds the evaluation horizon {final}')
    evaluator = OriginalTrackingEvaluator(a.bundle / 'original_src',
                                          EvaluationPolicy(fps=plan['fps'], final_frame=final, scope=scope))
    code = {n: sha(HERE / n) for n in ('run_point_memory_tracking.py', 'point_memory_pipeline.py', 'point_memory.py',
                                       'frame_coordinator.py', 'geometry_matcher.py', 'tracking_evaluation.py',
                                       'tracking_inputs.py')}
    report = dict(video=video, frames=len(frames), last_processed_frame=last, evaluation_horizon=final,
                  evaluation_scope=scope, observations_total=len(names),
                  observations_with_aligned_geometry=len(used), query_feature_seconds=query_seconds,
                  memory_config=asdict(PointMemoryConfig()),
                  inputs=dict(bundle_manifest=sha(a.bundle / 'input_manifest.json'), aligned=aligned.hashes, code=code),
                  runs=[])
    outputs = {}
    for name, mode, weight, neutral, export in (('W0', 'disabled', 0.0, 0.0, None),
                                                ('PM', a.mode, a.weight, a.neutral, a.out / 'export_pm.jsonl')):
        rows, summary = run(frames, factory, video, aligned, queries, mode, weight, neutral, export)
        with (a.out / f'{name}.jsonl').open('x', encoding='utf-8') as s:
            for r in rows:
                s.write(json.dumps(r) + '\n')
        try:
            summary['metrics'] = evaluator.score(results_from_rows(rows))
            summary['metrics'].pop('pcl_rows', None)
            summary['status'] = 'scored'
        except Exception as error:
            summary.update(status='evaluation_failed', error=f'{type(error).__name__}: {error}')
        summary['name'] = name
        report['runs'].append(summary)
        outputs[name] = rows
        (a.out / 'summary.json').write_text(json.dumps(report, indent=2, default=str))
        print(json.dumps({k: summary.get(k) for k in ('name', 'mode', 'status', 'seconds', 'metrics')}, default=str), flush=True)
    differing = [r0['frame_index'] for r0, r1 in zip(outputs['W0'], outputs['PM']) if r0['assignments'] != r1['assignments']]
    report['pm_vs_w0'] = dict(frames_with_different_assignments=len(differing), first_frames=differing[:20],
                              expected_identical=a.mode == 'diagnostic')
    (a.out / 'summary.json').write_text(json.dumps(report, indent=2, default=str))
    if a.mode == 'diagnostic' and differing:
        raise SystemExit(f'ERRORE: la modalita diagnostica ha cambiato le associazioni in {len(differing)} frame')
    print('POINT_MEMORY_TRACKING_OK', json.dumps(report['pm_vs_w0']), flush=True)


if __name__ == '__main__':
    main()
