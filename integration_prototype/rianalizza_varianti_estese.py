"""Analysis only, on the outputs of an extended replay (replay_memory_variants_tracks.py) already on disk.

Written 28 Nov 2026 after job 796397: the replay finished every unit, the final analysis stopped on a
KeyError (frames with clouds from the new blocks were missing from the bootstrap stretches; fixed in
replay_memory_variants.analyse). Recomputes only the query scales (RMS radius of each scored cloud) and
runs the same analysis; pairs and snapshots are read, never rewritten.

Usage: python rianalizza_varianti_estese.py --export export_pm.jsonl --w0 W0.jsonl --aligned DIR [DIR ...]
       --out EXISTING_OUT --variants a,b [--workers 8]
"""
import argparse, json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay_memory_variants as R          # noqa: E402
import replay_memory_variants_tracks as T   # noqa: E402

A = {}


def scale_worker(key):
    if 'aligned' not in A:
        A['aligned'] = T.MultiAligned(A['dirs'])
    return key, R.rms_radius(A['aligned'].points(key))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--export', type=Path, required=True)
    ap.add_argument('--w0', type=Path, required=True)
    ap.add_argument('--aligned', type=Path, nargs='+', required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--variants', required=True)
    ap.add_argument('--workers', type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    names = a.variants.split(',')
    outputs = [o for n in names for o in (n,) + T.V[n][1]]
    missing = [o for o in outputs if not (a.out / f'pairs_{o}.npz').exists()]
    if missing:
        raise SystemExit(f'pairs missing for {missing}')
    frames = R.load_export(a.export)
    keys = sorted({str(k) for o in outputs for k in np.load(a.out / f'pairs_{o}.npz')['key']})
    A['dirs'] = [str(p) for p in a.aligned]
    with Pool(a.workers) as pool:
        R.G['scales'] = dict(pool.map(scale_worker, keys, chunksize=64))
    print(json.dumps(dict(frames=len(frames), scored_clouds=len(keys), seconds=round(time.time() - t0))), flush=True)
    R.analyse(frames, a.w0, a.out, outputs)
    (a.out / 'rianalisi.json').write_text(json.dumps(dict(outputs=outputs, scored_clouds=len(keys),
                                                         seconds=round(time.time() - t0, 1)), indent=1))
    print('RIANALISI_OK', flush=True)


if __name__ == '__main__':
    main()
