"""Export the fixed numerical results as standalone research figures."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
s=json.loads((ROOT/'results/summary.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.facecolor':'#f5f1e8','figure.facecolor':'#f5f1e8',
                     'text.color':'#26382d','axes.labelcolor':'#26382d','xtick.color':'#536456',
                     'ytick.color':'#536456','svg.hashsalt':'clarke-audit-v1'})
fig,ax=plt.subplots(figsize=(8,4.8),layout='constrained')
methods=[('disagreement','Disagreement','#747e76','--'),('exposure','Exposure only','#3c5d49','-.'),('proposed','Disagreement × exposure','#a34225','-')]
for key,label,color,style in methods:
 rows=[c for c in s['curves'] if c['auxiliary']=='mean' and c['method']==key]
 ax.plot([r['percent'] for r in rows],[100*r['cohorts']['heldout']['system_score_mae'] for r in rows],
         label=label,color=color,linestyle=style,marker='o',markersize=4)
r=s['random'];x=[v['percent'] for v in r]
ax.fill_between(x,[100*v['mae_10th'] for v in r],[100*v['mae_90th'] for v in r],color='#aeb5a7',alpha=.28,label='Random: 10th–90th of 50 streams')
ax.axvline(5,color='#536456',lw=.8,ls=':');ax.text(5.4,ax.get_ylim()[1]*.94,'Primary budget: 5%',fontsize=9)
ax.set(xlabel='Nominal review budget (% of pairs per topic; rounded up)',ylabel='Held-out system-score MAE (nDCG points)',ylim=(0,None),xlim=(0,20))
ax.grid(axis='y',alpha=.18);ax.legend(frameon=False,fontsize=9,loc='upper right')
fig.suptitle('The simpler exposure-only audit had lower observed error',fontsize=13,fontweight='bold',x=.08,ha='left')
fig.savefig(ROOT/'figures/audit-budget.svg',metadata={'Title':'Audit budget versus held-out system-score error','Description':'Actual frozen study; 30 topics and five held-out systems. Random variation is across fixed audit streams, not a confidence interval.'});plt.close(fig)
p=s['primary'];interval=p['bootstrap_95'];fig,ax=plt.subplots(figsize=(8,2.7),layout='constrained')
low,point,high=[100*v for v in [interval['lower_95'],p['difference'],interval['upper_95']]]
ax.axvline(0,color='#536456',lw=1,ls=':');ax.errorbar(point,0,xerr=[[point-low],[high-point]],fmt='o',color='#a34225',capsize=6,lw=2)
ax.text(point,.22,f'{point:+.2f} points',ha='center',color='#a34225',fontweight='bold')
ax.text(low,-.25,f'{low:+.2f}',ha='center');ax.text(high,-.25,f'{high:+.2f}',ha='center')
ax.set(yticks=[],ylim=(-.7,.7),xlabel='Proposed − disagreement-only MAE (nDCG points; lower is better)',xlim=(-6.5,2))
ax.spines['left'].set_visible(False);ax.set_title('The 95% paired topic interval includes zero: target missed',loc='left',pad=14,fontweight='bold')
fig.savefig(ROOT/'figures/primary-interval.svg',metadata={'Title':'Primary paired confidence interval','Description':'Observed difference minus2.55 points, interval minus5.74 to plus1.08; 1000 paired whole-topic bootstrap draws.'});plt.close(fig)
print('Wrote two standalone SVG research figures from saved results.')
