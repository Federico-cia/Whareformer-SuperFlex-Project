"""Sezione «memoria»: la memoria geometrica lungo le associazioni di Whareformer (modalità diagnostica).

Legge whareformer.jsonl (candidati, logit e associazioni per frame) e le nuvole/campioni, e per ogni frame, in
ordine causale: (1) distanza D2 fra ogni detection con nuvola e il descrittore pubblicato da ogni track
candidata (banco: minima sulle viste); (2) aggiornamento delle memorie con le associazioni del frame;
(3) pubblicazione dei nuovi descrittori, letti solo dal frame successivo. Stesse regole della run con memoria
dentro il tracker (sezione «tracking»): in modalità diagnostica le associazioni non dipendono dalla geometria,
quindi il risultato è identico (collaudo nei test) e una memoria diversa si prova in minuti, senza Whareformer.

Prodotti: export_pm.jsonl (stesso formato dell'export 794374), riepilogo.json, istantanee/ (solo con la memoria
a punti completa: memoria.accettazione = completa).

memoria.uscita: banco_viste (definitiva, D23) | memoria | ultima_vista | banco_recente.
memoria.accettazione: leggera (stesse condizioni di scarto, senza allineamento né fusione: per il banco)
                      | completa (memoria a punti D17 con fusione: necessaria per uscita «memoria» e per le tavole).
"""
import json
import time

import numpy as np

from .. import config as C
from ..util import use_prototype, hash_modules, section_dir
from ..clouds import open_clouds

def RICHIEDE(cfg):
    i = cfg['ingressi']
    own = () if (i.get('nuvole_blocchi') or i['nuvole_allineate']) else ('nuvole',)
    return ('ingressi', 'whareformer') + own
BANK_SPACING = 0.5


def config_part(cfg):
    return dict(video=cfg['video'], ingressi=cfg['ingressi'], memoria=cfg['memoria'],
                parametri_memoria=C.memory_parameters(cfg),
                istantanee=[cfg['tracking'][k] for k in ('istantanee', 'aggiornamenti_istantanee', 'max_punti_istantanea')])


def code_hashes():
    return hash_modules('memoria.py', 'clouds.py', 'memoria_leggera.py', 'point_memory.py', 'point_memory_pipeline.py')


def jsonable(value):
    if isinstance(value, np.ndarray):
        return [jsonable(v) for v in value.tolist()]
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, list):
        return [jsonable(v) for v in value]
    return value


