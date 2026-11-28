"""Task di un video EPIC-Kitchens: osservazioni con maschera e camera, blocchi, profondità Depth Anything.

`prepara`: stessa procedura del produttore solo-DA verificato per P01_02 (integration_prototype/full_video_enrichment.py,
funzione prepare), senza la dipendenza da SuperFlex: per ogni detection del bundle di Whareformer (frames.json,
nell'ordine originale) cerca l'annotazione VISOR con lo stesso id, nome e bounding box, la rasterizza alla risoluzione
della camera EPIC-Fields, estrae il frame RGB (mapping ufficiale VISOR -> RGB) e registra intrinseci e posa. Le
osservazioni senza maschera o con maschere in conflitto restano fuori e sono contate in coverage.json. Blocchi da 512
osservazioni in ordine di frame (task/batches.json).
`profondita`: per i blocchi indicati, lo stadio `da` di shape_tools.pipeline (GPU), con la configurazione indicata
ridotta a sources = [da] (modello e revisione fissati nella configurazione): task/geometry/NNNN/da/<rgb>/prediction.npz.

Uso: python produzione_task.py prepara --impostazioni settings.json
     python produzione_task.py profondita --impostazioni settings.json --blocchi 0-215
settings.json: video, task, frames (frames.json del bundle), fields (EPIC-Fields), mapping (mappings.json VISOR->RGB),
annotations (zip VISOR), rgb_tar (archivio RGB ufficiale), config_profondita (configurazione di shape_tools con
da.model e da.revision), python_da (interprete con transformers/torch), batch_size (512).
"""
import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))


def save(p, value):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf-8')
    tmp.replace(p)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def settings(path, frames=None):
    path = Path(path).resolve(); s = read(path)
    if frames is not None:                      # frames.json del bundle costruito dalla pipeline
        s['frames'] = str(Path(frames).resolve())
    if not re.fullmatch(r'P\d{2}_\d{2,3}', s['video']):
        raise SystemExit('STOP: video non valido')
    for k in ('task', 'frames', 'fields', 'mapping', 'annotations', 'rgb_tar', 'config_profondita'):
        if k == 'frames' and frames is not None:
            continue
        s[k] = str((path.parent / s[k]).resolve())
    return s


def visor_entries(stream):
    """Lettura in streaming di `video_annotations` (stessa logica di full_video_enrichment.annotations)."""
    buffer = ''
    while True:
        b = stream.read(65536)
        if not b:
            raise ValueError('Missing video_annotations')
        buffer += b
        m = re.search(r'"video_annotations"\s*:\s*\[', buffer)
        if m:
            buffer = buffer[m.end():]; break
    decoder = json.JSONDecoder()
    while True:
        buffer = buffer.lstrip(' \t\r\n,')
        if buffer.startswith(']'):
            return
        try:
            value, end = decoder.raw_decode(buffer)
        except json.JSONDecodeError:
            b = stream.read(65536)
            if not b:
                raise ValueError('Truncated annotation record')
            buffer += b
            continue
        buffer = buffer[end:]
        yield value


def geometry_config(s):
    cfg = read(s['config_profondita'])
    cfg['sources'] = ['da']
    for k in ('moge', 'superflex'):
        cfg.pop(k, None)
    cfg.setdefault('clouds', {}).update(pixel_policy='source', minimum_points=64)
    if not re.fullmatch('[a-f0-9]{40}', str(cfg.get('da', {}).get('revision', ''))):
        raise SystemExit('STOP: config_profondita deve fissare da.revision (commit di 40 caratteri)')
    return cfg


