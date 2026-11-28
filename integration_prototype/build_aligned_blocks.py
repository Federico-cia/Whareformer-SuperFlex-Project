"""Scene-aligned full-resolution DA clouds for production blocks archived on Drive (27 Nov 2026).

Same transformation as build_aligned_fullres.py / job 786174 (aligned depth alpha*z + beta,
back-projection with the intrinsics, EPIC-Fields c2w), applied to the blocks produced by the
night chain: raw DA clouds are streamed from the per-type archive on Drive
(03_nuvole/da/blocco_NNNN.tar, already MD5-verified at upload) and every cloud is checked
against the SHA-256 recorded in the block's observations.json. Alpha/beta come from the
per-block files written by the chain (alpha_beta/block_NNNN.jsonl). One output folder per block,
written to a temporary name and renamed when complete, so the job can be resumed.
Nothing is deleted; nothing on Drive is modified.

Usage (HPC): python build_aligned_blocks.py --task-root TASK --alpha-beta-dir AB --out OUT
               --rclone ~/bin/rclone --drive-base gdrive:.../p01_full_enrichment_20261121_v1 [--workers 4]
Local test:  ... --tar-dir FOLDER_WITH_blocco_NNNN.tar (instead of --rclone/--drive-base)
"""
import argparse, hashlib, io, json, shutil, subprocess, tarfile, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np

A = None


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def blocks_to_build(a):
    done = []
    for marker in sorted((a.task_root / 'completed').glob('*.json')):
        b = int(marker.stem)
        if b in a.exclude:
            continue
        B = f'{b:04d}'
        if not (a.task_root / 'geometry' / B / 'ARCHIVIATO.json').is_file():
            continue                                    # not yet archived on Drive
        if not (a.alpha_beta_dir / f'block_{B}.jsonl').is_file():
            continue
        if (a.out / B / 'summary.json').is_file():
            continue                                    # already built (resume)
        done.append(B)
    return done


def open_stream(B):
    if A.tar_dir is not None:
        return None, open(A.tar_dir / f'blocco_{B}.tar', 'rb')
    cmd = [str(A.rclone), 'cat', f'{A.drive_base}/03_nuvole/da/blocco_{B}.tar', '--contimeout', '30s',
           '--timeout', '120s', '--retries', '3']
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    return proc, proc.stdout


