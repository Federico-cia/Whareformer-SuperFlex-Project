"""Sezione «valutazione»: metriche ufficiali del tracking e potere discriminante della memoria geometrica.

1. IDF1 e mPCL con il valutatore originale degli autori, per W0 e per la run con memoria.
2. Evidenza d'identità della memoria (criterio di D20, definizione corretta il 28 novembre):
   per ogni detection con nuvola e almeno due track candidate con descrittore pubblicato, la track giusta
   è al 1° posto per distanza D2? Metrica principale sulla ri-identificazione: l'OGGETTO (nessuna detection
   con lo stesso nome, su qualunque track) non osservato da più di `ri_identificazione_secondi`; secondarie
   su tutte le detection e con la vecchia definizione (track abbinata assente: include i doppioni di track). Track giusta = abbinamento IDF1 nome -> track
   sulla run W0 (diagnostico, a posteriori). Intervalli al 95% per bootstrap sui tratti continui con
   geometria (pausa > 2 s = nuovo tratto). Stesse definizioni di replay_memory_variants.analyse.
"""
import json

import numpy as np

from ..util import use_prototype, resolve, hash_modules, section_dir, bundle_dir

def RICHIEDE(cfg):
    if cfg['valutazione']['sorgente'] == 'tracking':
        return ('tracking',)
    extra = ('tracking',) if cfg['sezioni']['tracking'] and cfg['tracking']['modalita'] == 'attiva' else ()
    return ('whareformer', 'memoria') + extra


def config_part(cfg):
    return dict(video=cfg['video'], valutazione=cfg['valutazione'], bundle=cfg['ingressi']['bundle'], memoria=cfg['memoria'],
                tracking=[cfg['sezioni']['tracking'], cfg['tracking']['modalita'], cfg['tracking']['peso']])


def code_hashes():
    return hash_modules('valutazione.py', 'tracking_evaluation.py', 'analyze_point_memory_export.py')


def auc(pos, neg):
    from scipy.stats import rankdata
    if not len(pos) or not len(neg):
        return None
    r = rankdata(np.concatenate([pos, neg]))
    u = r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2
    return float(1 - u / (len(pos) * len(neg)))


