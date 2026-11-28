"""Nuvole DA «complete» (tutti i pixel validi per DA) allineate alla scena, blocco per blocco, con i campioni D2.

Richiesta di Marco del 28 novembre: per il poster le nuvole DA devono usare tutti i pixel della maschera validi per
DA (`pixel_policy: source`), non solo quelli validi anche per MoGE (`common`, configurazione della produzione
P01_01, C16). Le mappe di profondità DA sono già su Drive (02_profondita/da/blocco_NNNN.tar), le maschere e
gli intrinseci sono nel task sull'HPC, alpha/beta e pose nei file della catena: non serve la GPU.

Per ogni osservazione: profondità DA della sua immagine -> pixel della maschera con profondità finita e > 0
(stessa regola di shape_tools.pipeline.clouds con pixel_policy 'source', minimo 64 punti) -> profondità allineata
alpha*z + beta -> retroproiezione con gli intrinseci -> coordinate della scena con c2w di EPIC-Fields (stessa
trasformazione di build_aligned_blocks.py). Poi il campione FPS di 1024 punti normalizzato (ingresso del D2, si
ricalcola esatto in millisecondi) e la scala RMS.

Controllo incorporato (--verifica-common): le nuvole 'common' già archiviate (03_nuvole/da) devono essere un
sottoinsieme esatto delle nuove (stessi pixel, stessi punti); gli esiti finiscono nel riepilogo del blocco.

Uscita per blocco: cartella NNNN/ con per_observation.jsonl, world_clouds_aligned_fullres.npz (float32),
campioni.npz (campione float64 + scala per osservazione), summary.json. Con --drive-dest la cartella viene
caricata come NNNN.tar, verificata con MD5 e solo allora rimossa dall'HPC (resta il riepilogo in caricati/).
Il job si può rilanciare: salta i blocchi già caricati.
"""
import argparse, hashlib, io, json, shutil, subprocess, sys, tarfile, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

A = None
MIN_POINTS = 64


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def rclone(*args, **kw):
    return subprocess.run([str(A.rclone), *args, '--contimeout', '30s', '--timeout', '300s', '--retries', '3'], **kw)


def stream_members(path_on_drive, wanted):
    """Legge da un tar su Drive (in streaming) solo i membri richiesti; restituisce nome -> bytes."""
    if A.tar_dir is not None:
        proc, stream = None, open(A.tar_dir / path_on_drive, 'rb')
    else:
        proc = subprocess.Popen([str(A.rclone), 'cat', f'{A.drive_base}/{path_on_drive}', '--contimeout', '30s',
                                 '--timeout', '300s', '--retries', '3'], stdout=subprocess.PIPE)
        stream = proc.stdout
    out = {}
    try:
        with tarfile.open(fileobj=stream, mode='r|') as tar:
            for member in tar:
                if member.name in wanted:
                    out[member.name] = tar.extractfile(member).read()
    finally:
        stream.close()
        if proc is not None:
            proc.wait()
    return out


def alpha_beta_file(B):
    for d in A.alpha_beta_dir:       # la prima cartella che ha il blocco
        if (d / f'block_{B}.jsonl').is_file():
            return d / f'block_{B}.jsonl'
    return None


def blocks_available():
    out = []
    if A.depth_local:            # task della pipeline: tutti i blocchi con alpha/beta
        n = len(read(A.task_root / 'batches.json'))
        return [f'{b:04d}' for b in range(n) if alpha_beta_file(f'{b:04d}') is not None
                and not (A.out / 'caricati' / f'{b:04d}.json').is_file() and not (A.out / f'{b:04d}' / 'summary.json').is_file()]
    for marker in sorted((A.task_root / 'completed').glob('*.json')):
        B = f'{int(marker.stem):04d}'
        if not A.depth_local and int(B) > 14 and not (A.task_root / 'geometry' / B / 'ARCHIVIATO.json').is_file():
            continue                     # i blocchi 0-14 sono stati archiviati prima della catena notturna
        if alpha_beta_file(B) is None:
            continue
        if (A.out / 'caricati' / f'{B}.json').is_file() or (A.out / B / 'summary.json').is_file() and A.drive_dest is None:
            continue
        out.append(B)
    return out