def build(B):
    started = time.time()
    if A.quota_guard is not None:       # keep room for the production chain (its own reserve is 4 GiB)
        ok = subprocess.run(['python3', str(A.quota_guard), '--minimum-free-gib', str(A.minimum_free_gib),
                             '--minimum-free-files', '25000'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
        if not ok:
            print(json.dumps(dict(block=B, skipped='quota')), flush=True)
            return dict(block=B, ok=0, failed=0, skipped=0, quota=True)
    root = A.task_root / 'geometry' / B
    products = read(root / 'observations.json')
    sources = {r['observation_key']: r for r in read(A.task_root / 'batches' / f'{B}.json')['observations']}
    frames = {}
    for r in map(json.loads, (A.alpha_beta_dir / f'block_{B}.jsonl').read_text().splitlines()):
        if r.get('status') == 'ok' and r.get('align_valid'):
            frames[r['rgb_sha256']] = r
    wanted, skipped = {}, {}
    for row in products:
        key = row['observation_key']
        rep = row.get('representations', {}).get('da_points', {})
        so = sources.get(key)
        if so is None:
            skipped[key] = 'not_in_batch'; continue
        if rep.get('status', 'ready') != 'ready' or 'path' not in rep:
            skipped[key] = 'da_points_unavailable'; continue
        ab = frames.get(so['rgb_sha256'])
        if ab is None:
            skipped[key] = 'no_alpha_beta_for_frame'; continue
        wanted[f"{B}/{rep['path']}"] = (key, so, rep['sha256'], ab)
    clouds, rows = {}, []
    proc, stream = open_stream(B)
    try:
        with tarfile.open(fileobj=stream, mode='r|') as tar:
            for member in tar:
                item = wanted.pop(member.name, None)
                if item is None:
                    continue
                key, so, digest, ab = item
                data = tar.extractfile(member).read()
                row = dict(key=key, frame=so['frame_index'], identity=so['category'], annotation_id=so.get('annotation_id'),
                           detection_idx=int(key.rsplit('__d', 1)[1]), intrinsics=so['intrinsics'],
                           raw_points_sha256=digest, alpha=ab['alpha'], beta=ab['beta'], c2w=ab['c2w'],
                           alpha_beta_source=f'notte_20261126_block_{B}', mask_source=ab.get('mask_source'))
                if hashlib.sha256(data).hexdigest() != digest:
                    row.update(status='failed', error='raw cloud hash mismatch'); rows.append(row); continue
                with np.load(io.BytesIO(data), allow_pickle=False) as z:
                    cam, pix = z['camera_points'].astype(float), z['pixels_xy']
                fx, fy, cx, cy = so['intrinsics']
                d = ab['alpha'] * cam[:, 2] + ab['beta']
                if not np.isfinite(d).all() or (d <= 0).any():
                    row.update(status='failed', error='non-positive aligned depth'); rows.append(row); continue
                p = np.stack([(pix[:, 0] - cx) / fx * d, (pix[:, 1] - cy) / fy * d, d], -1)
                c2w = np.asarray(ab['c2w'], float)
                w = p @ c2w[:3, :3].T + c2w[:3, 3]
                clouds[key.replace('/', '__')] = w.astype(np.float32)
                row.update(status='ok', align_valid=True, points=int(len(w)),
                           radius_al=float(np.sqrt(((w - w.mean(0)) ** 2).sum(1).mean())))
                rows.append(row)
    finally:
        stream.close()
        if proc is not None:
            proc.wait()
    for path, (key, *_rest) in wanted.items():
        rows.append(dict(key=key, status='failed', error='raw cloud not found in archive'))
    rows.sort(key=lambda r: (r.get('frame', -1), r['key']))
    tmp = A.out / f'.{B}.tmp'
    shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    np.savez_compressed(tmp / 'world_clouds_aligned_fullres.npz', **clouds)
    with open(tmp / 'per_observation.jsonl', 'w') as f:
        for r in rows:
            f.write(json.dumps(r) + '\n')
    summary = dict(block=B, observations=len(rows), ok=sum(r['status'] == 'ok' for r in rows),
                   failed=sum(r['status'] == 'failed' for r in rows), skipped=len(skipped),
                   skipped_reasons={k: sum(v == k for v in skipped.values()) for k in set(skipped.values())},
                   failure_reasons={k: sum(r.get('error') == k for r in rows) for k in {r.get('error') for r in rows} if k},
                   total_points=int(sum(r.get('points', 0) for r in rows)), seconds=round(time.time() - started, 1),
                   dtype='float32 world coordinates (EPIC-Fields units, not certified metres)')
    (tmp / 'summary.json').write_text(json.dumps(summary, indent=1))
    tmp.rename(A.out / B)
    print(json.dumps(summary), flush=True)
    return summary


def main():
    global A
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--task-root', type=Path, required=True)
    ap.add_argument('--alpha-beta-dir', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--rclone', type=Path)
    ap.add_argument('--drive-base')
    ap.add_argument('--tar-dir', type=Path)
    ap.add_argument('--exclude', default='0-14', help='blocks already in the v2 aligned set')
    ap.add_argument('--blocks', help='explicit comma-separated list (default: every archived block)')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--quota-guard', type=Path, help='hpc_quota_guard.py: skip blocks when free space is low')
    ap.add_argument('--minimum-free-gib', type=float, default=6.0)
    A = ap.parse_args()
    lo, hi = map(int, A.exclude.split('-')) if A.exclude else (0, -1)
    A.exclude = set(range(lo, hi + 1))
    if A.tar_dir is None and (A.rclone is None or not A.drive_base):
        raise ValueError('Give --rclone and --drive-base, or --tar-dir for a local test')
    A.out.mkdir(parents=True, exist_ok=True)
    todo = A.blocks.split(',') if A.blocks else blocks_to_build(A)
    print(json.dumps(dict(blocks=todo)), flush=True)
    with Pool(A.workers) as pool:
        summaries = pool.map(build, todo, chunksize=1)
    total = dict(blocks=len(summaries), ok=sum(s['ok'] for s in summaries), failed=sum(s['failed'] for s in summaries),
                 skipped=sum(s['skipped'] for s in summaries), skipped_for_quota=[s['block'] for s in summaries if s.get('quota')])
    print('ALLINEAMENTO_BLOCCHI_OK', json.dumps(total), flush=True)


if __name__ == '__main__':
    main()