def replay(frames, clouds, cfg, export, snap_dir=None):
    from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory
    from point_memory_pipeline import shape_feature
    from ..memoria_leggera import LightMemory
    from .tracking import snapshot_arrays
    m_cfg, t_cfg = cfg['memoria'], cfg['tracking']
    uscita, light = m_cfg['uscita'], m_cfg['accettazione'] == 'leggera'
    if uscita == 'memoria' and light:
        raise SystemExit("STOP: l'uscita «memoria» (forma fusa) richiede memoria.accettazione = completa")
    mcfg = PointMemoryConfig(**C.memory_parameters(cfg))
    Memory = LightMemory if light else PointShapeMemory
    memories, published, last_view, bank, bank_t = {}, {}, {}, {}, {}
    last_name, statuses, names_seen, snaps = {}, {}, {}, {}
    snap_at = set(t_cfg['aggiornamenti_istantanee'])
    started, n_frames = time.perf_counter(), 0
    with open(export, 'x', encoding='utf-8') as stream:
        for f in frames:
            n_frames += 1
            frame, t, keys, names = f['frame_index'], f['timestamp'], f['keys'], f['names']
            tids = [str(x) for x in f['track_ids']]
            clouds.advance(frame)
            has = [k in clouds.rows for k in keys]
            if any(h and clouds.rows[k].get('identity', name) != name for k,name,h in zip(keys,names,has)):
                raise SystemExit('STOP: identità delle nuvole diversa da quella del bundle')
            feats = {k: (clouds.feature(k) if h else None) for k, h in zip(keys, has)}
            pre_gate = set(published)
            dist = np.full((len(keys), len(tids)), np.nan)
            for i, k in enumerate(keys):
                if feats[k] is None:
                    continue
                d2 = np.asarray(feats[k][1], float)
                for j, tid in enumerate(tids):
                    e = published.get(tid)
                    if e is not None:
                        dist[i, j] = float(np.abs(e - d2).mean(axis=1).min()) if e.ndim == 2 else float(np.mean(np.abs(d2 - e)))
            new_pub = {}
            for key, tid in f['assignments'].items():
                tid = str(tid)
                if key not in clouds.rows:
                    statuses['missing'] = statuses.get('missing', 0) + 1
                    continue
                row = clouds.rows[key]
                obs = PointObservation(key, frame, t, clouds.points(key), bool(row.get('align_valid', True)),
                                       provenance=dict(alpha_beta=row.get('alpha_beta_source')))
                m = memories.get(tid) or Memory('video', tid, mcfg)
                ok, diag = m.update(obs)
                if not ok:
                    statuses[diag['reason']] = statuses.get(diag['reason'], 0) + 1
                    continue
                memories[tid] = m
                statuses['accepted'] = statuses.get('accepted', 0) + 1
                nm = names[keys.index(key)]
                names_seen.setdefault(tid, {})[nm] = names_seen.get(tid, {}).get(nm, 0) + 1
                if snap_dir is not None and not light and m.valid_updates in snap_at:
                    snaps.setdefault(tid, {}).update(snapshot_arrays(m, tid, f'u{m.valid_updates:04d}', frame,
                                                                     names_seen[tid], t_cfg['max_punti_istantanea']))
                q = feats[key]
                new_key_view = False
                if uscita != 'memoria' and q is not None:
                    last_view[tid] = np.asarray(q[1], float)
                    if t - bank_t.get(tid, -np.inf) >= BANK_SPACING:
                        bank.setdefault(tid, []).append(np.asarray(q[1], float)); bank_t[tid] = t; new_key_view = True
                if not m.gate():
                    continue
                if uscita == 'memoria':
                    try:
                        new_pub[tid] = np.asarray(shape_feature(m.output_points())[1], float)
                    except ValueError:
                        statuses['unpublished'] = statuses.get('unpublished', 0) + 1
                elif uscita == 'ultima_vista' and tid in last_view:
                    new_pub[tid] = last_view[tid]
                elif uscita == 'banco_viste' and bank.get(tid) and (new_key_view or tid not in published):
                    new_pub[tid] = np.stack(bank[tid])
                elif uscita == 'banco_recente' and bank.get(tid) and tid in last_view:
                    new_pub[tid] = np.stack(bank[tid] + [last_view[tid]])
            published.update(new_pub)
            labels = [[None if last_name.get(x) is None else int(nm == last_name[x]) for x in tids] for nm in names]
            stream.write(json.dumps(dict(
                frame_index=frame, timestamp=t, keys=keys, names=names, has_geometry=has, track_ids=tids,
                track_last_name=[last_name.get(x) for x in tids], track_gate=[int(x in pre_gate) for x in tids],
                original_logits=f['original_logits'], distances=jsonable(dist),
                labels_same_name=labels, assignments=f['assignments'], published_after_frame=sorted(new_pub))) + '\n')
            for key, tid in f['assignments'].items():
                last_name[str(tid)] = names[keys.index(key)]
            if n_frames % 2000 == 0:
                print(json.dumps(dict(sezione='memoria', frame=frame, s=round(time.perf_counter() - started))), flush=True)
    if snap_dir is not None and not light:
        for tid, m in memories.items():
            if m.initialized:
                snaps.setdefault(tid, {}).update(snapshot_arrays(m, tid, 'finale', m.last_frame, names_seen.get(tid, {}),
                                                                 t_cfg['max_punti_istantanea']))
        for tid, arrays in snaps.items():
            np.savez_compressed(snap_dir / f'snapshots_{tid}.npz', **arrays)
    sizes = {tid: (len(bank.get(tid, [])) if uscita != 'memoria' else None) for tid in memories}
    return dict(frames=n_frames, seconds=round(time.perf_counter() - started, 1), memory_statuses=statuses,
                tracks_with_memory=len(memories), tracks_gate_open=sum(m.gate() for m in memories.values()),
                tracks_with_published_descriptor=len(published),
                viste_nel_banco=dict(totale=sum(v or 0 for v in sizes.values()), massimo=max([v or 0 for v in sizes.values()] or [0])))


def esegui(cfg, run_dir, out):
    use_prototype()
    clouds = open_clouds(cfg, run_dir)
    frames = (json.loads(line) for line in open(section_dir(cfg, run_dir, 'whareformer') / 'whareformer.jsonl', encoding='utf-8'))
    snap_dir = None
    if cfg['tracking']['istantanee'] and cfg['memoria']['accettazione'] == 'completa':
        snap_dir = out / 'istantanee'; snap_dir.mkdir()
    try:
        summary = replay(frames, clouds, cfg, out / 'export_pm.jsonl', snap_dir)
    finally:
        clouds.close()
    summary.update(memoria=dict(variante=cfg['memoria']['variante'], uscita=cfg['memoria']['uscita'],
                                accettazione=cfg['memoria']['accettazione'], parametri=C.memory_parameters(cfg)),
                   nuvole=clouds.hashes)
    (out / 'riepilogo.json').write_text(json.dumps(summary, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: summary[k] for k in ('frames', 'seconds', 'memory_statuses', 'viste_nel_banco')}), flush=True)
    produced = ['export_pm.jsonl', 'riepilogo.json']
    if snap_dir is not None:
        produced += [f'istantanee/{p.name}' for p in sorted(snap_dir.iterdir())]
    return produced
