"""Valutazione di tracking e dell'evidenza geometrica; definizioni nel protocollo della pipeline.

`metriche_ufficiali`: IDF1/mPCL sul tratto dichiarato con funzioni originali verificate per hash.
`metriche_test`: IDF1 sulle osservazioni del test; mPCL con anchor e target nel test e storia
pre-test conservata. È una restrizione temporale dichiarata, non il benchmark full-video.

Il ranking geometrico usa il matching retrospettivo nome->track su W0, soltanto diagnostico.
Una detection è eleggibile con almeno due candidate valide e il target presente. La
ri-identificazione misura l'assenza dell'oggetto su qualunque track, non della sola track target.
Pareggi esatti: credito frazionario uniforme. Bootstrap sui tratti eleggibili per quella misura;
con meno di due tratti l'intervallo non è stimato. Copertura ed esclusioni sono esportate.
Le convenzioni aggiornate di pareggio/IC non sono quelle del vecchio replay storico.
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
            dets.append((f['frame_index'], key, name, cands, t - last_seen[name] if name in last_seen else np.inf))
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
    hits, counts, rhits, rcounts, thits, tcounts = (np.zeros(n_stretch) for _ in range(6))
    top1, top3, chance, rchance, pos, neg, by_name, by_gap = [], [], [], [], [], [], {}, {}
    sample, coverage = [], dict(detection=0, target_assente=0, meno_di_due_candidate=0)
    for fr, key, name, cands, absent in dets:
        if frame_min is not None and fr < frame_min:
            continue
        m = match.get(name)
        coverage['detection'] += 1
        ids = [c[0] for c in cands]
        if m is None or m not in ids:
            coverage['target_assente'] += 1
            continue
        if len(cands) < 2:
            coverage['meno_di_due_candidate'] += 1
            continue
        score = [c[1] for c in cands]
        i = ids.index(m)
        lower, tied = sum(s < score[i] for s in score), sum(s == score[i] for s in score)
        hit = 1 / tied if lower == 0 else 0.0
        hit3 = min(max(3-lower, 0), tied) / tied
        top1.append(hit); top3.append(hit3); chance.append(1 / len(cands))
        sample.append((fr, key, name, sorted(ids), m))
        hits[stretch[fr]] += hit; counts[stretch[fr]] += 1
        pos.append(score[i]); neg.extend(s for j, s in enumerate(score) if j != i)
        by_name.setdefault(name, []).append(hit)
        bucket = f'<={reid_seconds:g} s' if absent <= reid_seconds else ('fino a 60 s' if absent <= 60 else '>60 s')
        if absent > reid_seconds:
            rhits[stretch[fr]] += hit; rcounts[stretch[fr]] += 1; rchance.append(1 / len(cands))
        if cands[i][2] > reid_seconds:
            thits[stretch[fr]] += hit; tcounts[stretch[fr]] += 1
        by_gap.setdefault(bucket, []).append(hit)
    def interval(h, n):
        eligible = np.flatnonzero(n > 0)
        if len(eligible) < 2:
            return [None, None]
        idx = np.random.default_rng(seed).choice(eligible, size=(n_boot, len(eligible)))
        values = h[idx].sum(1) / n[idx].sum(1)
        return [float(np.quantile(values, q)) for q in (0.025, 0.975)]
    from ..config import digest
    return dict(
        etichetta='abbinamento IDF1 nome -> track sulla run W0 (diagnostico, a posteriori)',
        ricampionamento=f'bootstrap sui tratti eleggibili con geometria (pausa > 2 s), {n_boot} estrazioni',
        tratti=n_stretch, dal_frame=frame_min,
        copertura=dict(coverage, eleggibili=len(top1)), campione_sha256=digest(sample),
        pareggi='credito frazionario: ordinamento casuale uniforme tra distanze esattamente uguali',
        limite_ic='IC non stimato con meno di due tratti eleggibili; inferenza limitata a questo video',
        ri_identificazione=dict(soglia_secondi=reid_seconds, detection=int(rcounts.sum()),
                                definizione='oggetto (stesso nome, qualunque track) non osservato da più della soglia',
                                top1=float(rhits.sum() / rcounts.sum()) if rcounts.sum() else None, top1_ic95=interval(rhits, rcounts),
                                tratti_eleggibili=int((rcounts > 0).sum()),
                                caso=float(np.mean(rchance)) if rchance else None),
        ri_identificazione_track_assente=dict(
            nota='vecchia definizione D20: include i doppioni di track con oggetto visibile',
            detection=int(tcounts.sum()), top1=float(thits.sum() / tcounts.sum()) if tcounts.sum() else None,
            top1_ic95=interval(thits, tcounts)),
        tutte=dict(detection=len(top1), top1=float(np.mean(top1)) if top1 else None, top1_ic95=interval(hits, counts),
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
    plan = json.loads((bundle_dir(cfg, run_dir) / 'input_manifest.json').read_text(encoding='utf-8'))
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
        m = evaluator.score(results_from_rows(rows[n]))
        m.pop('pcl_rows', None)
        report['metriche_ufficiali'][n] = m
    if c['frame_inizio_test'] is not None:
        report['metriche_test'] = {}
        for n in rows:
            m = evaluator.score(results_from_rows(rows[n]), first_frame=c['frame_inizio_test'])
            m.pop('pcl_rows', None)
            report['metriche_test'][n] = m
    match = idf1_match(runs['W0'])
    args = (c['ri_identificazione_secondi'], c['bootstrap'], c['seme'])
    report['evidenza_identita'] = identity_evidence(export, match, *args)
    if c['frame_inizio_test'] is not None:
        report['evidenza_identita_test'] = identity_evidence(export, match, *args, frame_min=c['frame_inizio_test'])
    (out / 'valutazione.json').write_text(json.dumps(report, indent=1, default=str), encoding='utf-8')
    fmt = lambda x: '-' if x is None else f'{100 * x:.1f}%'
    f2 = lambda x: '-' if x is None else f'{x:.2f}%'
    lines = ['# Valutazione', '', f"Memoria: uscita {cfg['memoria']['uscita']}, accettazione {cfg['memoria']['accettazione']}, "
             f"variante {cfg['memoria']['variante']}.", '', '| Run | IDF1 | mPCL |', '|---|---|---|']
    for part, metrics in (('intero', report['metriche_ufficiali']), ('test temporale', report.get('metriche_test', {}))):
        for n, m in metrics.items():
            lines.append(f"| {n} ({part}) | {m.get('errore') or f2(m.get('idf1_percent'))} | {f2(m.get('mpcl_percent'))} |")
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
    (out / 'valutazione.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    from ..util import print_report
    print_report('\n'.join(lines))
    return ['valutazione.json', 'valutazione.md']