def build(B):
    sys.path[:0] = [str(p) for p in A.pythonpath]
    from point_memory_pipeline import shape_feature
    from shape_tools.geometry import backproject
    from PIL import Image
    if time.time() - A.started > 60 * A.deadline_minutes:
        print(json.dumps(dict(block=B, skipped='scadenza')), flush=True)
        return dict(block=B, deadline=True)
    started = time.time()
    if A.quota_guard is not None and subprocess.run(
            ['python3', str(A.quota_guard), '--minimum-free-gib', str(A.minimum_free_gib), '--minimum-free-files', '25000'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
        print(json.dumps(dict(block=B, skipped='quota')), flush=True)
        return dict(block=B, quota=True)
    manifest = Path(read(A.task_root / 'batches.json')[int(B)])
    rows = read(manifest)['observations']
    ab_path = alpha_beta_file(B)
    ab = {r['rgb_sha256']: r for r in map(json.loads, ab_path.read_text().splitlines())
          if r.get('status') == 'ok' and r.get('align_valid')}
    depth_names = {f"{B}/da/{r['rgb_sha256'][:24]}/{n}" for r in rows for n in ('prediction.npz', 'report.json')}
    if A.depth_local:            # mappe prodotte dalla sezione «profondita» nel task (task/geometry/NNNN/da/...)
        depth = {n: (A.task_root / 'geometry' / n).read_bytes() for n in depth_names
                 if (A.task_root / 'geometry' / n).is_file()}
    else:
        depth = stream_members(f'02_profondita/da/blocco_{B}.tar', depth_names)
    common = {}
    if A.verifica_common:
        products = {p['observation_key']: p for p in read(A.task_root / 'geometry' / B / 'observations.json')}
        want = {}
        for key, p in products.items():
            rep = p.get('representations', {}).get('da_points', {})
            if rep.get('status') == 'ready' and 'path' in rep:
                want[f"{B}/{rep['path']}"] = key
        common = {want[n]: v for n, v in stream_members(f'03_nuvole/da/blocco_{B}.tar', set(want)).items()}
    clouds, samples, scales, out_rows = {}, {}, {}, []
    checks = dict(confrontate=0, sottoinsieme_esatto=0, diverse=0, pixel_comuni=0, pixel_nuovi=0)
    for r in rows:
        key, h = r['observation_key'], r['rgb_sha256']
        row = dict(key=key, frame=r['frame_index'], identity=r['category'], annotation_id=r.get('annotation_id'),
                   detection_idx=int(key.rsplit('__d', 1)[1]), intrinsics=r['intrinsics'], pixel_policy='source')
        try:
            a = ab.get(h)
            if a is None:
                raise ValueError('no_alpha_beta_for_frame')
            pred, rep = depth.get(f'{B}/da/{h[:24]}/prediction.npz'), depth.get(f'{B}/da/{h[:24]}/report.json')
            if pred is None or rep is None:
                raise ValueError('da_depth_unavailable')
            rep = json.loads(rep)
            if rep.get('status') != 'ready' or hashlib.sha256(pred).hexdigest() != rep['artifacts']['prediction']['sha256']:
                raise ValueError('da_depth_not_ready_or_hash_mismatch')
            with np.load(io.BytesIO(pred), allow_pickle=False) as z:
                dmap = z['depth']
            mask = np.asarray(Image.open(r['mask'])) > 0
            if mask.shape != dmap.shape:
                raise ValueError('mask_depth_resolution_mismatch')
            fx, fy, cx, cy = r['intrinsics']
            # identico a shape_tools.pipeline.clouds con pixel_policy 'source' (solo DA)
            maps = backproject(dmap, r['intrinsics'])
            keep = mask & np.isfinite(maps).all(-1) & (maps[..., 2] > 0)
            if keep.sum() < MIN_POINTS:
                raise ValueError('insufficient_valid_object_pixels')
            cam = maps[keep]
            yy, xx = np.nonzero(keep)
            if key in common:
                with np.load(io.BytesIO(common[key]), allow_pickle=False) as zc:
                    cp, cpix = zc['camera_points'], zc['pixels_xy']
                checks['confrontate'] += 1
                lookup = {(x, y): i for i, (x, y) in enumerate(zip(xx.tolist(), yy.tolist()))}
                idx = [lookup.get((int(x), int(y)), -1) for x, y in cpix]
                ok = min(idx) >= 0 and np.array_equal(cam[idx], cp)
                checks['sottoinsieme_esatto' if ok else 'diverse'] += 1
                checks['pixel_comuni'] += len(cpix); checks['pixel_nuovi'] += len(xx)
            d = a['alpha'] * cam[:, 2].astype(float) + a['beta']
            if not np.isfinite(d).all() or (d <= 0).any():
                raise ValueError('non-positive aligned depth')
            p = np.stack([(xx - cx) / fx * d, (yy - cy) / fy * d, d], -1)
            c2w = np.asarray(a['c2w'], float)
            w = p @ c2w[:3, :3].T + c2w[:3, 3]
            name = key.replace('/', '__')
            clouds[name] = w.astype(np.float32)
            wf = clouds[name].astype(float)            # il campione si calcola dalla nuvola come verrà letta (float32)
            samples[name] = np.asarray(shape_feature(wf)[0], float)
            scales[name] = float(np.sqrt(((wf - wf.mean(0)) ** 2).sum(1).mean()))
            row.update(status='ok', align_valid=True, points=int(len(w)), radius_al=scales[name], alpha=a['alpha'],
                       beta=a['beta'], c2w=a['c2w'], alpha_beta_source=f'{ab_path.parent.name}/{ab_path.name}',
                       mask_source=a.get('mask_source'), mask_pixels=int(mask.sum()))
        except Exception as e:      # ogni fallimento resta registrato, mai sostituito in silenzio
            row.update(status='failed', error=str(e) if isinstance(e, ValueError) else f'{type(e).__name__}: {e}')
        out_rows.append(row)
    out_rows.sort(key=lambda r: (r.get('frame', -1), r['key']))
    tmp = A.out / f'.{B}.tmp'
    shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    np.savez_compressed(tmp / 'world_clouds_aligned_fullres.npz', **clouds)
    np.savez_compressed(tmp / 'campioni.npz', **{f'{k}__campione': v for k, v in samples.items()},
                        **{f'{k}__scala': np.array(v) for k, v in scales.items()})
    with open(tmp / 'per_observation.jsonl', 'w') as f:
        for r in out_rows:
            f.write(json.dumps(r) + '\n')
    summary = dict(block=B, pixel_policy='source', observations=len(out_rows), ok=sum(r['status'] == 'ok' for r in out_rows),
                   failed=sum(r['status'] == 'failed' for r in out_rows),
                   failure_reasons={k: sum(r.get('error') == k for r in out_rows) for k in {r.get('error') for r in out_rows} if k},
                   total_points=int(sum(r.get('points', 0) for r in out_rows)), verifica_common=checks,
                   seconds=round(time.time() - started, 1),
                   dtype='float32 world coordinates (EPIC-Fields units, not certified metres); campioni float64')
    (tmp / 'summary.json').write_text(json.dumps(summary, indent=1))
    final = A.out / B
    shutil.rmtree(final, ignore_errors=True)
    tmp.rename(final)
    if summary['ok'] == 0 and summary['failure_reasons'].get('da_depth_unavailable'):
        summary['caricamento'] = 'non caricato: archivio delle profondità non trovato su Drive (blocco da rifare)'
        (final / 'summary.json').write_text(json.dumps(summary, indent=1))
    elif A.drive_dest:
        upload(B, final, summary)
    print(json.dumps(summary), flush=True)
    return summary


def upload(B, folder, summary):
    """Carica NNNN.tar su Drive, verifica l'MD5 e solo allora rimuove la cartella dall'HPC."""
    tar_cmd = ['tar', '--format=gnu', '--numeric-owner', '-cf', '-', '-C', str(A.out), B]
    local = hashlib.md5()
    p = subprocess.Popen(tar_cmd, stdout=subprocess.PIPE)
    for chunk in iter(lambda: p.stdout.read(1 << 20), b''):
        local.update(chunk)
    p.wait()
    dest = f'{A.drive_dest}/{B}.tar'
    p = subprocess.Popen(tar_cmd, stdout=subprocess.PIPE)
    up = rclone('rcat', dest, stdin=p.stdout)
    p.wait()
    remote = rclone('md5sum', dest, capture_output=True, text=True).stdout.split()
    if up.returncode != 0 or not remote or remote[0] != local.hexdigest():
        summary['caricamento'] = 'FALLITO: cartella conservata sull\'HPC'
        return
    (A.out / 'caricati').mkdir(exist_ok=True)
    summary['caricamento'] = dict(drive=dest, md5=local.hexdigest())
    (A.out / 'caricati' / f'{B}.json').write_text(json.dumps(summary, indent=1))
    shutil.rmtree(folder)


def main():
    global A
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--task-root', type=Path, required=True)
    ap.add_argument('--alpha-beta-dir', type=Path, nargs='+', required=True, help='una o più cartelle block_NNNN.jsonl')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--rclone', type=Path)
    ap.add_argument('--drive-base', help='radice della produzione su Drive (02_profondita, 03_nuvole)')
    ap.add_argument('--drive-dest', help='cartella Drive dove caricare i blocchi prodotti (facoltativo)')
    ap.add_argument('--tar-dir', type=Path, help='prova locale: cartella con gli archivi al posto di Drive')
    ap.add_argument('--blocks', help='elenco esplicito separato da virgole (default: tutti quelli archiviati)')
    ap.add_argument('--verifica-common', action='store_true')
    ap.add_argument('--depth-local', action='store_true', help='profondità DA nel task invece che su Drive')
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--pythonpath', type=Path, nargs='*', default=[])
    ap.add_argument('--quota-guard', type=Path)
    ap.add_argument('--minimum-free-gib', type=float, default=6.0)
    ap.add_argument('--deadline-minutes', type=float, default=1e9, help='non avvia nuovi blocchi dopo questo tempo')
    A = ap.parse_args()
    A.started = time.time()
    if A.tar_dir is None and not A.depth_local and (A.rclone is None or not A.drive_base):
        raise SystemExit('Servono --rclone e --drive-base (oppure --tar-dir per una prova locale)')
    A.out.mkdir(parents=True, exist_ok=True)
    todo = A.blocks.split(',') if A.blocks else blocks_available()
    print(json.dumps(dict(blocchi=todo)), flush=True)
    t0, done = time.time(), []
    with Pool(A.workers) as pool:
        pending = []
        for B in todo:
            pending.append(pool.apply_async(build, (B,)))
        for p in pending:
            done.append(p.get())
    print('NUVOLE_SOURCE_OK', json.dumps(dict(blocchi=len(done), ok=sum(s.get('ok', 0) for s in done),
                                              fallite=sum(s.get('failed', 0) for s in done),
                                              rinviati_per_quota=[s['block'] for s in done if s.get('quota')],
                                              rinviati_per_scadenza=[s['block'] for s in done if s.get('deadline')],
                                              secondi=round(time.time() - t0))), flush=True)


if __name__ == '__main__':
    main()
