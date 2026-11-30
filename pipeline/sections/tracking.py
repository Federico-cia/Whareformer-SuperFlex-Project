"""Sezione «tracking»: Whareformer + banco/memoria nel ciclo causale, frame per frame.

Opzionale nei valori di base; attiva nelle configurazioni P01_01. Il banco di viste è
l'uscita corrente; la memoria fusa è un confronto esplicitamente selezionato.

Serve quando la geometria cambia le associazioni (correzione attiva) e come riferimento di collaudo: in
modalità diagnostica il percorso modulare «whareformer» + «memoria» dà lo stesso export.

Per ogni frame: nuvole delle detection nella scena -> descrittore D2 delle detection -> punteggi del matcher
(con la distanza geometrica verso il descrittore pubblicato da ogni track) -> associazioni -> aggiornamento
delle memorie -> pubblicazione dei nuovi descrittori (letti solo dal frame successivo: causale).

Prodotti:
  W0.jsonl              run di riferimento senza geometria (se tracking.esegui_w0)
  PM.jsonl              run con la memoria (stesso formato, per la valutazione ufficiale)
  export_pm.jsonl       per frame: logit originali, distanze D2 per coppia detection-track, gate, associazioni,
                        nomi GT (stesso formato dell'export 794374)
  istantanee/           memoria di ogni track agli aggiornamenti validi scelti e alla fine (per le tavole)
  riepilogo.json        conteggi, tempi, esiti degli aggiornamenti, controllo PM = W0 in modalità diagnostica

Il percorso con uscita «memoria» usa senza modifiche PointMemoryPipeline (run 794374); le uscite senza fusione
(ultima vista, banco di viste) cambiano solo il descrittore pubblicato, con le regole del replay delle varianti.
"""
import json
import time
from dataclasses import asdict

import numpy as np

from .. import config as C
from ..util import use_prototype, resolve, hash_modules, bundle_dir, section_dir
from ..clouds import open_clouds

def RICHIEDE(cfg):
    t, i = cfg['tracking'], cfg['ingressi']
    out = ('ingressi',) + (() if (i.get('nuvole_blocchi') or i['nuvole_allineate']) else ('nuvole',))
    return out + (('correzione',) if t['peso'] == 'auto' else ())


RUN_DIR = {}


def correction(cfg):
    """Peso, distanza neutra e bias: termine b − w*d diretto, definito anche per w=0."""
    t = cfg['tracking']
    if t['peso'] != 'auto':
        return float(t['peso']), float(t['distanza_neutra']), 0.0
    p = json.loads((section_dir(cfg, RUN_DIR['run_dir'], 'correzione') / 'parametri_bw.json').read_text(encoding='utf-8'))
    if t.get('calibrazione', 'b_e_w') == 'solo_b':
        return 0.0, 0.0, float(p['b_solo'])
    return float(p['w']), 0.0, float(p['b'])
BANK_SPACING = 0.5      # secondi fra due viste chiave del banco (come nel replay delle varianti)


def config_part(cfg):
    return dict(video=cfg['video'], ingressi=cfg['ingressi'], memoria=cfg['memoria'], correzione=cfg['correzione'],
                parametri_memoria=C.memory_parameters(cfg), tracking=cfg['tracking'])


def code_hashes():
    return hash_modules('tracking.py', 'clouds.py', 'point_memory_pipeline.py', 'point_memory.py',
                        'frame_coordinator.py', 'geometry_matcher.py', 'tracking_evaluation.py', 'tracking_inputs.py')


def jsonable(value):
    if isinstance(value, np.ndarray):
        return [jsonable(v) for v in value.tolist()]
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, list):
        return [jsonable(v) for v in value]
    return value