def prepara(s):
    import numpy as np
    import cv2
    from PIL import Image
    task = Path(s['task']); task.mkdir(parents=True, exist_ok=True)
    receipt = dict(settings={k: v for k, v in s.items()},
                   files={k: sha(s[k]) for k in ('frames', 'fields', 'mapping', 'annotations', 'rgb_tar', 'config_profondita')},
                   code=sha(__file__))
    if (task / 'preparation.json').exists():
        if read(task / 'preparation.json') != receipt:
            raise SystemExit('STOP: ingressi, impostazioni o codice cambiati: usare un nuovo task')
        if (task / 'coverage.json').exists():
            return read(task / 'coverage.json')
    save(task / 'preparation.json', receipt)
    save(task / 'inputs/config.json', geometry_config(s))
    video = s['video']; frames = read(s['frames'])
    fields = read(s['fields']); mapping = read(s['mapping'])[video]
    baseline, targets = {}, []
    for f in frames:
        frame = f['frame']
        by_id = {a['id']: (i, a) for i, a in enumerate(f['annotations'])}
        if len(by_id) != len(f['annotations']) or frame in baseline:
            raise ValueError('Duplicate annotation id or frame')
        baseline[frame] = by_id
        targets.extend(f'{video}/{frame}__d{i}' for i in range(len(f['annotations'])))
    wanted = {mapping.get(video + '_' + f + '.jpg') for f in baseline} - {None}
    rgbdir = task / 'inputs/rgb'; rgbdir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(s['rgb_tar']) as tar:
        for member in tar:
            name = Path(member.name).name
            if not member.isfile() or name not in wanted:
                continue
            dest = rgbdir / name
            if not dest.exists() or dest.stat().st_size != member.size:
                with tar.extractfile(member) as src, dest.with_suffix('.tmp').open('wb') as out:
                    shutil.copyfileobj(src, out)
                dest.with_suffix('.tmp').replace(dest)
    width, height = fields['camera']['width'], fields['camera']['height']
    if fields['camera'].get('model', 'PINHOLE') != 'PINHOLE':
        raise ValueError('Expected PINHOLE camera')
    masks = task / 'inputs/masks'; masks.mkdir(exist_ok=True)
    matched, conflicts, rgbchecks = {}, set(), {}
    with zipfile.ZipFile(s['annotations']) as z:
        members = [n for n in z.namelist() if n.endswith('.json')]
        if len(members) != 1:
            raise ValueError('Ambiguous VISOR archive')
        with z.open(members[0]) as stream:
            for entry in visor_entries(io.TextIOWrapper(stream, encoding='utf-8')):
                visor = Path(entry['image']['name']).stem
                frame = 'frame_' + visor.rsplit('_', 1)[-1]; refs = baseline.get(frame)
                if refs is None:
                    continue
                rgb = mapping.get(visor + '.jpg')
                if not rgb or not (rgbdir / rgb).is_file() or rgb not in fields['images']:
                    continue
                if rgb not in rgbchecks:
                    with Image.open(rgbdir / rgb) as im:
                        if im.size != (width, height):
                            raise ValueError('RGB/camera size mismatch')
                    rgbchecks[rgb] = sha(rgbdir / rgb)
                for a in entry['annotations']:
                    found = refs.get(a['id'])
                    polys = [p for p in a['segments'] if p]
                    if found is None or not polys:
                        continue
                    i, official = found; key = f'{video}/{frame}__d{i}'
                    pts = [p for poly in polys for p in poly]
                    box = [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts) + 1, max(p[1] for p in pts) + 1]
                    if a['name'] != official['name'] or list(map(int, box)) != official['bounding_box']:
                        continue
                    mask = np.zeros((480, 854), np.uint8)
                    cv2.fillPoly(mask, [np.asarray(p, np.int32) for p in polys], 1)
                    mask = cv2.resize(mask, (width, height), interpolation=cv2.INTER_NEAREST)
                    if not mask.any():
                        continue
                    mh = hashlib.sha256(mask.tobytes()).hexdigest()
                    if key in matched:
                        if matched[key]['mask_pixel_sha256'] != mh:
                            conflicts.add(key)
                        continue
                    dest = masks / (key.split('/')[-1] + '.png'); Image.fromarray(mask * 255).save(dest)
                    matched[key] = dict(observation_key=key, video=video, frame_index=int(frame.split('_')[-1]),
                                        detection_idx=i, annotation_id=a['id'], category=a['name'], bbox=box,
                                        expected_frame_objects=len(refs), rgb=str((rgbdir / rgb).resolve()),
                                        mask=str(dest.resolve()), intrinsics=fields['camera']['params'][:4],
                                        camera_pose=fields['images'][rgb], rgb_sha256=rgbchecks[rgb],
                                        mask_sha256=sha(dest), mask_pixel_sha256=mh, visor_frame=entry['image']['name'],
                                        temporal_alias=Path(rgb).stem != frame)
    rows = [matched[k] for k in targets if k in matched and k not in conflicts]
    save(task / 'inputs/manifest.json', dict(schema_version=1, observations=rows))
    size, batches = s.get('batch_size', 512), []
    for i in range(0, len(rows), size):
        path = task / 'batches' / f'{i // size:04d}.json'
        save(path, dict(schema_version=1, observations=rows[i:i + size])); batches.append(str(path))
    save(task / 'batches.json', batches)
    cov = dict(video=video, target_observations=len(targets), eligible=len(rows), batches=len(batches),
               missing=len([k for k in targets if k not in matched]), conflicting_masks=sorted(conflicts),
               temporal_aliases=sum(r['temporal_alias'] for r in rows))
    save(task / 'coverage.json', cov)
    return cov


def block_range(text, n):
    if not text:
        return list(range(n))
    lo, hi = map(int, str(text).split('-'))
    return [b for b in range(lo, hi + 1) if b < n]


def profondita(s, blocchi, pythonpath):
    import os
    task = Path(s['task']); batches = read(task / 'batches.json')
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, pythonpath)), HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    done = []
    for b in block_range(blocchi, len(batches)):
        subprocess.run([s.get('python_da', sys.executable), '-u', '-m', 'shape_tools.pipeline', 'da', '--manifest', batches[b],
                        '--config', str(task / 'inputs/config.json'), '--output', str(task / 'geometry' / f'{b:04d}')],
                       env=env, check=True)
        done.append(f'{b:04d}')
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fase', choices=['prepara', 'profondita'])
    ap.add_argument('--impostazioni', type=Path, required=True)
    ap.add_argument('--blocchi')
    ap.add_argument('--pythonpath', type=Path, nargs='*', default=[])
    ap.add_argument('--frames', type=Path, help='frames.json del bundle (sostituisce quello delle impostazioni)')
    a = ap.parse_args()
    s = settings(a.impostazioni, a.frames)
    out = prepara(s) if a.fase == 'prepara' else profondita(s, a.blocchi, a.pythonpath)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
