"""Render real, frozen bank examples; no inference, synthetic geometry or selection."""
import json
import os
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'results/final/qualitative'
sys.path.insert(0, str(ROOT / 'SuperFlex/src'))
from shape_tools.metrics import descriptors


def main():
    data = json.loads((DATA / 'cases.json').read_text(encoding='utf-8'))
    for face in ('times.ttf', 'timesbd.ttf'):
        f = Path(os.environ.get('WINDIR', '')) / 'Fonts' / face
        if f.is_file():
            font_manager.fontManager.addfont(str(f))
    plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 11, 'svg.fonttype': 'path'})
    navy, teal, orange, gray = '#0B3447', '#10A496', '#D96B4C', '#A6BBC3'
    fig = plt.figure(figsize=(14, 8.5), facecolor='white')
    fig.text(.035, .965, 'View-bank examples - geometric ranking after absence', fontsize=22, weight='bold', color=navy)
    fig.text(.035, .925, 'Real final-test observations - query and target views use original normalized FPS samples', fontsize=12)
    grid = fig.add_gridspec(2, 4, left=.035, right=.985, bottom=.12, top=.80, wspace=.12, hspace=.65,
                           width_ratios=[1, 1, 1, 1.35])
    with np.load(DATA / 'samples.npz', allow_pickle=False) as z:
        az, el = np.deg2rad([-55, 20])
        projection = np.array([[-np.sin(az), np.cos(az), 0],
                               [-np.sin(el)*np.cos(az), -np.sin(el)*np.sin(az), np.cos(el)]]).T
        projected = {key: z[key] @ projection for key in z.files}
        extent = 1.05 * max(float(np.abs(p).max()) for p in projected.values())
        for row, c in enumerate(data['cases']):
            kind = c['kind']
            query_d2 = descriptors(z[f'{kind}_query'])[0]
            for label, field in (('bank', 'bank_distances'), ('latest', 'latest_distances')):
                distance = float(np.abs(query_d2 - descriptors(z[f'{kind}_{label}'])[0]).mean())
                if abs(distance - c[field][c['target']]) > 1e-12:
                    raise ValueError('Frozen samples differ from published geometric distances')
            color = teal if kind == 'success' else orange
            y = .865 if row == 0 else .44
            fig.text(.035, y, f"{'A - Bank succeeds; latest view fails' if kind == 'success' else 'B - Bank fails'} | {c['name']} | frame {c['frame']:,} | absence {c['absence_seconds']:.2f} s", fontsize=12, weight='bold', color=color)
            for col, label in enumerate(('query', 'bank', 'latest')):
                ax = fig.add_subplot(grid[row, col])
                p = projected[f'{kind}_{label}']
                ax.scatter(*p.T, s=3, color=navy if label == 'query' else (teal if label == 'bank' else gray), alpha=.75, linewidths=0, rasterized=True)
                ax.set(xlim=(-extent, extent), ylim=(-extent, extent))
                ax.set_aspect('equal'); ax.set_axis_off()
                source = c['sample_sources'][label]
                title = {'query': 'Query', 'bank': 'Closest target-bank view', 'latest': 'Latest target view'}[label]
                if label != 'query':
                    d = c['bank_distances' if label == 'bank' else 'latest_distances'][c['target']]
                    title += f'\nD2 distance {d:.5f}'
                ax.set_title(title, fontsize=11, pad=2)
                ax.text(.5, -.05, f"frame {source['frame']:,}", transform=ax.transAxes, ha='center', fontsize=10)
            ax = fig.add_subplot(grid[row, 3])
            target = c['target']
            for j, (label, field, cc) in enumerate((('Bank', 'bank_distances', teal), ('Latest', 'latest_distances', gray))):
                distances = c[field]
                winner = min(distances, key=distances.get)
                yy = 3 - j * 2
                ax.barh([yy, yy - .65], [distances[target], distances[winner]], height=.45, color=[cc, orange if winner != target else cc])
                for dy, tid in ((0, target), (-.65, winner)):
                    name = c['name'] if tid == target else c['track_last_name'].get(tid, 'unknown')
                    ax.text(distances[tid] + .003, yy + dy, f'{name} (#{tid})', va='center', fontsize=9)
            maxv = max(c[f][t] for f in ('bank_distances', 'latest_distances') for t in (target, min(c[f], key=c[f].get)))
            ax.set_xlim(0, maxv * 1.8); ax.set_ylim(-.3, 3.6)
            ax.set_yticks([3, 2.35, 1, .35], ['Bank target', 'Bank top-1', 'Latest target', 'Latest top-1'], fontsize=9)
            ax.set_xlabel('D2 distance - lower is closer', fontsize=10)
            ax.set_title(f"Target rank: bank {c['bank_target_rank']} / latest {c['latest_target_rank']}", fontsize=11)
            ax.spines[['top', 'right', 'left']].set_visible(False); ax.tick_params(axis='y', length=0)
    fig.text(.035, .045, 'Selection: first bank-only success and first bank failure in chronological order; two illustrations, not a representative sample.', fontsize=10)
    fig.text(.035, .022, 'Diagnostic W0 tracks; target identities follow annotation names. Rotation/scale invariance does not remove partial-view ambiguity. No tracking gain is implied.', fontsize=10)
    out = ROOT / 'assets/readme/bank_qualitative'
    for ext in ('png', 'svg', 'pdf'):
        fig.savefig(out.with_suffix('.' + ext), dpi=190, facecolor='white')
        if ext == 'svg':
            target = out.with_suffix('.svg')
            text = '\n'.join(line.rstrip() for line in target.read_text(encoding='utf-8').splitlines()) + '\n'
            target.write_text(text, encoding='utf-8', newline='\n')
    plt.close(fig)
    print('Rendered qualitative PNG, SVG and PDF from frozen real samples')


if __name__ == '__main__':
    main()