def make_alternative_pipeline(base_cls, adapter_cls, d2_distance):
    """Uscite senza fusione: stesso tracker e stessa memoria, descrittore pubblicato diverso."""

    class MultiAdapter(adapter_cls):
        """Più descrittori per track; distanza = minimo (banco di viste)."""
        def score(self, frame_index, observation_keys, features, track_ids, baseline_logits):
            saved = self._tracks
            self._tracks = {}
            try:
                out = super().score(frame_index, observation_keys, features, track_ids, baseline_logits)
            finally:
                self._tracks = saved
            keys, ids = out['observation_keys'], out['track_ids']
            distances = np.full((len(keys), len(ids)), np.nan)
            for i, key in enumerate(keys):
                feature = features[key]
                if feature is None:
                    continue
                d2 = np.asarray(feature[1], float)
                for j, tid in enumerate(ids):
                    entry = self._tracks.get(tid)
                    if entry is not None:     # tutte le viste insieme: media delle differenze assolute, poi minimo
                        distances[i, j] = float(np.abs(entry['bank'] - d2).mean(axis=1).min())
                        out['evidence'][key, tid] = entry['version']
            valid = np.isfinite(distances)
            corrected = np.asarray(baseline_logits).copy()
            if (self.fusion.weight or self.fusion.bias) and valid.any():
                existing = corrected[:, 1:]
                values = existing[valid].astype(float) + self.fusion.bias + self.fusion.weight * (self.fusion.neutral_distance - distances[valid])
                if not np.isfinite(values).all():
                    raise ValueError('Nonfinite corrected logits')
                existing[valid] = values
                if not np.isfinite(corrected).all():
                    raise ValueError('Correction overflow')
            out.update(logits=corrected, distances=distances, valid=valid)
            return out

        def publish(self, frame_index, published):
            if self._pending:
                raise RuntimeError('Commit the frame before publishing track descriptors')
            if frame_index != self._last_frame:
                raise ValueError('Publish only for the frame just committed')
            for tid, (version, bank) in published.items():
                self._tracks[str(tid)] = dict(version=version, bank=np.stack([np.asarray(b, float) for b in bank]),
                                              frame=frame_index)

    class AlternativePipeline(base_cls):
        def __init__(self, tracker, video, matcher_config, memory_config, uscita):
            super().__init__(tracker, video, matcher_config, memory_config)
            self.matcher.geometry = MultiAdapter(video, self.matcher.geometry.fusion)
            self.uscita, self.last_view, self.bank, self.bank_t, self.features = uscita, {}, {}, {}, {}

        def step(self, detections, metadata, observation_keys, query_features, scene_observations):
            result = self.coordinator.step(detections, metadata, observation_keys, query_features, scene_observations)
            from copy import deepcopy
            score = deepcopy(self.matcher.last_score)
            logits = None if self.matcher.last_logits is None else self.matcher.last_logits.copy()
            published, t = {}, metadata['timestamp']
            for event in result['updates']:
                if event['status'] != 'accepted':
                    continue
                tid, key = event['track_id'], event['observation_key']
                q = query_features.get(key)
                new_key_view = False
                if q is not None:
                    self.last_view[tid] = q[1]
                    if t - self.bank_t.get(tid, -np.inf) >= BANK_SPACING:
                        self.bank.setdefault(tid, []).append(q[1]); self.bank_t[tid] = t; new_key_view = True
                memory = result['after']['geometry'][tid]['value']
                if not memory.gate():
                    continue
                version = f'{tid}@{memory.version}'
                if self.uscita == 'ultima_vista' and tid in self.last_view:
                    published[tid] = (version, [self.last_view[tid]])
                elif self.uscita == 'banco_viste' and self.bank.get(tid) and (
                        new_key_view or tid not in self.matcher.geometry._tracks):
                    published[tid] = (version, list(self.bank[tid]))
                elif self.uscita == 'banco_recente' and self.bank.get(tid) and tid in self.last_view:
                    published[tid] = (version, list(self.bank[tid]) + [self.last_view[tid]])
            self.matcher.geometry.publish(metadata['frame_idx'], published)
            result.update(matcher_score=score, original_logits=logits, published=sorted(published), unpublished={})
            return result

    return AlternativePipeline


def snapshot_arrays(memory, tid, label, frame, names_seen, max_points):
    s = memory.stream
    keep = np.arange(len(s.centers))
    if len(keep) > max_points:
        keep = np.sort(np.random.default_rng(0).choice(len(keep), max_points, replace=False))
    name = max(names_seen, key=names_seen.get) if names_seen else None
    return {f'{tid}__{label}__points': s.centers[keep].astype(np.float32),
            f'{tid}__{label}__confirmed': s.confirmed[keep].copy(),
            f'{tid}__{label}__weights': s.decayed_weights(memory.last_clock)[keep].astype(np.float32),
            f'{tid}__{label}__meta': np.array(json.dumps(dict(
                frame=frame, updates=memory.valid_updates, name=name, names=names_seen, gate=memory.gate(),
                active=int(len(s.centers)), confirmed=int(s.confirmed.sum()), saved=int(len(keep)))))}


