"""Select real final-test bank examples, and freeze the exact samples shown.

Selection: first eligible bank failure and first bank success where latest-view
fails, in chronological export order. No image-quality filtering or retraining.
Requires the bank/latest exports, W0 and relevant source-cloud TARs.
"""
import argparse
import io
import json
from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.verify_external_data import verify


def build(runs, clouds, out):
    import numpy as np
    from pipeline.util import use_prototype
    use_prototype()
    from analyze_point_memory_export import idf1_match
    from shape_tools.metrics import descriptors
    paths = ['p01_01_finale/whareformer/W0.jsonl', 'p01_01_finale/memoria/export_pm.jsonl',
             'p01_01_finale_ultima_vista/memoria/export_pm.jsonl']
    checked = verify(runs, 'runs', paths)
    if checked['errors']:
        raise ValueError(checked)
    match = idf1_match(runs / paths[0])
    last_seen, bank_keys, last_keys, cases, counts = {}, {}, {}, {}, dict(eligible=0, bank=0, latest=0)
    published_before = set()
    with (runs / paths[1]).open(encoding='utf-8') as bs, (runs / paths[2]).open(encoding='utf-8') as ls:
        for bank_line, last_line in zip(bs, ls, strict=True):
            f, l = json.loads(bank_line), json.loads(last_line)
            if (f['frame_index'], f['keys'], f['track_ids']) != (l['frame_index'], l['keys'], l['track_ids']):
                raise ValueError('Bank/latest export alignment differs')
            tids = [str(t) for t in f['track_ids']]
            for i, (key, name) in enumerate(zip(f['keys'], f['names'])):
                gap = f['timestamp'] - last_seen.get(name, -np.inf)
                if f['frame_index'] < 52741 or gap <= 2:
                    continue
                d = {tids[j]: value for j, value in enumerate(f['distances'][i]) if value is not None}
                ld = {tids[j]: value for j, value in enumerate(l['distances'][i]) if value is not None}
                target = match.get(name)
                if target not in d or len(d) < 2:
                    continue
                if set(d) != set(ld):
                    raise ValueError('Bank/latest candidate sets differ')
                hit = (1 / sum(v == d[target] for v in d.values())) if d[target] == min(d.values()) else 0
                lhit = (1 / sum(v == ld[target] for v in ld.values())) if ld[target] == min(ld.values()) else 0
                counts['eligible'] += 1; counts['bank'] += hit; counts['latest'] += lhit
                kind = 'success' if hit == 1 and lhit == 0 else ('failure' if hit == 0 else None)
                if kind and kind not in cases:
                    cases[kind] = dict(kind=kind, frame=f['frame_index'], timestamp=f['timestamp'], key=key,
                        name=name, target=target, absence_seconds=gap, bank_distances=d, latest_distances=ld,
                        track_last_name=dict(zip(tids, f['track_last_name'])),
                        bank_source_candidates=list(bank_keys.get(target, [])), latest_target_key=last_keys[target])
            # Queries above read only earlier-frame memory, matching the experiment.
            for key, tid in f['assignments'].items():
                if str(tid) in f['published_after_frame']:
                    # The first publication can open the gate without inserting
                    # the current view. Later bank publications imply a new key
                    # view. Do not misidentify the gate-opening query as stored.
                    if str(tid) in published_before:
                        bank_keys.setdefault(str(tid), []).append(key)
                    published_before.add(str(tid))
            for key, tid in l['assignments'].items():
                if str(tid) in l['published_after_frame']:
                    last_keys[str(tid)] = key
            for name in f['names']:
                last_seen[name] = f['timestamp']
    if counts != dict(eligible=99, bank=46, latest=21) or set(cases) != {'success', 'failure'}:
        raise ValueError(f'Final cohort/result differs: {counts}')
    wanted = {k for c in cases.values() for k in c['bank_source_candidates'] + [c['key'], c['latest_target_key']]}
    # Production blocks are defined by their observation manifests, not by a
    # guessed number of W0 rows; source exclusions can shift apparent offsets.
    block_of = {}
    for path in sorted(clouds.glob('*.tar')):
        with tarfile.open(path) as archive:
            for line in archive.extractfile(f'{path.stem}/per_observation.jsonl'):
                row = json.loads(line)
                if row['key'] in wanted and row.get('status') == 'ok':
                    block_of.setdefault(row['key'], path.name)
    if wanted - block_of.keys():
        raise ValueError(f'Cloud archives missing selected source observations: {sorted(wanted - block_of.keys())}')
    blocks = sorted({block_of[k] for k in wanted})
    checked_clouds = verify(clouds, 'clouds', blocks)
    if checked_clouds['errors']:
        raise ValueError(checked_clouds)
    samples = {}
    for block in blocks:
        with tarfile.open(clouds / block) as archive:
            data = archive.extractfile(f'{Path(block).stem}/campioni.npz').read()
            with np.load(io.BytesIO(data), allow_pickle=False) as z:
                for key in sorted(k for k in wanted if block_of[k] == block):
                    samples[key] = z[key.replace('/', '__') + '__campione'].copy()
    arrays = {}
    for kind in ('success', 'failure'):
        c = cases[kind]
        query = descriptors(samples[c['key']])[0]
        distances = [(float(np.abs(query - descriptors(samples[k])[0]).mean()), k) for k in c.pop('bank_source_candidates')]
        distance, best = min(distances)
        latest_distance = float(np.abs(query - descriptors(samples[c['latest_target_key']])[0]).mean())
        if abs(distance - c['bank_distances'][c['target']]) > 1e-12 or abs(latest_distance - c['latest_distances'][c['target']]) > 1e-12:
            raise ValueError('Displayed source views do not reproduce exported target distances')
        c['bank_target_key'] = best
        c['bank_target_distance_recomputed'] = distance
        c['latest_target_distance_recomputed'] = latest_distance
        c['bank_target_rank'] = 1 + sum(v < distance - 1e-12 for v in c['bank_distances'].values())
        c['latest_target_rank'] = 1 + sum(v < latest_distance - 1e-12 for v in c['latest_distances'].values())
        c['sample_sources'] = {}
        for label, key in [('query', c['key']), ('bank', best), ('latest', c['latest_target_key'])]:
            arrays[f'{kind}_{label}'] = samples[key]
            c['sample_sources'][label] = dict(key=key, archive=block_of[key], frame=int(key.split('/frame_')[1].split('__')[0]))
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / 'samples.npz', **arrays)
    manifest = json.loads((ROOT / 'results/final/external_data_manifest.json').read_text(encoding='utf-8'))
    report = dict(selection='First eligible bank failure; first eligible bank-only success; chronological order, no visual filtering.',
        scope='Final temporal test; diagnostic W0 associations and retrospective name-to-track targets, not active tracking.',
        cohort=counts, sample_format='Original 1024-point float64 FPS samples, centred and RMS normalized; no registration or completion.',
        causal_source_check='Only previously published bank views; displayed D2 distances match exports within 1e-12.',
        run_sources=[r for r in manifest['collections']['runs']['files'] if r['path'] in paths],
        cloud_sources=[r for r in manifest['collections']['clouds']['files'] if r['path'] in blocks],
        cases=[cases[k] for k in ('success', 'failure')])
    (out / 'cases.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Selected two real examples; verified {len(blocks)} cloud archives and all displayed distances')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--runs', type=Path, required=True)
    ap.add_argument('--clouds', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    if a.output.exists():
        ap.error('Output exists; choose a new directory')
    build(a.runs, a.clouds, a.output)


if __name__ == '__main__':
    main()
