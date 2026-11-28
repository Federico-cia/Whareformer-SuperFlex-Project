"""Sezione «correzione»: calibrazione di Federico dei logit di Whareformer congelato, z' = z + m·(b − w·d).

Stimatore: contributi/federico_calibrazione_bw_20261128/reconstructed_fit_bw.py (funzioni `fit` e `ce` usate senza
modifiche: cross-entropy softmax media + L2 0,001 su b e su w riscalato con la mediana delle distanze positive di
addestramento, L-BFGS-B, w ≥ 0). Esempi costruiti dall'export della memoria definitiva (D24, fissato il 28 novembre):
  - un esempio per detection con almeno una distanza geometrica valida (track candidata con descrittore pubblicato);
  - logit = logit originali del matcher [Nuova track, track candidate...]; distanze = [nessuna, d per track] (m = 1
    dove la distanza esiste);
  - risposta giusta = la track abbinata al nome dell'oggetto (abbinamento IDF1 su W0, come nella valutazione) se è
    fra le candidate, altrimenti «Nuova track».
Matching dei target separato: solo sviluppo per il fit, solo test per la valutazione oracle.
Addestramento sui frame precedenti a correzione.frame_fine_addestramento (default: valutazione.frame_inizio_test,
D22); valutazione sui frame successivi (test): cross-entropy e accuratezza oracle per base, solo b, b + w, decisioni
cambiate. Effetto sul tracking (IDF1/mPCL): sezione «tracking» in modalità attiva con tracking.peso = auto.

Prodotti: parametri_bw.json, esempi_addestramento.jsonl, esempi_test.jsonl, correzione.json, correzione.md.
"""
import importlib.util
import json

import numpy as np

from ..util import hash_modules, section_dir, use_prototype, ROOT

ESTIMATOR = ROOT / 'contributi' / 'federico_calibrazione_bw_20261128' / 'reconstructed_fit_bw.py'


def RICHIEDE(cfg):
    return ('whareformer', 'memoria')


def config_part(cfg):
    return dict(correzione=cfg['correzione'], memoria=cfg['memoria'], test=cfg['valutazione']['frame_inizio_test'])


def code_hashes():
    out = hash_modules('correzione.py')
    from ..util import hash_file
    out[str(ESTIMATOR.relative_to(ROOT))] = hash_file(ESTIMATOR)
    return out


def estimator():
    spec = importlib.util.spec_from_file_location('federico_bw', ESTIMATOR)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def build_rows(export_path, match, frame_min=None, frame_max=None):
    rows = []
    for line in open(export_path, encoding='utf-8'):
        f = json.loads(line)
        if frame_min is not None and f['frame_index'] < frame_min:
            continue
        if frame_max is not None and f['frame_index'] >= frame_max:
            continue
        tids = [str(t) for t in f['track_ids']]
        if not tids or f['original_logits'] is None:
            continue
        for i, (key, name) in enumerate(zip(f['keys'], f['names'])):
            dist = f['distances'][i] if i < len(f['distances']) else []
            if not dist or all(d is None for d in dist):
                continue
            m = match.get(name)
            if m is None:
                continue
            logits = f['original_logits'][i]
            if len(logits) != len(tids) + 1:
                continue
            target = 1 + tids.index(m) if m in tids else 0
            rows.append(dict(frame_index=f['frame_index'], observation_key=key, name=name, logits=logits,
                             distances=[None] + list(dist), target_index=target,
                             assigned=str(f['assignments'].get(key))))
    return rows


def evaluate(F, rows, params):
    out = {}
    for name, (b, w) in params.items():
        ce, acc = F.ce(rows, b, w) if rows else (None, None)
        out[name] = dict(ce=ce, accuratezza=acc)
    if rows:
        base = [int(np.argmax(r['logits'])) for r in rows]
        b, w = params['b_e_w']
        new = []
        for r in rows:
            z = np.asarray(r['logits'], float)
            valid = np.array([d is not None for d in r['distances']])
            d = np.array([0.0 if x is None else x for x in r['distances']])
            z[valid] += b - w * d[valid]
            new.append(int(np.argmax(z)))
        changed = [k for k, (x, y) in enumerate(zip(base, new)) if x != y]
        out['decisioni_cambiate'] = dict(n=len(changed), corrette_prima=sum(base[k] == rows[k]['target_index'] for k in changed),
                                         corrette_dopo=sum(new[k] == rows[k]['target_index'] for k in changed))
    out['esempi'] = len(rows)
    out['nuova_track'] = sum(r['target_index'] == 0 for r in rows)
    return out


