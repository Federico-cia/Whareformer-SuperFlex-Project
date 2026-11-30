"""Render README figures from frozen summaries, without inference or simulation.

From the repository root: python assets/readme/genera_figure.py
Requires NumPy and Matplotlib. PNG and SVG versions use identical data.
"""
from pathlib import Path
import os
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.ticker import PercentFormatter

OUT=Path(__file__).resolve().parent
DATA=OUT.parents[1]/'results/readme_20261130'
D=json.loads((DATA/'dati_figure.json').read_text(encoding='utf8'))
FINAL=OUT.parents[1]/'results/final/raw'
def evaluation(run):
    return json.loads((FINAL/run/'valutazione/valutazione.json').read_text(encoding='utf8'))
bank=evaluation('p01_01_finale')
last=evaluation('p01_01_finale_ultima_vista')
recent=evaluation('p01_01_finale_banco_recente')
bias=evaluation('p01_01_finale_solo_b2')
D['ranking_test']=[]
for label,item in [('View bank',bank),('Latest view',last),('Bank + latest view',recent)]:
    e=item['evidenza_identita_test'];r=e['ri_identificazione']
    assert e['campione_sha256']==bank['evidenza_identita_test']['campione_sha256']
    D['ranking_test'].append(dict(memoria=label,top1_percent=100*r['top1'],
        ic95_basso_percent=100*r['top1_ic95'][0],ic95_alto_percent=100*r['top1_ic95'][1],caso_percent=100*r['caso']))
D['tracking_test']=[]
for label,item,key in [('W0',bank,'W0'),('Bias only',bias,'W0 + correzione'),('Bias + D2',bank,'W0 + correzione')]:
    m=item['metriche_test'][key]
    D['tracking_test'].append(dict(metodo=label,idf1_percent=m['idf1_percent'],mpcl_percent=m['mpcl_percent']))
D['per_oggetto_test']=[dict(oggetto=name,n=row['n'],top1_percent=100*row['top1'])
    for name,row in bank['evidenza_identita_test']['per_oggetto'].items()]

LABELS={'Banco di viste':'View bank','Ultima vista':'Latest view','Banco + recente':'Bank + latest view','Memoria fusa':'Fused memory'}
def translate_labels(value):
    if isinstance(value,dict):return {k:translate_labels(v) for k,v in value.items()}
    if isinstance(value,list):return [translate_labels(v) for v in value]
    return LABELS.get(value,value) if isinstance(value,str) else value
D=translate_labels(D)
NAVY='#0B3447'; TEAL='#10A496'; BLUE='#377E9D'; ORANGE='#D96B4C'; GRAY='#A6BBC3'; LIGHT='#CADEE8'
for name in ['times.ttf','timesbd.ttf','timesi.ttf','timesbi.ttf']:
    font_path=Path(os.environ.get('WINDIR',''))/'Fonts'/name
    if font_path.exists():font_manager.fontManager.addfont(str(font_path))
