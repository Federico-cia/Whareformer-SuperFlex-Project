"""Resoconto visivo della memoria di ogni oggetto (27 novembre 2026), come la tavola del tagliere.

Per ogni track con istantanee (replay_memory_variants_tracks.py): una tavola con una riga per variante e
una colonna per istantanea (fino a 5: aggiornamenti validi scelti fra quelli salvati, poi la finale),
vista nel piano principale della memoria della variante di riferimento, stessi assi per tutti i riquadri.
Blu scuro = punti confermati, celeste = deboli. Scrive tavole/tavola_<track>_<nome>.png e tavole/INDICE.md.

Uso: python tavole_oggetti.py --out DIR_DEL_REPLAY --variants riferimento,tau_0.95,...
"""
import argparse, json, re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

PREFERRED = ['u0050', 'u0100', 'u0200', 'u0500', 'u1200']


def columns(labels):
    upd = sorted(l for l in labels if l.startswith('u'))
    pick = [l for l in PREFERRED if l in upd]
    if len(pick) < 4:
        pick = upd[-4:]
    return pick[-4:] + (['finale'] if 'finale' in labels else [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--variants', required=True)
    a = ap.parse_args()
    variants = a.variants.split(',')
    dest = a.out / 'tavole'; dest.mkdir(exist_ok=True)
    tids = sorted({re.match(r'snapshots_riferimento_(.+)\.npz', p.name).group(1)
                   for p in a.out.glob('snapshots_riferimento_*.npz')}, key=lambda t: (len(t), t))
    index = ['# Tavole della memoria per oggetto', '',
             'Righe = varianti, colonne = istantanee (aggiornamenti validi, poi finale). Blu scuro confermati, celeste deboli. '
             'Memorie oltre 100 000 punti disegnate su un sottocampione fisso (conteggi veri nei titoli).', '',
             '| track | nome (più frequente) | aggiornamenti | finale per variante (attivi/confermati) | tavola |', '|---|---|---|---|---|']
    for tid in tids:
        try:
            Z = {v: np.load(a.out / f'snapshots_{v}_{tid}.npz') for v in variants if (a.out / f'snapshots_{v}_{tid}.npz').exists()}
            ref = Z['riferimento']
            labels = sorted({k.split('__')[1] for k in ref.files})
            cols = columns(labels)
            meta_f = json.loads(str(ref[f'{tid}__finale__meta'])) if 'finale' in labels else {}
            name = meta_f.get('name') or '?'
            p0 = ref[f'{tid}__{cols[0]}__points'].astype(float)
            c0 = p0.mean(0)
            if len(p0) >= 3:
                _, _, vt = np.linalg.svd(p0 - c0, full_matrices=False); B = vt[:2].T
            else:
                B = np.eye(3)[:, :2]
            ext = [np.abs((ref[f'{tid}__{l}__points'] - c0) @ B) for l in cols]
            lim = max(np.percentile(np.concatenate(ext), 99), 1e-6) * 1.3
            fig, axes = plt.subplots(len(Z), len(cols), figsize=(2.8 * len(cols), 2.8 * len(Z)), squeeze=False)
            finals = []
            for i, (v, z) in enumerate(Z.items()):
                for j, l in enumerate(cols):
                    ax = axes[i, j]; ax.set_xticks([]); ax.set_yticks([])
                    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect('equal')
                    k = f'{tid}__{l}__points'
                    if k not in z.files:
                        ax.set_title('-', fontsize=7)
                    else:
                        p = (z[k] - c0) @ B; c = z[f'{tid}__{l}__confirmed']; m = json.loads(str(z[f'{tid}__{l}__meta']))
                        ax.scatter(p[~c, 0], p[~c, 1], s=0.2, c='#9ecae1', rasterized=True)
                        ax.scatter(p[c, 0], p[c, 1], s=0.2, c='#08306b', rasterized=True)
                        ax.set_title(f"{l} (frame {m['frame']})\n{m.get('active', len(c))} punti, {m.get('confirmed', int(c.sum()))} conf.", fontsize=7)
                        if l == 'finale':
                            finals.append(f"{v} {m.get('active')}/{m.get('confirmed')}")
                    if j == 0:
                        ax.set_ylabel(v, fontsize=7)
            fig.suptitle(f'Track {tid} - {name}: memoria per variante ({meta_f.get("updates", "?")} aggiornamenti validi)', fontsize=10)
            plt.tight_layout()
            fn = f"tavola_{tid}_{re.sub(r'[^A-Za-z0-9]+', '_', name)}.png"
            fig.savefig(dest / fn, dpi=70); plt.close(fig)
            index.append(f"| {tid} | {name} | {meta_f.get('updates', '?')} | {'; '.join(finals)} | {fn} |")
        except Exception as e:      # one bad track must not stop the report
            index.append(f'| {tid} | errore | | {type(e).__name__}: {e} | |')
    (dest / 'INDICE.md').write_text('\n'.join(index) + '\n')
    print(f'TAVOLE_OK {len(tids)} track', flush=True)


if __name__ == '__main__':
    main()
