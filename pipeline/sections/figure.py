"""Sezione «figure»: grafici per il poster e il report, dalla valutazione di questa run e (facoltativo) di altre
run da confrontare (figure.confronta: {etichetta: cartella della run}).

  ri_identificazione.png  track giusta al 1° posto sulla ri-identificazione (oggetto non visto da > 2 s) e su
                          tutte le detection, con IC 95% e caso; parte di test se definita (D22)
  per_assenza.png         track giusta al 1° posto per durata dell'assenza dell'oggetto
  per_oggetto.png         per oggetto (almeno 30 detection), run principale
  riepilogo_figure.json   i numeri disegnati
"""
import json

import numpy as np

from ..util import hash_modules, resolve, section_dir

RICHIEDE = ('valutazione',)
COLORS = ['#2a6f97', '#b5838d', '#6d597a', '#e09f3e', '#52796f']


def config_part(cfg):
    return dict(figure=cfg['figure'], memoria=cfg['memoria'])


def code_hashes():
    return hash_modules('figure.py')


def input_signature(cfg, run_dir):
    from ..provenance import files
    return files([resolve(p)/'valutazione/valutazione.json' for p in cfg['figure']['confronta'].values()])


def label_of(rep):
    m = rep.get('memoria') or {}
    names = dict(banco_viste='banco di viste', memoria='memoria fusa', ultima_vista='ultima vista',
                 banco_recente='banco + vista recente')
    return names.get(m.get('uscita'), m.get('uscita', '?'))


def esegui(cfg, run_dir, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    reps = {}
    own = json.loads((section_dir(cfg, run_dir, 'valutazione') / 'valutazione.json').read_text(encoding='utf-8'))
    reps[label_of(own)] = own
    for lab, path in (cfg['figure'].get('confronta') or {}).items():
        reps[lab] = json.loads((resolve(path) / 'valutazione' / 'valutazione.json').read_text(encoding='utf-8'))
    part = 'evidenza_identita_test' if cfg['valutazione']['frame_inizio_test'] is not None else 'evidenza_identita'
    if any(part not in r for r in reps.values()):
        raise SystemExit('STOP: manca la valutazione del test in una delle run da confrontare')
    signatures = [r[part].get('campione_sha256') for r in reps.values()]
    if len(reps) > 1 and (None in signatures or len(set(signatures)) != 1):
        raise SystemExit('STOP: confronti non appaiati; rivalutare sulle stesse detection e candidate')
    part_label = 'parte di test' if part.endswith('test') else 'tutto il tratto valutato'
    data = {lab: dict(reid=r[part]['ri_identificazione'], tutte=r[part]['tutte'],
                      assenza=r[part]['per_assenza_oggetto'], oggetti=r[part]['per_oggetto']) for lab, r in reps.items()}
    # 1) ri-identificazione e tutte
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, key, title in ((axes[0], 'reid', 'Ri-identificazione\n(oggetto non visto da > 2 s)'), (axes[1], 'tutte', 'Tutte le detection')):
        labs = list(data)
        pct = lambda x: np.nan if x is None else 100 * x
        vals = [pct(data[l][key]['top1']) for l in labs]
        lo = [pct(data[l][key]['top1_ic95'][0]) for l in labs]; hi = [pct(data[l][key]['top1_ic95'][1]) for l in labs]
        err = np.array([[v - a for v, a in zip(vals, lo)], [b - v for v, b in zip(vals, hi)]]).clip(0)
        ax.bar(range(len(labs)), vals, yerr=err if np.isfinite(err).any() else None,
               color=COLORS[:len(labs)], capsize=4)
        ch = data[labs[0]][key].get('caso')
        if ch:
            ax.axhline(100 * ch, color='k', ls='--', lw=1, label=f'caso {100 * ch:.1f}%'); ax.legend(fontsize=8)
        ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, fontsize=8)
        n = data[labs[0]][key]['detection']
        ax.set_title(f'{title} — n = {n}', fontsize=9); ax.set_ylabel('track giusta al 1° posto (%)'); ax.set_ylim(0, 100)
    fig.suptitle(f'Memoria geometrica come evidenza d\'identità ({part_label}, IC 95%)', fontsize=10)
    plt.tight_layout(); fig.savefig(out / 'ri_identificazione.png', dpi=150); plt.close(fig)
    # 2) per durata dell'assenza
    buckets = sorted({b for d in data.values() for b in d['assenza']}, key=lambda b: (b.startswith('>'), b.startswith('fino'), b))
    fig, ax = plt.subplots(figsize=(7, 4)); w = 0.8 / max(len(data), 1)
    for i, (lab, d) in enumerate(data.items()):
        ax.bar(np.arange(len(buckets)) + i * w, [100 * d['assenza'].get(b, {}).get('top1', 0) for b in buckets], w,
               label=lab, color=COLORS[i % len(COLORS)])
    first = next(iter(data.values()))
    ax.set_xticks(np.arange(len(buckets)) + w * (len(data) - 1) / 2)
    ax.set_xticklabels([f"{b}\n(n = {first['assenza'].get(b, {}).get('n', 0)})" for b in buckets], fontsize=8)
    ax.set_ylabel('track giusta al 1° posto (%)'); ax.set_ylim(0, 100); ax.legend(fontsize=8)
    ax.set_title("Per durata dell'assenza dell'oggetto", fontsize=10)
    plt.tight_layout(); fig.savefig(out / 'per_assenza.png', dpi=150); plt.close(fig)
    # 3) per oggetto (run principale)
    main = data[label_of(own)]['oggetti']
    objs = sorted([o for o, x in main.items() if x['n'] >= 30], key=lambda o: -main[o]['top1'])
    fig, ax = plt.subplots(figsize=(8, max(3, 0.28 * len(objs))))
    ax.barh(range(len(objs)), [100 * main[o]['top1'] for o in objs], color=COLORS[0])
    ax.set_yticks(range(len(objs))); ax.set_yticklabels([f"{o} ({main[o]['n']})" for o in objs], fontsize=8)
    ax.invert_yaxis(); ax.set_xlabel('track giusta al 1° posto (%)'); ax.set_xlim(0, 100)
    ax.set_title(f'Per oggetto — {label_of(own)} (tutte le detection)', fontsize=10)
    plt.tight_layout(); fig.savefig(out / 'per_oggetto.png', dpi=150); plt.close(fig)
    (out / 'riepilogo_figure.json').write_text(json.dumps(dict(parte=part, dati=data), indent=1, default=str), encoding='utf-8')
    return ['ri_identificazione.png', 'per_assenza.png', 'per_oggetto.png', 'riepilogo_figure.json']
