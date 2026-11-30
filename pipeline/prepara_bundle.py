"""Bundle di Whareformer per un video EPIC-Kitchens, dalle feature ufficiali degli autori.

Ingressi (cartella delle feature ufficiali del video, archivio pubblico di Whareformer `epic_osnom/observations/<video>/`):
  object_annotations.json       elenco `video_annotations`: per frame, detection con id, nome, bounding box
  2D_feat_masked_PCA_256d.pkl   per frame, array (n_detection, 256) di appearance
  3D_feat_aligned.pkl           per frame, array (n_detection, 3) di posizione nella scena
più il checkpoint di Whareformer, la configurazione (effective_config.yaml) e il sorgente originale.

Uscita (contratto di tracking_inputs.load_frames): input_manifest.json (video, fps), frames.json (per frame:
frame, frame_index, offset, annotations nell'ordine originale), features.npz (app, loc concatenati nello stesso
ordine), whareformer.pt, effective_config.yaml, original_src/. Le detection restano nell'ordine delle feature
ufficiali; un frame con conteggi diversi fra annotazioni e feature ferma la preparazione.

Uso: python prepara_bundle.py --video P01_01 --feature DIR --checkpoint whareformer.pt --config effective_config.yaml
       --sorgente original_src --out BUNDLE [--fps 60]
"""
import argparse
import hashlib
import json
import pickle
import shutil
from pathlib import Path

import numpy as np


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def build(video, feature_dir, checkpoint, config, source, out, fps=60):
    feature_dir, out = Path(feature_dir), Path(out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f'STOP: {out} esiste già e non è vuota (nessuna sovrascrittura)')
    out.mkdir(parents=True, exist_ok=True)
    ann = json.loads((feature_dir / 'object_annotations.json').read_text(encoding='utf-8'))['video_annotations']
    with open(feature_dir / '2D_feat_masked_PCA_256d.pkl', 'rb') as f:
        app_by = pickle.load(f)          # file dell'archivio ufficiale degli autori
    with open(feature_dir / '3D_feat_aligned.pkl', 'rb') as f:
        loc_by = pickle.load(f)
    frames, apps, locs, offset = [], [], [], 0
    for entry in ann:
        name = entry['frame_name']
        dets = entry['annotations']
        if name not in app_by or name not in loc_by:
            raise SystemExit(f'STOP: feature mancanti per {name}')
        a, l = np.asarray(app_by[name], np.float32), np.asarray(loc_by[name], np.float32)
        if a.shape != (len(dets), 256) or l.shape != (len(dets), 3):
            raise SystemExit(f'STOP: {name}: {len(dets)} detection ma feature {a.shape}/{l.shape}')
        frames.append(dict(frame=name, frame_index=int(name.split('_')[-1]), offset=offset,
                           annotations=[dict(id=d['id'], name=d['name'], bounding_box=d['bounding_box']) for d in dets]))
        apps.append(a); locs.append(l); offset += len(dets)
    if [f['frame_index'] for f in frames] != sorted(f['frame_index'] for f in frames):
        raise SystemExit('STOP: frame non in ordine temporale')
    np.savez(out / 'features.npz', app=np.concatenate(apps), loc=np.concatenate(locs))
    (out / 'frames.json').write_text(json.dumps(frames), encoding='utf-8')
    shutil.copy2(checkpoint, out / 'whareformer.pt')
    shutil.copy2(config, out / 'effective_config.yaml')
    shutil.copytree(source, out / 'original_src', ignore=shutil.ignore_patterns('__pycache__', '.git'))
    manifest = dict(video=video, fps=fps, frames=len(frames), observations=offset,
                    first_frame=frames[0]['frame_index'] if frames else None,
                    last_frame=frames[-1]['frame_index'] if frames else None,
                    sources={n: sha(feature_dir / n) for n in ('object_annotations.json', '2D_feat_masked_PCA_256d.pkl',
                                                                '3D_feat_aligned.pkl')},
                    checkpoint_sha256=sha(out / 'whareformer.pt'), config_sha256=sha(out / 'effective_config.yaml'),
                    builder='pipeline/prepara_bundle.py')
    (out / 'input_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--video', required=True)
    ap.add_argument('--feature', type=Path, required=True)
    ap.add_argument('--checkpoint', type=Path, required=True)
    ap.add_argument('--config', type=Path, required=True)
    ap.add_argument('--sorgente', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--fps', type=int, default=60)
    a = ap.parse_args()
    print(json.dumps(build(a.video, a.feature, a.checkpoint, a.config, a.sorgente, a.out, a.fps), indent=1))


if __name__ == '__main__':
    main()
