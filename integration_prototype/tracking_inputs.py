"""Input helpers for the live-tracker runs (real bundle, aligned clouds, original tracker).

Copied verbatim from run_memory_grid.py (option A grid, archived on 26 November 2026 in
archivio_codice/20261126_percorsi_superati/) so that run_point_memory_tracking.py no longer
depends on the archived option-A code. Behaviour unchanged.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
import types
import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class AlignedClouds:
    """Nuvole allineate a piena risoluzione (build_aligned_fullres.py), lette su richiesta."""
    def __init__(self, folder):
        folder = Path(folder)
        self.rows = {r['key']: r for r in map(json.loads, (folder / 'per_observation.jsonl').read_text().splitlines())
                     if r.get('status') == 'ok'}
        self.npz = np.load(folder / 'world_clouds_aligned_fullres.npz', allow_pickle=False)
        self.hashes = {n: sha(folder / n) for n in ('per_observation.jsonl', 'summary.json')}

    def camera(self, key):
        r = self.rows[key]
        fx, fy, cx, cy = r['intrinsics']
        return dict(world_to_camera=np.linalg.inv(np.asarray(r['c2w'], float)).tolist(),
                    intrinsics=[fx, fy, cx, cy], image_size=[int(round(2 * cx)), int(round(2 * cy))])

    def points(self, key):
        return self.npz[key.replace('/', '__')].astype(float)


def load_frames(bundle, final_frame):
    sys.path.insert(0, str(bundle / 'original_src'))
    namespace = types.ModuleType('tracking'); namespace.__path__ = [str(bundle / 'original_src/tracking')]
    sys.modules.setdefault('tracking', namespace)
    from tracking.tracker.detection import Detection
    plan = json.loads((bundle / 'input_manifest.json').read_text())
    with np.load(bundle / 'features.npz', allow_pickle=False) as z:
        app, loc = z['app'].copy(), z['loc'].copy()
    frames = []
    for row in json.loads((bundle / 'frames.json').read_text()):
        idx = row['frame_index']
        if idx > final_frame:
            break
        off = row['offset']
        keys = [f'{plan["video"]}/{row["frame"]}__d{i}' for i in range(len(row['annotations']))]
        dets = [Detection(dict(frame=idx, detection_idx=i, obj_name=a['name'], bbox=a['bounding_box'],
                               app=app[off + i], loc=loc[off + i])) for i, a in enumerate(row['annotations'])]
        frames.append(dict(detections=dets, metadata=dict(frame_name=row['frame'], frame_idx=idx,
                           timestamp=idx / plan['fps']), keys=keys, names=[a['name'] for a in row['annotations']]))
    return plan, frames


def whareformer_factory(bundle, cache, seed, threads):
    import torch, yaml
    from tracking.tracker.tracker import StandardTracker
    plan = json.loads((bundle / 'input_manifest.json').read_text())
    cfg = yaml.safe_load((bundle / 'effective_config.yaml').read_text())
    checkpoint = bundle / 'whareformer.pt'
    state = torch.load(checkpoint, map_location='cpu', weights_only=True)
    cpu = Path(cache) / (sha(checkpoint) + '_cpu.pt')
    if not cpu.exists():
        torch.save(state, cpu)
    torch.set_num_threads(threads)
    params = copy.deepcopy(cfg['tracking']); params.update(model=cfg['model'], device_id=None, app_dim=256)
    params['matcher_params']['model_path'] = str(cpu.resolve())
    def factory():
        torch.manual_seed(seed)
        return StandardTracker(copy.deepcopy(params), plan['fps'])
    return factory
