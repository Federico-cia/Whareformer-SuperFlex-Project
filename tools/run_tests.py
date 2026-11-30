"""Esegue le suite mantenute e rende espliciti i controlli saltati.

Uso: python tools/run_tests.py [--suite pipeline|integration|all] [--strict-skips]
Le sorgenti esterne si configurano con WHAREFORMER_SRC e SUPERFLEX_SRC.
"""
import argparse
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--suite', choices=('pipeline', 'integration', 'all'), default='all')
    parser.add_argument('--strict-skips', action='store_true')
    parser.add_argument('--output', type=Path, help='Riepilogo JSON; usare runs/ per controlli locali.')
    args = parser.parse_args(argv)
    sys.path.insert(0, str(ROOT))
    names = ('pipeline', 'integration') if args.suite == 'all' else (args.suite,)
    suite = unittest.TestSuite()
    for name in names:
        loader = unittest.TestLoader()
        suite.addTests(loader.discover(str(ROOT / 'tests' / name), top_level_dir=str(ROOT)))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    summary = dict(run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                   skipped=[dict(test=str(test), reason=reason) for test, reason in result.skipped])
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(summary))
    return int(not result.wasSuccessful() or (args.strict_skips and bool(result.skipped)))


if __name__ == '__main__':
    raise SystemExit(main())
