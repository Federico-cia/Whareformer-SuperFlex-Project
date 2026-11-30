"""Sezione «tavole»: resoconto visivo della memoria di ogni oggetto (istantanee salvate dal tracking).

Una tavola per track: colonne = istantanee (aggiornamenti validi, poi la finale), vista nel piano principale
della memoria, stessi assi per tutti i riquadri; blu scuro i punti confermati, celeste i deboli.
Indice in tavole/INDICE.md.
"""
import json
import re

import numpy as np

from ..util import hash_modules, section_dir

def RICHIEDE(cfg):
    return ('tracking',) if cfg['valutazione']['sorgente'] == 'tracking' else ('memoria',)
PREFERRED = ['u0050', 'u0100', 'u0200', 'u0500', 'u1200']


def config_part(cfg):
    return dict(memoria=cfg['memoria'], tavole=cfg['tavole'])


def code_hashes():
    return hash_modules('tavole.py')


def columns(labels):
    upd = sorted(l for l in labels if l.startswith('u'))
    pick = [l for l in PREFERRED if l in upd]
    if len(pick) < 4:
        pick = upd[-4:]
    return pick[-4:] + (['finale'] if 'finale' in labels else [])


def esegui(cfg, run_dir, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    src = 'tracking' if cfg['valutazione']['sorgente'] == 'tracking' else 'memoria'
    snaps = sorted((section_dir(cfg, run_dir, src) / 'istantanee').glob('snapshots_*.npz'))
    if not snaps:
        raise SystemExit('STOP: nessuna istantanea: le tavole richiedono la memoria a punti completa '
                         '(memoria.accettazione = completa, tracking.istantanee = on)')
    variant = f"{cfg['memoria']['variante']} / {cfg['memoria']['uscita']}"
    index = ['# Tavole della memoria per oggetto', '', f'Memoria: {variant}. Blu scuro confermati, celeste deboli; '
             'memorie oltre il limite disegnate su un sottocampione fisso (conteggi veri nei titoli).', '',
             '| track | nome (più frequente) | aggiornamenti | finale (attivi/confermati) | tavola |', '|---|---|---|---|---|']
    produced = []
    for path in snaps:
        tid = path.stem.split('_', 1)[1]
        try:
            z = np.load(path)
            labels = sorted({k.split('__')[1] for k in z.files})
            cols = columns(labels)
            metas = {l: json.loads(str(z[f'{tid}__{l}__meta'])) for l in cols}
            name = (metas.get('finale') or metas[cols[-1]]).get('name') or '?'
            p0 = z[f'{tid}__{cols[0]}__points'].astype(float); c0 = p0.mean(0)
            B = np.linalg.svd(p0 - c0, full_matrices=False)[2][:2].T if len(p0) >= 3 else np.eye(3)[:, :2]
            lim = max(np.percentile(np.concatenate([np.abs((z[f'{tid}__{l}__points'] - c0) @ B) for l in cols]), 99), 1e-6) * 1.3
            fig, axes = plt.subplots(1, len(cols), figsize=(2.8 * len(cols), 3.2), squeeze=False)
            for j, l in enumerate(cols):
                ax = axes[0, j]; ax.set_xticks([]); ax.set_yticks([])
                ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect('equal')
                p = (z[f'{tid}__{l}__points'] - c0) @ B; c = z[f'{tid}__{l}__confirmed']; m = metas[l]
                ax.scatter(p[~c, 0], p[~c, 1], s=0.2, c='#9ecae1', rasterized=True)
                ax.scatter(p[c, 0], p[c, 1], s=0.2, c='#08306b', rasterized=True)
                ax.set_title(f"{l} (frame {m['frame']})\n{m['active']} punti, {m['confirmed']} conf.", fontsize=7)
            fig.suptitle(f'Track {tid} - {name} ({variant})', fontsize=9)
            plt.tight_layout()
            fn = f"tavola_{tid}_{re.sub(r'[^A-Za-z0-9]+', '_', name)}.png"
            fig.savefig(out / fn, dpi=80); plt.close(fig)
            produced.append(fn)
            fin = metas.get('finale', {})
            index.append(f"| {tid} | {name} | {fin.get('updates', '?')} | {fin.get('active', '?')}/{fin.get('confirmed', '?')} | {fn} |")
        except Exception as e:
            index.append(f'| {tid} | errore | | {type(e).__name__}: {e} | |')
    (out / 'INDICE.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
    return produced + ['INDICE.md']