def run_tracker(frames, factory, video, clouds, mode, cfg, export_path=None, snap_dir=None):
    from frame_coordinator import FrameCoordinator
    from geometry_matcher import GeometryConfig, GeometryMatcher
    from point_memory import PointObservation, PointMemoryConfig
    from point_memory_pipeline import PointMemoryPipeline, PointMemoryLogitAdapter, shape_feature, d2_distance
    from tracking_evaluation import export_observations
    t_cfg, m_cfg = cfg['tracking'], cfg['memoria']
    tracker = factory()
    if mode == 'disabled':
        tracker.matcher = GeometryMatcher(tracker.matcher, video, GeometryConfig('disabled', 'da_raw_points'))
        runner = FrameCoordinator(tracker)
    else:
        weight, neutral, bias = correction(cfg)
        gcfg = GeometryConfig(mode, 'da_raw_points', weight=weight, neutral_distance=neutral, bias=bias)
        mcfg = PointMemoryConfig(**C.memory_parameters(cfg))
        if m_cfg['uscita'] == 'memoria':
            runner = PointMemoryPipeline(tracker, video, gcfg, mcfg)
        else:
            cls = make_alternative_pipeline(PointMemoryPipeline, PointMemoryLogitAdapter, d2_distance)
            runner = cls(tracker, video, gcfg, mcfg, m_cfg['uscita'])
        if m_cfg['accettazione'] == 'leggera':      # stesse verifiche di ingresso e gate, senza fusione dei punti
            from ..memoria_leggera import LightUpdater
            runner.coordinator.geometry_updater = LightUpdater(mcfg)
    snap_at = set(t_cfg['aggiornamenti_istantanee'])
    names_seen, snaps = {}, {}
    rows, statuses, started = [], {}, time.perf_counter()
    last_name, with_geometry = {}, 0
    stream = open(export_path, 'x', encoding='utf-8') if export_path else None
    try:
        for n, f in enumerate(frames):
            if mode == 'disabled':
                result = runner.step(f['detections'], f['metadata'], f['keys'])
            else:
                clouds.advance(f['metadata']['frame_idx'])
                if any(k in clouds.rows and clouds.rows[k].get('identity', name) != name for k,name in zip(f['keys'],f['names'])):
                    raise SystemExit('STOP: identità delle nuvole diversa da quella del bundle')
                with_geometry += sum(k in clouds.rows for k in f['keys'])
                feats = {k: (clouds.feature(k) if k in clouds.rows else None) for k in f['keys']}
                pre_gate = set(runner.matcher.geometry._tracks)
                scene = {k: PointObservation(k, f['metadata']['frame_idx'], f['metadata']['timestamp'],
                                             clouds.points(k), bool(clouds.rows[k].get('align_valid', True)),
                                             provenance=dict(alpha_beta=clouds.rows[k].get('alpha_beta_source')))
                         for k in f['keys'] if k in clouds.rows}
                result = runner.step(f['detections'], f['metadata'], f['keys'], feats, scene)
                for e in result['updates']:
                    s = e.get('diagnostics', {}).get('reason', e['status']) if e['status'] != 'accepted' else 'accepted'
                    statuses[s] = statuses.get(s, 0) + 1
                    if e['status'] == 'accepted' and snap_dir is not None and m_cfg['accettazione'] == 'completa':
                        tid = e['track_id']
                        nm = f['names'][f['keys'].index(e['observation_key'])]
                        names_seen.setdefault(tid, {})[nm] = names_seen.get(tid, {}).get(nm, 0) + 1
                        memory = result['after']['geometry'][tid]['value']
                        if memory.valid_updates in snap_at:
                            snaps.setdefault(tid, {}).update(snapshot_arrays(
                                memory, tid, f'u{memory.valid_updates:04d}', f['metadata']['frame_idx'],
                                names_seen[tid], t_cfg['max_punti_istantanea']))
                if stream is not None:
                    score = result['matcher_score'] or {}
                    tids = score.get('track_ids', [])
                    gates = {t: int(t in pre_gate) for t in tids}
                    labels = [[None if last_name.get(t) is None else int(name == last_name[t]) for t in tids]
                              for name in f['names']]
                    stream.write(json.dumps(dict(
                        frame_index=f['metadata']['frame_idx'], timestamp=f['metadata']['timestamp'],
                        keys=f['keys'], names=f['names'], has_geometry=[k in scene for k in f['keys']],
                        track_ids=tids, track_last_name=[last_name.get(t) for t in tids],
                        track_gate=[gates[t] for t in tids],
                        original_logits=jsonable(result['original_logits']) if result['original_logits'] is not None else None,
                        distances=jsonable(score.get('distances', np.empty((0, 0)))),
                        labels_same_name=labels, assignments=result['assignments'],
                        published_after_frame=result['published'])) + '\n')
            for key, tid in result['assignments'].items():
                last_name[tid] = f['names'][f['keys'].index(key)]
            rows.append(dict(frame_index=f['metadata']['frame_idx'], assignments=result['assignments'],
                             detections=len(f['keys']),
                             evaluation_observations=export_observations(f['detections'], f['keys'], result['assignments']),
                             evaluation_timestamp=f['metadata']['timestamp'], evaluation_key_order=list(f['keys'])))
            if n % 500 == 0:
                print(json.dumps(dict(mode=mode, frame=n, of=len(frames), s=round(time.perf_counter() - started))), flush=True)
    finally:
        if stream is not None:
            stream.close()
    summary = dict(mode=mode, frames=len(rows), seconds=round(time.perf_counter() - started, 1), memory_statuses=statuses,
                   osservazioni_con_nuvola=with_geometry)
    if mode != 'disabled':
        geometry = runner.snapshot()['geometry']
        summary['tracks_with_memory'] = len(geometry)
        summary['tracks_gate_open'] = sum(e['value'].gate() for e in geometry.values())
        summary['tracks_with_published_descriptor'] = len(runner.matcher.geometry._tracks)
        if snap_dir is not None and m_cfg['accettazione'] == 'completa':
            for tid, e in geometry.items():
                m = e['value']
                if m.initialized:
                    snaps.setdefault(tid, {}).update(snapshot_arrays(m, tid, 'finale', m.last_frame,
                                                                     names_seen.get(tid, {}), t_cfg['max_punti_istantanea']))
            for tid, arrays in snaps.items():
                np.savez_compressed(snap_dir / f'snapshots_{tid}.npz', **arrays)
    return rows, summary


