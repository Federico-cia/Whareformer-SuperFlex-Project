"""Verify a downloaded intermediate collection against its published manifest.

No authentication or downloads. Relative layout is preserved under --root.
Use --group to choose a stage; --paths restricts checking to selected paths.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'results/final/external_data_manifest.json'


def verify(root, group, paths=None):
    root = Path(root).resolve()
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    rows = manifest['collections'][group]['files']
    if paths:
        unknown = set(paths) - {r['path'] for r in rows}
        if unknown:
            raise ValueError(f'Paths absent from manifest: {sorted(unknown)}')
        rows = [r for r in rows if r['path'] in paths]
    errors = []
    for row in rows:
        path = (root / row['path']).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            errors.append(f"Missing: {row['path']}")
            continue
        if path.stat().st_size != row['bytes']:
            errors.append(f"Size mismatch: {row['path']}")
            continue
        h = hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1 << 20), b''):
                h.update(block)
        if h.hexdigest() != row['sha256']:
            errors.append(f"SHA-256 mismatch: {row['path']}")
    if not rows:
        raise ValueError('Empty verification selection')
    return dict(group=group, checked=len(rows), errors=errors)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--group', choices=('runs', 'clouds', 'depth', 'alignment'), required=True)
    ap.add_argument('--paths', nargs='+')
    args = ap.parse_args()
    result = verify(args.root, args.group, args.paths)
    print(json.dumps(result, indent=2))
    return int(bool(result['errors']))


if __name__ == '__main__':
    raise SystemExit(main())
