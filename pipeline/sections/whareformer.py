"""Sezione «whareformer»: il tracker originale congelato, una volta sola, senza geometria.

Prodotti:
  W0.jsonl           associazioni per frame nel formato del valutatore ufficiale
  whareformer.jsonl  per frame: detection (chiavi, nomi), track candidate del matcher, logit originali,
                     associazioni. È l'ingresso della sezione «memoria» (modalità diagnostica: la geometria
                     non cambia le associazioni, quindi Whareformer non va rifatto per ogni memoria).
Il tracker gira dentro la stessa interfaccia della run con memoria, senza nuvole: logit e associazioni seguono W0. Il controllo locale corrente riguarda il prefisso
fino al frame 3600; la run 794374 è il riferimento storico full-video. Con tracking.verifica_w0 si esegue
anche W0 puro e si controlla l'identità frame per frame.
"""
import json

from ..util import use_prototype, resolve, hash_modules, bundle_dir
from ..clouds import EmptyClouds

RICHIEDE = ('ingressi',)


def config_part(cfg):
    t = cfg['tracking']
    return dict(video=cfg['video'], bundle=cfg['ingressi']['bundle'], seme=t['seme'],
                thread_torch=t['thread_torch'], verifica_w0=t['verifica_w0'])


def code_hashes():
    return hash_modules('whareformer.py', 'tracking.py', 'frame_coordinator.py', 'geometry_matcher.py',
                        'point_memory_pipeline.py', 'tracking_inputs.py', 'tracking_evaluation.py')


def esegui(cfg, run_dir, out):
    use_prototype()
    from tracking_inputs import load_frames, whareformer_factory
    from .tracking import run_tracker
    bundle = bundle_dir(cfg, run_dir)
    v = cfg['video']
    plan, frames = load_frames(bundle, v['frame_finale'] if v['frame_finale'] is not None else 10 ** 12)
    cache = out / 'assets'; cache.mkdir()
    factory = whareformer_factory(bundle, cache, cfg['tracking']['seme'], cfg['tracking']['thread_torch'])
    # diagnostica pura: niente correzione qui (la sezione «correzione» viene dopo e dipende da questa)
    quiet = dict(cfg, tracking=dict(cfg['tracking'], istantanee=False, peso=0.0, distanza_neutra=0.0))
    rows, summary = run_tracker(frames, factory, plan['video'], EmptyClouds(), 'diagnostic', quiet, out / 'whareformer.jsonl')
    with (out / 'W0.jsonl').open('x', encoding='utf-8') as s:
        for r in rows:
            s.write(json.dumps(r) + '\n')
    report = dict(video=plan['video'], fps=plan['fps'], frames=len(rows), secondi=summary['seconds'])
    if cfg['tracking']['verifica_w0']:
        pure, s2 = run_tracker(frames, factory, plan['video'], EmptyClouds(), 'disabled', quiet)
        diff = [a['frame_index'] for a, b in zip(rows, pure) if a['assignments'] != b['assignments']]
        report['verifica_w0'] = dict(frame_diversi=len(diff), primi=diff[:20], secondi=s2['seconds'])
        if diff or len(rows) != len(pure):
            raise SystemExit(f'ERRORE: le associazioni differiscono da W0 puro in {len(diff)} frame')
    (out / 'riepilogo.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    return ['W0.jsonl', 'whareformer.jsonl', 'riepilogo.json']
