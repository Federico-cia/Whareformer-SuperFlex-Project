"""Recompute published metrics from external prediction/geometry exports.

No tracking inference, geometry production or changes to original run receipts.
Inputs are verified against the external manifest before numerical evaluation.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.verify_external_data import verify


def comparison(label, value, expected):
    fitted = label in ('fit.b', 'fit.w', 'fit.b_solo')
    if value is None or expected is None:
        ok = value is expected
    elif isinstance(expected, (list, dict, str)):
        ok = value == expected
    elif fitted:
        ok = round(value, 6) == round(expected, 6)
    else:
        ok = abs(value - expected) <= 1e-8
    criterion = 'six published decimals' if fitted else 'exact structure or absolute tolerance 1e-8'
    return dict(quantity=label, actual=value, expected=expected, passed=ok, criterion=criterion)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--runs', type=Path, required=True, help='Downloaded run_finale folder')
    ap.add_argument('--whareformer-src', type=Path, help='Pinned author src/; required for tracking metrics')
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--only', choices=('ranking', 'tracking', 'calibration', 'all'), default='all')
    args = ap.parse_args()
    if args.only in ('tracking', 'all') and args.whareformer_src is None:
        ap.error('--whareformer-src is required for tracking metrics')
    if args.output.exists():
        ap.error('Output already exists; choose a new file to preserve earlier checks')
    from pipeline.util import use_prototype
    use_prototype()
    from analyze_point_memory_export import idf1_match
    from pipeline.sections.valutazione import identity_evidence
    from tracking_evaluation import EvaluationPolicy, OriginalTrackingEvaluator, results_from_rows
    main_run = 'p01_01_finale'
    w0 = f'{main_run}/whareformer/W0.jsonl'
    variants = {'bank': main_run, 'latest': main_run + '_ultima_vista', 'bank_latest': main_run + '_banco_recente'}
    tracking = {'W0': w0, 'bias_D2': f'{main_run}/tracking/PM.jsonl',
                'bias_only': 'p01_01_finale_solo_b2/tracking/PM.jsonl'}
    calibration = [f'{main_run}/correzione/esempi_{p}.jsonl' for p in ('addestramento', 'test')]
    paths = set()
    if args.only in ('ranking', 'all'):
        paths.add(w0)
        paths.update(f'{run}/memoria/export_pm.jsonl' for run in variants.values())
    if args.only in ('tracking', 'all'):
        paths.update(tracking.values())
    if args.only in ('calibration', 'all'):
        paths.update(calibration)
    check = verify(args.runs, 'runs', paths)
    if check['errors']:
        raise SystemExit(json.dumps(check, indent=2))
    report = dict(inputs=check, scope='P01_01, test 52741..87915; pre-test history retained',
                  numerical_tolerance=1e-8, fitted_parameter_decimals=6,
                  parameter_note='Fit coefficients are compared at the six decimals published in the README; full precision and differences are retained.',
                  comparisons=[], ranking={}, tracking={})
    def compare(label, value, expected):
        report['comparisons'].append(comparison(label, value, expected))
    if args.only in ('ranking', 'all'):
        match = idf1_match(args.runs / w0)
        for label, run in variants.items():
            result = identity_evidence(args.runs / run / 'memoria/export_pm.jsonl', match,
                                       2.0, 2000, 20261127, frame_min=52741)
            report['ranking'][label] = result
            original = json.loads((ROOT / 'results/final/raw' / run / 'valutazione/valutazione.json').read_text(encoding='utf-8'))['evidenza_identita_test']
            for field in ('campione_sha256', 'copertura'):
                compare(f'{label}.{field}', result[field], original[field])
            for field in ('detection', 'top1', 'top1_ic95', 'tratti_eleggibili'):
                compare(f'{label}.returns.{field}', result['ri_identificazione'][field], original['ri_identificazione'][field])
    if args.only in ('tracking', 'all'):
        evaluator = OriginalTrackingEvaluator(args.whareformer_src, EvaluationPolicy(60, 87915, 'diagnostic_prefix'))
        for label, path in tracking.items():
            with (args.runs / path).open(encoding='utf-8') as stream:
                result = evaluator.score(results_from_rows(json.loads(line) for line in stream), first_frame=52741)
            result.pop('pcl_rows', None)
            report['tracking'][label] = result
            run = 'p01_01_finale_solo_b2' if label == 'bias_only' else main_run
            original = json.loads((ROOT / 'results/final/raw' / run / 'valutazione/valutazione.json').read_text(encoding='utf-8'))['metriche_test']['W0' if label == 'W0' else 'W0 + correzione']
            for field in ('idf1_percent', 'mpcl_percent', 'frames', 'observations', 'supported_timescales'):
                compare(f'{label}.{field}', result[field], original[field])
    if args.only in ('calibration', 'all'):
        from pipeline.sections.correzione import estimator
        F = estimator()
        train, test = [[json.loads(line) for line in (args.runs / path).open(encoding='utf-8')] for path in calibration]
        if any(r['frame_index'] >= 52741 for r in train) or any(r['frame_index'] < 52741 for r in test):
            raise ValueError('Development/test boundary violation in calibration examples')
        print(f'Refitting b,w on {len(train)} development rows; the original row-wise estimator can take several minutes.', flush=True)
        b, w, scale, result = F.fit(train, reg=0.001)
        print('Bias+D2 fit complete; refitting the bias-only control.', flush=True)
        bb, _, _, _ = F.fit(train, reg=0.001, bias_only=True)
        original = json.loads((ROOT / 'results/final/raw' / main_run / 'correzione/correzione.json').read_text(encoding='utf-8'))
        report['calibration'] = dict(b=b, w=w, b_solo=bb, mediana_distanze=scale, converged=bool(result.success))
        for key in ('b', 'w', 'b_solo', 'mediana_distanze'):
            compare(f'fit.{key}', report['calibration'][key], original[key])
        for label, rows in (('addestramento', train), ('test', test)):
            ce, accuracy = F.ce(rows, b, w)
            compare(f'fit.{label}.ce', ce, original[label]['b_e_w']['ce'])
            compare(f'fit.{label}.accuracy', accuracy, original[label]['b_e_w']['accuratezza'])
    report['passed'] = all(c['passed'] for c in report['comparisons'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f"Recomputed {len(report['comparisons'])} quantities; passed={report['passed']}")
    return int(not report['passed'])


if __name__ == '__main__':
    raise SystemExit(main())
