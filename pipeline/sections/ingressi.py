"""Sezione «ingressi»: bundle di Whareformer e sorgente delle nuvole, con inventario e hash.

Se ingressi.bundle è vuoto, il bundle viene costruito qui dalle feature ufficiali degli autori
(pipeline/prepara_bundle.py: ingressi.feature_ufficiali, checkpoint, config_whareformer, sorgente_whareformer);
la costruzione riproduce esattamente il bundle di P01_01 usato finora (features.npz e frames.json identici).
"""
import json

from ..util import resolve, hash_file, hash_modules, bundle_dir
from ..clouds import open_clouds

RICHIEDE = ()
BUNDLE_FILES = ('input_manifest.json', 'frames.json', 'features.npz', 'whareformer.pt', 'effective_config.yaml')


def config_part(cfg):
    return dict(video=cfg['video'], ingressi=cfg['ingressi'])


def code_hashes():
    return hash_modules('ingressi.py', 'clouds.py', 'prepara_bundle.py')


def input_signature(cfg, run_dir):
    from ..provenance import ingressi_signature
    return ingressi_signature(cfg, run_dir)


def esegui(cfg, run_dir, out):
    i, produced = cfg['ingressi'], []
    if not i.get('bundle'):
        need = [k for k in ('feature_ufficiali', 'checkpoint', 'config_whareformer', 'sorgente_whareformer') if not i.get(k)]
        if need:
            raise SystemExit(f'STOP: senza ingressi.bundle servono ingressi.{", ingressi.".join(need)}')
        from ..prepara_bundle import build
        build(cfg['video']['id'], resolve(i['feature_ufficiali']), resolve(i['checkpoint']), resolve(i['config_whareformer']),
              resolve(i['sorgente_whareformer']), out / 'bundle', i.get('fps', 60))
        produced += [f'bundle/{n}' for n in BUNDLE_FILES]
    bundle = bundle_dir(cfg, run_dir) if i.get('bundle') else out / 'bundle'
    missing = [n for n in BUNDLE_FILES if not (bundle / n).exists()] + ([] if (bundle / 'original_src').is_dir() else ['original_src/'])
    if missing:
        raise SystemExit(f'STOP: bundle {bundle} incompleto, mancano {missing}')
    plan = json.loads((bundle / 'input_manifest.json').read_text(encoding='utf-8'))
    if plan.get('video') != cfg['video']['id']:
        raise SystemExit(f"STOP: il bundle è del video {plan.get('video')}, la configurazione dice {cfg['video']['id']}")
    frames = json.loads((bundle / 'frames.json').read_text(encoding='utf-8'))
    last = cfg['video']['frame_finale'] or cfg['video']['orizzonte_valutazione']
    used = [r for r in frames if r['frame_index'] <= last]
    keys = {f"{plan['video']}/{r['frame']}__d{k}": a['name'] for r in used for k, a in enumerate(r['annotations'])}
    inv_clouds, with_cloud = {}, []
    if i.get('nuvole_blocchi') or i.get('nuvole_allineate'):
        clouds = open_clouds(cfg)
        if hasattr(clouds, 'blocks'):
            inv_clouds = dict(blocchi=clouds.blocks, sorgente=str(clouds.source))
        else:
            inv_clouds = clouds.hashes
            with_cloud = [k for k in keys if k in clouds.rows]
            wrong = [k for k in with_cloud if clouds.rows[k].get('identity', keys[k]) != keys[k]]
            if wrong:
                raise SystemExit(f'STOP: identità diverse fra annotazioni e nuvole: {wrong[:5]}')
        clouds.close()
    inv = dict(video=plan['video'], fps=plan.get('fps'), bundle={n: hash_file(bundle / n) for n in BUNDLE_FILES},
               nuvole=inv_clouds or 'prodotte dalla sezione «nuvole» di questa run', frame_annotati=len(used),
               ultimo_frame=used[-1]['frame_index'] if used else None, osservazioni=len(keys),
               osservazioni_con_nuvola=len(with_cloud) if with_cloud else None)
    (out / 'inventario.json').write_text(json.dumps(inv, indent=1), encoding='utf-8')
    print(json.dumps({k: inv[k] for k in ('video', 'frame_annotati', 'osservazioni')}), flush=True)
    return produced + ['inventario.json']