def esegui(cfg, run_dir, out):
    use_prototype()
    from analyze_point_memory_export import idf1_match
    c = cfg['correzione']
    split = c['frame_fine_addestramento'] or cfg['valutazione']['frame_inizio_test']
    if split is None:
        raise SystemExit('STOP: servono correzione.frame_fine_addestramento o valutazione.frame_inizio_test (D22)')
    test_start = cfg['valutazione']['frame_inizio_test']
    if test_start is None or split > test_start:
        raise SystemExit('STOP: serve un inizio test non precedente alla fine dell’addestramento')
    F = estimator()
    reference = section_dir(cfg, run_dir, 'whareformer') / 'W0.jsonl'
    export = section_dir(cfg, run_dir, 'memoria') / 'export_pm.jsonl'
    # Il matching che genera i target del fit non legge alcuna annotazione del test.
    train_match = idf1_match(reference, frame_max=split)
    test_match = idf1_match(reference, frame_min=test_start)
    train = build_rows(export, train_match, frame_max=split)
    test = build_rows(export, test_match, frame_min=test_start)
    for name, part in (('esempi_addestramento.jsonl', train), ('esempi_test.jsonl', test)):
        (out / name).write_text(''.join(json.dumps(r) + '\n' for r in part))
    if not train:
        raise SystemExit('STOP: nessun esempio di addestramento')
    b, w, scale, res = F.fit(train, reg=c['regolarizzazione'])
    bb, _, _, _ = F.fit(train, reg=c['regolarizzazione'], bias_only=True)
    params = dict(base=(0.0, 0.0), solo_b=(bb, 0.0), b_e_w=(b, w))
    report = dict(stimatore='reconstructed_fit_bw.py di Federico (ricostruito, non originale), funzioni fit/ce invariate',
                  etichette='D24 rivista: matching separato su sviluppo e test; test usato solo per valutare',
                  abbinamento_sviluppo=train_match, abbinamento_test=test_match, frame_inizio_test=test_start,
                  frame_fine_addestramento=split, b=b, w=w, b_solo=bb, mediana_distanze=scale,
                  d0=b / w if w > 0 else None, ottimizzazione=dict(successo=bool(res.success), messaggio=str(res.message)),
                  addestramento=evaluate(F, train, params), test=evaluate(F, test, params))
    (out / 'parametri_bw.json').write_text(json.dumps(dict(b=b, w=w, d0=report['d0'], b_solo=bb, mediana_distanze=scale,
                                                           frame_fine_addestramento=split), indent=1))
    (out / 'correzione.json').write_text(json.dumps(report, indent=1, default=str))
    fmt = lambda x: '-' if x is None else f'{x:.4f}'
    lines = ['# Correzione di Federico (b, w)', '', f"b = {b:.6f}, w = {w:.6f} (solo b: {bb:.6f}); addestramento fino al "
             f"frame {split}.", '', '| Parte | Esempi (Nuova track) | CE base | CE solo b | CE b+w | Acc. base | Acc. b+w | '
             'Decisioni cambiate (giuste prima → dopo) |', '|---|---|---|---|---|---|---|---|']
    for part in ('addestramento', 'test'):
        e = report[part]
        ch = e.get('decisioni_cambiate', {})
        lines.append(f"| {part} | {e['esempi']} ({e['nuova_track']}) | {fmt(e['base']['ce'])} | {fmt(e['solo_b']['ce'])} | "
                     f"{fmt(e['b_e_w']['ce'])} | {fmt(e['base']['accuratezza'])} | {fmt(e['b_e_w']['accuratezza'])} | "
                     f"{ch.get('n', '-')} ({ch.get('corrette_prima', '-')} → {ch.get('corrette_dopo', '-')}) |")
    (out / 'correzione.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines), flush=True)
    return ['parametri_bw.json', 'esempi_addestramento.jsonl', 'esempi_test.jsonl', 'correzione.json', 'correzione.md']
