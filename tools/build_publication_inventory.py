"""Aggiorna gli hash dei soli file pubblicabili, rispettando le esclusioni di Git.

Eseguire alla fine dell'integrazione, anche dopo modifiche al README.
Uso: python tools/build_publication_inventory.py --date YYYY-MM-DD
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'context/evidence/publication_inventory.json'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--date', required=True)
    args = parser.parse_args(argv)
    # Git esclude input, pesi, output locali e cache anche dopo nuove run.
    output = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'],
                            cwd=ROOT, check=True, capture_output=True).stdout
    rows = []
    for name in sorted(set(output.decode('utf-8').split('\0')) - {''}):
        path = ROOT / name
        if path == TARGET or not path.is_file():
            continue
        data = path.read_bytes()
        rows.append(dict(path=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
    base = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout.strip()
    manifest = dict(schema=2, date=args.date, base_commit=base,
                    scope='Codice e test mantenuti, risultati finali P01_01 fino al blocco 192, storia e contributi preservati; dati e pesi esterni.',
                    files=rows)
    TARGET.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'Inventory: {len(rows)} files')


if __name__ == '__main__':
    main()