plt.rcParams.update({'font.family':'Times New Roman','font.size':11,'text.color':'#000000',
    'axes.labelcolor':'#000000','xtick.color':'#315F70','ytick.color':'#000000',
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.edgecolor':'#D8E4E7','svg.fonttype':'path','savefig.facecolor':'white'})
def save(fig,name):
    fig.patch.set_edgecolor('#000000');fig.patch.set_linewidth(.7)
    for ext in ['png','svg']:
        target=OUT/f'{name}.{ext}'
        fig.savefig(target,dpi=180,facecolor='white')
        if ext=='svg':
            target.write_text('\n'.join(line.rstrip() for line in target.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8',newline='\n')
    plt.close(fig)
def header(fig,kicker,title,subtitle):
    fig.text(.055,.96,kicker,fontsize=10,color='#953734',weight='bold',va='top')
    fig.text(.055,.895,title,fontsize=23,color='#000000',weight='bold',va='top')
    fig.text(.055,.815,subtitle,fontsize=11,color='#315F70',va='top')
def grid(ax):
    ax.grid(axis='x',color='#EAF0F2',lw=.8);ax.set_axisbelow(True)
    ax.tick_params(axis='both',length=0,pad=8)

# Confronto finale: intervalli originali, nessuna stima aggiuntiva.
fig,ax=plt.subplots(figsize=(11.5,5.1));fig.subplots_adjust(left=.23,right=.88,top=.67,bottom=.23)
header(fig,'Temporal test - geometric ranking','Geometric ranking after object absence',
       'Object absent > 2 s - 99 eligible detections - 31 stretches')
rows=D['ranking_test'];colors=[TEAL,GRAY,BLUE]
for i,(r,c) in enumerate(zip(rows,colors)):
    y=2-i;v=r['top1_percent'];lo=r['ic95_basso_percent'];hi=r['ic95_alto_percent']
    ax.barh(y,v,height=.48,color=c)
    ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='none',ecolor=NAVY,capsize=5,lw=1.6)
    ax.text(hi+2,y,f'{v:.1f}%',va='center',fontsize=13,weight='bold',color='#547380' if c==GRAY else c)
ax.set_yticks([2,1,0],[r['memoria'] for r in rows]);ax.set_xlim(0,70);ax.set_xticks([0,20,40,60])
ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0));grid(ax)
chance=rows[0]['caso_percent'];ax.axvline(chance,color=ORANGE,ls='--',lw=1.3)
ax.set_xlabel('Target track ranked first (%) - higher is better',labelpad=12)
fig.text(.055,.08,'95% CIs: 2,000 stretch-level bootstrap samples. Uniform-candidate chance: 2.6%.',fontsize=10,color='#315F70')
fig.text(.055,.035,'Identical detection/candidate/target sets. No paired interval for the difference.',fontsize=10,color='#315F70')
save(fig,'ranking_test')

fig,axes=plt.subplots(1,2,figsize=(11.5,5.4));fig.subplots_adjust(left=.07,right=.97,top=.68,bottom=.26,wspace=.24)
header(fig,'Temporal test - active tracking','Effect of the fitted score correction',
       'Frames 52,741–87,915 - 38,015 observations')
rows=D['tracking_test'];cols=[NAVY,GRAY,ORANGE]
for ax,key,title in zip(axes,['idf1_percent','mpcl_percent'],['IDF1','mPCL']):
    vals=[r[key] for r in rows];bars=ax.bar(range(3),vals,color=cols,width=.56)
    for i,v in enumerate(vals):ax.text(i,v+2,f'{v:.2f}%',ha='center',weight='bold',fontsize=12)
    ax.set_ylim(0,100);ax.set_xticks(range(3),['W0','Bias only','Bias + D2']);ax.set_title(title,loc='left',weight='bold',pad=14)
    ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0));ax.grid(axis='y',color='#EAF0F2');ax.set_axisbelow(True);ax.tick_params(length=0)
fig.text(.055,.10,'Higher is better. Bias + D2 vs W0: −4.44 percentage points IDF1; −0.63 points mPCL.',fontsize=10,color='#315F70')
fig.text(.055,.045,'Bias-only is fitted separately. This comparison does not fix b. Tracking CIs are unavailable.',fontsize=10,color='#315F70')
save(fig,'tracking_test')

fig,ax=plt.subplots(figsize=(11.5,5.1));fig.subplots_adjust(left=.23,right=.88,top=.67,bottom=.23)
header(fig,'Development - memory selection','Comparison of memory representations',
       '89 eligible returns - extended development sample - held-out test excluded')
for i,r in enumerate(D['sviluppo_30pct_corretto']):
    y=2-i;v=r['top1_percent'];lo,hi=r['ic95'];c=[ORANGE,GRAY,TEAL][i]
    ax.barh(y,v,color=c,height=.48);ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='none',ecolor=NAVY,capsize=5,lw=1.6)
    ax.text(hi+2,y,f'{v:.1f}%',va='center',weight='bold',color='#547380' if c==GRAY else c,fontsize=13)
