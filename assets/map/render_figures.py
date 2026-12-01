"""Render two conceptual diagrams and the canonical fixed-W0 calibration losses."""
from pathlib import Path
from html import escape
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INK, BLUE, PURPLE, TEAL = '#172b44', '#174eac', '#66419c', '#086f74'


def diagram(name, height, boxes, arrows, labels=()):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="{INK}"/></marker></defs>']
    for points in arrows:
        parts.append(f'<polyline points="{points}" fill="none" stroke="{INK}" stroke-width="2.5" marker-end="url(#arrow)"/>')
    for x, y, w, h, color, fill, lines in boxes:
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{color}" fill="{fill}" stroke-width="2"/>')
        for i, line in enumerate(lines):
            yy = y + h/2 + (i-(len(lines)-1)/2)*40 + 10
            parts.append(f'<text x="{x+w/2}" y="{yy}" text-anchor="middle" fill="{INK}" font-family="Times New Roman,Times,serif" font-size="30">{escape(line)}</text>')
    for x,y,line in labels:
        parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" fill="{INK}" font-family="Times New Roman,Times,serif" font-size="26">{escape(line)}</text>')
    (HERE/f'{name}.svg').write_text(''.join(parts)+'</svg>\n',encoding='utf-8',newline='\n')


def main():
    diagram('view_bank', 850, [
        (40,30,640,110,BLUE,'#e4edfc',['Current observation','D2 descriptor q']),
        (40,225,640,295,PURPLE,'#eee7f8',['Candidate track j - earlier views']),
        (65,355,180,100,PURPLE,'white',['View 1']),
        (270,355,180,100,PURPLE,'white',['View 2']),
        (475,355,180,100,PURPLE,'white',['View 3']),
        (40,620,640,110,TEAL,'#dff0ef',['Track distance = smallest','query-to-view D2 distance'])
    ], ['360,140 360,225','155,520 155,575 360,575 360,620',
        '360,520 360,620','565,520 565,575 360,575 360,620'],
        [(360,795,'Assign first; accepted views enter at t + 1')])
    # Keep the group label above the child boxes rather than beneath them.
    p=HERE/'view_bank.svg'
    s=p.read_text(encoding='utf-8').replace('y="382.5"','y="287"')
    p.write_text(s,encoding='utf-8',newline='\n')
    diagram('matcher_integration', 950, [
        (40,30,300,150,'#87909a','#eceef0',['Whareformer','logits z']),
        (380,30,300,150,PURPLE,'#eee7f8',['View bank','distance d, mask m']),
        (40,285,640,160,TEAL,'#dff0ef',['External score correction','z′ = z + m · (b − w · d)','b,w fixed from development']),
        (40,550,640,110,'#87909a','#eceef0',['Original softmax','and assignment']),
        (40,755,640,110,TEAL,'#dff0ef',['Accepted memory update','available at t + 1'])
    ], ['190,180 190,230 360,230 360,285','530,180 530,230 360,230',
        '360,445 360,550','360,660 360,755'],
        [(360,920,'New Track and missing geometry: no direct correction')])
    source=ROOT/'results/final/raw/p01_01_finale/correzione/correzione.json'
    data=json.loads(source.read_text(encoding='utf-8'))
    plt.rcParams.update({'font.family':'Times New Roman','font.size':15,'svg.fonttype':'path'})
    fig,ax=plt.subplots(figsize=(5.2,5.8),dpi=220)
    x=[0,1.6]; width=.42
    baseline=[data[k]['base']['ce'] for k in ('addestramento','test')]
    corrected=[data[k]['b_e_w']['ce'] for k in ('addestramento','test')]
    ax.bar([v-width/2 for v in x],baseline,width,color='#377E9D',label='Baseline')
    ax.bar([v+width/2 for v in x],corrected,width,color='#10A496',label='Bias + D2')
    ax.set_xticks(x,['Development\n(n = 54,389)','Test\n(n = 30,701)'])
    ax.set_ylim(0,1.35); ax.set_yticks([0,.4,.8,1.2])
    ax.set_ylabel('Mean cross-entropy\n(lower is better)')
    ax.spines[['top','right']].set_visible(False)
    ax.legend(frameon=False,loc='upper left',fontsize=14)
    fig.subplots_adjust(left=.23,right=.97,bottom=.18,top=.96)
    for ext in ('png','svg'):
        fig.savefig(HERE/f'calibration_loss.{ext}',facecolor='white')
    plt.close(fig)
    (HERE/'sources.json').write_text(json.dumps({
        'conceptual':['view_bank','matcher_integration'],
        'calibration_source':source.relative_to(ROOT).as_posix(),
        'baseline_ce':baseline,'bias_distance_ce':corrected,
        'scope':'Fixed W0 candidates; no inference or fit recomputed.'
    },indent=2)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':
    main()
