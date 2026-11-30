"""Ricostruisce le tabelle finali dai riepiloghi HPC, senza inferenza né dipendenze.

Uso: python tools/reproduce_results.py [--check]
Verifica i checksum delle fonti e la comparabilità prima di aggregare i risultati.
Non ricalcola predizioni, bootstrap o metriche a partire dai JSONL esterni.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / 'results' / 'final'
RUNS = {
    'banco_viste': 'p01_01_finale',
    'ultima_vista': 'p01_01_finale_ultima_vista',
    'banco_recente': 'p01_01_finale_banco_recente',
    'solo_bias': 'p01_01_finale_solo_b2',
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def verify_sources(base=FINAL):
    manifest = read(base / 'manifest.json')
    for row in manifest['files']:
        path = (base / row['path']).resolve()
        if not path.is_relative_to(base.resolve()) or not path.is_file():
            raise ValueError(f"Fonte mancante o esterna: {row['path']}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError(f"Checksum diverso: {row['path']}")
    return manifest


def csv_text(fields, rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def build_tables(base=FINAL):
    verify_sources(base)
    evaluations = {name: read(base / 'raw' / run / 'valutazione/valutazione.json')
                   for name, run in RUNS.items()}
    evidence = {name: evaluations[name]['evidenza_identita_test']
                for name in ('banco_viste', 'ultima_vista', 'banco_recente')}
    reference = evidence['banco_viste']
    for name, item in evidence.items():
        # Stessa impronta detection/candidate/target: confronti sullo stesso campione.
        for key in ('campione_sha256', 'copertura', 'dal_frame'):
            if item[key] != reference[key]:
                raise ValueError(f'Campioni geometrici non confrontabili: {name}, {key}')
        for key in ('detection', 'tratti_eleggibili', 'soglia_secondi'):
            if item['ri_identificazione'][key] != reference['ri_identificazione'][key]:
                raise ValueError(f'Protocollo di ri-identificazione diverso: {name}, {key}')
    metrics = {
        'W0': evaluations['banco_viste']['metriche_test']['W0'],
        'solo_bias': evaluations['solo_bias']['metriche_test']['W0 + correzione'],
        'bias_e_distanza': evaluations['banco_viste']['metriche_test']['W0 + correzione'],
    }
    baseline = metrics['W0']
    for name, metric in metrics.items():
        for key in ('policy', 'frames', 'observations', 'source_sha256'):
            if metric[key] != baseline[key]:
                raise ValueError(f'Valutazioni tracking non confrontabili: {name}, {key}')
    tracking = [dict(method=name, idf1_percent=m['idf1_percent'], mpcl_percent=m['mpcl_percent'],
                     delta_idf1_pp=m['idf1_percent'] - baseline['idf1_percent'],
                     delta_mpcl_pp=m['mpcl_percent'] - baseline['mpcl_percent'],
                     test_observations=m['observations']) for name, m in metrics.items()]
    ranking = []
    for name, item in evidence.items():
        reid = item['ri_identificazione']
        bounds = reid['top1_ic95']
        ranking.append(dict(memory=name, detections=reid['detection'], segments=reid['tratti_eleggibili'],
                            top1_percent=100 * reid['top1'],
                            ci95_low_percent=None if bounds is None else 100 * bounds[0],
                            ci95_high_percent=None if bounds is None else 100 * bounds[1],
                            chance_percent=100 * reid['caso'],
                            all_test_top1_percent=100 * item['tutte']['top1']))
    objects = [dict(object=name, detections=row['n'], top1_percent=100 * row['top1'])
               for name, row in sorted(reference['per_oggetto'].items())]
    absence = [dict(absence=gap, detections=row['n'], memory=name, top1_percent=100 * row['top1'])
               for name, item in evidence.items() for gap, row in item['per_assenza_oggetto'].items()]
    tables = {}
    for name, rows in [('tracking_test', tracking), ('reidentification_test', ranking),
                       ('per_object_test', objects), ('per_absence_test', absence)]:
        tables[f'{name}.csv'] = csv_text(list(rows[0]), rows)
    return tables


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Confronta senza scrivere.')
    args = parser.parse_args(argv)
    tables = build_tables()
    for name, content in tables.items():
        path = FINAL / 'tables' / name
        if args.check:
            if not path.is_file() or path.read_bytes() != content.encode('utf-8'):
                raise SystemExit(f'Tabella da rigenerare: {path.relative_to(ROOT)}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8', newline='\n')
    print(f'Fonti verificate; {len(tables)} tabelle ' + ('coerenti.' if args.check else 'rigenerate.'))


if __name__ == '__main__':
    main()