def identity_evidence(export_path, match, reid_seconds=2.0, n_boot=2000, seed=20261127, frame_min=None):
    frames = [json.loads(line) for line in open(export_path, encoding='utf-8')]
    pair_frames, last_assigned, last_seen, dets = set(), {}, {}, []
    for f in frames:
        t, tids = f['timestamp'], [str(x) for x in f['track_ids']]
        for i, (key, name) in enumerate(zip(f['keys'], f['names'])):
            row = f['distances'][i] if f['distances'] and i < len(f['distances']) else []
            cands = [(tid, float(row[j]), t - last_assigned[tid] if tid in last_assigned else np.inf)
                     for j, tid in enumerate(tids) if j < len(row) and row[j] is not None]
            if cands:
                pair_frames.add(f['frame_index'])
            dets.append((f['frame_index'], name, cands, t - last_seen[name] if name in last_seen else np.inf))
        for key, tid in f['assignments'].items():
            last_assigned[str(tid)] = t
        for name in f['names']:
            last_seen[name] = t
    geo_t = sorted({(f['frame_index'], f['timestamp']) for f in frames
                    if any(f['has_geometry']) or f['frame_index'] in pair_frames})
    stretch, sid, prev = {}, 0, None
    for fr, t in geo_t:
        if prev is not None and t - prev > 2.0:
            sid += 1
        stretch[fr] = sid
        prev = t
    n_stretch = sid + 1
    boot_idx = np.random.default_rng(seed).integers(0, n_stretch, size=(n_boot, n_stretch))
    hits, counts, rhits, rcounts, thits, tcounts = (np.zeros(n_stretch) for _ in range(6))
    top1, top3, chance, rchance, pos, neg, by_name, by_gap = [], [], [], [], [], [], {}, {}
    for fr, name, cands, absent in dets:
        if frame_min is not None and fr < frame_min:
            continue
        m = match.get(name)
        ids = [c[0] for c in cands]
        if m is None or m not in ids or len(cands) < 2:
            continue
        score = [c[1] for c in cands]
        i = ids.index(m)
        rank = 1 + sum(s < score[i] for s in score)
        top1.append(rank == 1); top3.append(rank <= 3); chance.append(1 / len(cands))
        hits[stretch[fr]] += rank == 1; counts[stretch[fr]] += 1
        pos.append(score[i]); neg.extend(s for j, s in enumerate(score) if j != i)
        by_name.setdefault(name, []).append(rank == 1)
        bucket = f'<={reid_seconds:g} s' if absent <= reid_seconds else ('fino a 60 s' if absent <= 60 else '>60 s')
        if absent > reid_seconds:
            rhits[stretch[fr]] += rank == 1; rcounts[stretch[fr]] += 1; rchance.append(1 / len(cands))
        if cands[i][2] > reid_seconds:
            thits[stretch[fr]] += rank == 1; tcounts[stretch[fr]] += 1
        by_gap.setdefault(bucket, []).append(rank == 1)
    boot = hits[boot_idx].sum(1) / np.maximum(counts[boot_idx].sum(1), 1)
    rboot = rhits[boot_idx].sum(1) / np.maximum(rcounts[boot_idx].sum(1), 1)
    tboot = thits[boot_idx].sum(1) / np.maximum(tcounts[boot_idx].sum(1), 1)
    q = lambda x: [float(np.quantile(x, 0.025)), float(np.quantile(x, 0.975))]
    return dict(
        etichetta='abbinamento IDF1 nome -> track sulla run W0 (diagnostico, a posteriori)',
        ricampionamento=f'bootstrap sui tratti continui con geometria (pausa > 2 s), {n_boot} estrazioni',
        tratti=n_stretch, dal_frame=frame_min,
        ri_identificazione=dict(soglia_secondi=reid_seconds, detection=int(rcounts.sum()),
                                definizione='oggetto (stesso nome, qualunque track) non osservato da più della soglia',
                                top1=float(rhits.sum() / rcounts.sum()) if rcounts.sum() else None, top1_ic95=q(rboot),
                                caso=float(np.mean(rchance)) if rchance else None),
        ri_identificazione_track_assente=dict(
            nota='vecchia definizione D20: include i doppioni di track con oggetto visibile',
            detection=int(tcounts.sum()), top1=float(thits.sum() / tcounts.sum()) if tcounts.sum() else None,
            top1_ic95=q(tboot)),
        tutte=dict(detection=len(top1), top1=float(np.mean(top1)) if top1 else None, top1_ic95=q(boot),
                   top3=float(np.mean(top3)) if top3 else None, caso=float(np.mean(chance)) if chance else None,
                   auc=auc(pos, neg)),
        per_assenza_oggetto={b: dict(n=len(x), top1=float(np.mean(x))) for b, x in sorted(by_gap.items())},
        per_oggetto={o: dict(n=len(x), top1=float(np.mean(x))) for o, x in sorted(by_name.items())})