def esegui(cfg, run_dir, out):
    use_prototype()
    RUN_DIR['run_dir'] = run_dir
    from tracking_inputs import load_frames, whareformer_factory
    bundle = bundle_dir(cfg, run_dir)
    v = cfg['video']
    last = v['frame_finale'] if v['frame_finale'] is not None else 10 ** 12
    plan, frames = load_frames(bundle, last)
    if plan['video'] != v['id']:
        raise SystemExit(f"STOP: il bundle è del video {plan['video']}, la configurazione dice {v['id']}")
    clouds = open_clouds(cfg, run_dir)
    names = {}
    for f in frames:
        names.update(zip(f['keys'], f['names']))
    mismatch = [k for k in clouds.rows if k in names and names[k] != clouds.rows[k].get('identity', names[k])]
    if mismatch:
        raise SystemExit(f'STOP: identità diverse fra detection del bundle e nuvole: {mismatch[:5]}')
    cache = out / 'assets'; cache.mkdir()
    factory = whareformer_factory(bundle, cache, cfg['tracking']['seme'], cfg['tracking']['thread_torch'])
    mode = 'diagnostic' if cfg['tracking']['modalita'] == 'diagnostica' else 'active'
    produced, report = [], dict(video=plan['video'], fps=plan['fps'], frames=len(frames),
                                ultimo_frame=frames[-1]['metadata']['frame_idx'] if frames else None,
                                osservazioni=len(names), osservazioni_con_nuvola=sum(k in clouds.rows for k in names),
                                memoria=dict(variante=cfg['memoria']['variante'], uscita=cfg['memoria']['uscita'],
                                             parametri=C.memory_parameters(cfg)), runs=[])
    outputs = {}
    plan_runs = ([('W0', 'disabled', None, None)] if cfg['tracking']['esegui_w0'] else []) + [
        ('PM', mode, out / 'export_pm.jsonl', out / 'istantanee' if cfg['tracking']['istantanee'] else None)]
    for name, m, export, snap_dir in plan_runs:
        if snap_dir is not None:
            snap_dir.mkdir()
        rows, summary = run_tracker(frames, factory, plan['video'], clouds, m, cfg, export, snap_dir)
        with (out / f'{name}.jsonl').open('x', encoding='utf-8') as s:
            for r in rows:
                s.write(json.dumps(r) + '\n')
        produced.append(f'{name}.jsonl')
        if export is not None:
            produced.append(export.name)
        if snap_dir is not None:
            produced += [f'istantanee/{p.name}' for p in sorted(snap_dir.iterdir())]
        summary['name'] = name
        if name == 'PM':
            report['osservazioni_con_nuvola'] = summary['osservazioni_con_nuvola']
        report['runs'].append(summary)
        outputs[name] = rows
        print(json.dumps({k: summary.get(k) for k in ('name', 'mode', 'seconds', 'frames')}), flush=True)
    if 'W0' in outputs:
        differing = [a['frame_index'] for a, b in zip(outputs['W0'], outputs['PM']) if a['assignments'] != b['assignments']]
        report['pm_vs_w0'] = dict(frame_con_associazioni_diverse=len(differing), primi=differing[:20],
                                  atteso_identico=mode == 'diagnostic')
        if mode == 'diagnostic' and differing:
            raise SystemExit(f'ERRORE: la modalità diagnostica ha cambiato le associazioni in {len(differing)} frame')
    (out / 'riepilogo.json').write_text(json.dumps(report, indent=1, default=str), encoding='utf-8')
    produced.append('riepilogo.json')
    return produced