ax.set_yticks([2,1,0],[r['memoria'] for r in D['sviluppo_30pct_corretto']]);ax.set_xlim(0,65);ax.set_xticks([0,20,40,60]);grid(ax)
ax.axvline(6.6,color=ORANGE,ls='--',lw=1.3);ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
ax.set_xlabel('Target track ranked first (%) - object absent > 2 s',labelpad=12)
fig.text(.055,.08,'Object absence replaces track absence; the definition was corrected after development inspection.',fontsize=10,color='#315F70')
fig.text(.055,.035,'Historical CIs resample cases. Uniform-candidate chance: 6.6%. Runs 796397 / 796939.',fontsize=10,color='#315F70')
save(fig,'scelta_memoria_sviluppo')

fig,ax=plt.subplots(figsize=(11.5,8.2));fig.subplots_adjust(left=.30,right=.90,top=.78,bottom=.20)
header(fig,'Temporal test - exploratory analysis','Geometric ranking by annotation name',
       'View bank - all 30,519 eligible detections - original benchmark names')
rows=sorted(D['per_oggetto_test'],key=lambda r:r['top1_percent'],reverse=True)
y=np.arange(len(rows));vals=[r['top1_percent'] for r in rows]
ax.barh(y,vals,color=[TEAL if v>=46.48 else LIGHT for v in vals],height=.64)
ax.set_yticks(y,[r['oggetto'] for r in rows],fontsize=9.2);ax.invert_yaxis();ax.set_xlim(0,115);ax.set_xticks([0,25,50,75,100]);grid(ax)
for i,r in enumerate(rows):
    val=f"{r['top1_percent']:.1f}"; count=f"{r['n']:,}"
    ax.text(r['top1_percent']+1,i,f'{val}% - n={count}',va='center',fontsize=8.4)
ax.axvline(46.4825,color=ORANGE,ls='--',lw=1.3);ax.set_xlabel('Target track ranked first (%)',labelpad=10)
fig.text(.055,.065,'Detection-weighted mean: 46.48%. Equal-name mean: 27.85% across 22 names (exploratory; no CI).',fontsize=10,color='#315F70')
fig.text(.055,.025,'Includes recent observations and returns. Between-name differences do not identify error causes.',fontsize=10,color='#315F70')
save(fig,'risultati_per_oggetto')

# Piccolo derivato scientifico: tutti i punti dei quattro snapshot dichiarati.
snap=DATA/'fonti/tagliere_istantanee.npz'
if snap.exists():
    z=np.load(snap,allow_pickle=False);center=z['center'];basis=z['basis']
    variants=['riferimento','tau_0.95','frame_oggetto_y60','frame_oggetto_y180']
    labels=['Fused reference','Global-search threshold τ = 0.95','Object-frame clock y = 60','Object-frame clock y = 180']
    pts=[(z[v+'_points']-center)@basis for v in variants];allp=np.concatenate(pts);mid=(allp.min(0)+allp.max(0))/2;half=max(np.ptp(allp,axis=0))*.55
    fig,axes=plt.subplots(1,4,figsize=(13.5,4.8));fig.subplots_adjust(left=.035,right=.985,top=.64,bottom=.19,wspace=.12)
    header(fig,'Development - reconstruction diagnostic','Fused point memories of the same object',
           'Chopping board - frame 4,894 - update 1,200 - identical W0 associations (run 795639)')
    for ax,p,v,label in zip(axes,pts,variants,labels):
        mask=z[v+'_confirmed'].astype(bool)
        for m,c in [(~mask,LIGHT),(mask,BLUE)]:ax.scatter(p[m,0],p[m,1],s=.55,c=c,linewidths=0,rasterized=True)
        ax.set_xlim(mid[0]-half,mid[0]+half);ax.set_ylim(mid[1]-half,mid[1]+half);ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([])
        ax.set_title(label,fontsize=10,pad=10);ax.set_xlabel(f'{len(p):,} points - {mask.sum():,} confirmed',fontsize=9)
        for s in ax.spines.values():s.set_visible(True);s.set_edgecolor('#D8E4E7')
    fig.text(.055,.075,'Dark blue: confirmed; light blue: tentative. Common PCA projection and scale; all saved points shown.',fontsize=10,color='#315F70')
    fig.text(.055,.025,'Forgetting changes the retained surface. These snapshots are not a ground-truth 3D accuracy assessment.',fontsize=10,color='#315F70')
    save(fig,'fusione_tagliere')
print('Figure scientifiche generate da fonti congelate (PNG + SVG).')