def esegui(cfg, run_dir, out):
    use_prototype()
    from analyze_point_memory_export import idf1_match
    from tracking_evaluation import EvaluationPolicy, OriginalTrackingEvaluator, results_from_rows
    c, v = cfg['valutazione'], cfg['video']
    if c['sorgente'] == 'tracking':
        tr = section_dir(cfg, run_dir, 'tracking')
        runs = {n: tr / f'{n}.jsonl' for n in ('W0', 'PM') if (tr / f'{n}.jsonl').exists()}
        export = tr / 'export_pm.jsonl'
    else:
        runs = {'W0': section_dir(cfg, run_dir, 'whareformer') / 'W0.jsonl'}
        export = section_dir(cfg, run_dir, 'memoria') / 'export_pm.jsonl'
        tr = section_dir(cfg, run_dir, 'tracking') / 'PM.jsonl'
        if cfg['sezioni']['tracking'] and cfg['tracking']['modalita'] == 'attiva' and tr.exists():
            runs['W0 + correzione'] = tr       # effetto della correzione sulle associazioni
    plan = json.loads((bundle_dir(cfg, run_dir) / 'input_manifest.json').read_text())
    rows = {n: [json.loads(line) for line in open(p, encoding='utf-8')] for n, p in runs.items()}
    if v['frame_finale'] is not None:
        final, scope = (rows['W0'][-1]['frame_index'] if rows['W0'] else 0), 'diagnostic_prefix'
    else:
        final, scope = v['orizzonte_valutazione'], 'full_video'
    evaluator = OriginalTrackingEvaluator(bundle_dir(cfg, run_dir) / 'original_src',
                                          EvaluationPolicy(fps=plan['fps'], final_frame=final, scope=scope))
    report = dict(ambito=scope, orizzonte=final, memoria=cfg['memoria'], metriche_ufficiali={},
                  nota_metriche=('in modalità diagnostica le associazioni sono quelle di W0: IDF1/mPCL misurano il '
                                 'tracker, non la memoria; la memoria è valutata come evidenza d\'identità'))
    for n in rows:
        try:
            m = evaluator.score(results_from_rows(rows[n]))
            m.pop('pcl_rows', None)
            report['metriche_ufficiali'][n] = m
        except Exception as error:
            report['metriche_ufficiali'][n] = dict(errore=f'{type(error).__name__}: {error}')
    match = idf1_match(runs['W0'])
    args = (c['ri_identificazione_secondi'], c['bootstrap'], c['seme'])
    report['evidenza_identita'] = identity_evidence(export, match, *args)
    if c['frame_inizio_test'] is not None:
        report['evidenza_identita_test'] = identity_evidence(export, match, *args, frame_min=c['frame_inizio_test'])
    (out / 'valutazione.json').write_text(json.dumps(report, indent=1, default=str))
    fmt = lambda x: '-' if x is None else f'{100 * x:.1f}%'
    f2 = lambda x: '-' if x is None else f'{x:.2f}%'
    lines = ['# Valutazione', '', f"Memoria: uscita {cfg['memoria']['uscita']}, accettazione {cfg['memoria']['accettazione']}, "
             f"variante {cfg['memoria']['variante']}.", '', '| Run | IDF1 | mPCL |', '|---|---|---|']
    for n, m in report['metriche_ufficiali'].items():
        lines.append(f"| {n} | {m.get('errore') or f2(m.get('idf1_percent'))} | {f2(m.get('mpcl_percent'))} |")
    lines += ['', '| Parte | Misura | Detection | Track giusta al 1° posto (IC 95%) | Caso |', '|---|---|---|---|---|']
    for part, key in (('tutto', 'evidenza_identita'), (f"test (frame ≥ {c['frame_inizio_test']})", 'evidenza_identita_test')):
        e = report.get(key)
        if e is None:
            continue
        r, a = e['ri_identificazione'], e['tutte']
        lines.append(f"| {part} | **ri-identificazione** (oggetto non visto da > {r['soglia_secondi']:g} s) | {r['detection']} | "
                     f"{fmt(r['top1'])} ({fmt(r['top1_ic95'][0])}–{fmt(r['top1_ic95'][1])}) | {fmt(r.get('caso'))} |")
        lines.append(f"| {part} | tutte le detection | {a['detection']} | {fmt(a['top1'])} ({fmt(a['top1_ic95'][0])}–"
                     f"{fmt(a['top1_ic95'][1])}) | {fmt(a['caso'])} |")
    (out / 'valutazione.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines), flush=True)
    return ['valutazione.json', 'valutazione.md']
