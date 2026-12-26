import matplotlib.pyplot as plt
from replay import *
from check import select
for fig in [1,2]:
 f,ax=plt.subplots(figsize=(7,2.85))
 if fig==1:
  e=load('extraction')
  for j,(k,c,title) in enumerate(zip(['values_changed','scores_changed','changed'],['#1a4860','#118379','#c96131'],['Candidate set','Score map','Final output'])):
   bars=ax.bar([i+.23*(j-1) for i in [0,1]],[sum(int(x[k]) for x in e if x['mode']==m) for m in ['default','raw']],.22,color=c,label=title);ax.bar_label(bars,padding=2,fontsize=12)
  ax.set_xticks([0,1],['Default vs layout','Raw vs layout']);ax.set_ylim(0,2.95);ax.set_yticks([0,1,2]);ax.legend(ncol=3,loc='upper center',frameon=False)
 else:
  xs=[0,.25,.5,.75,1,1.5,2,3,4]
  for site,c,m in [('CA','#1a4860','o'),('AU','#c96131','s')]:
   ys=[sum(select([v for v in V if v['ID']==x['ID']],k,.18)!=x['NoML'] for x in D.values() if x['Site']==site) for k in xs]
   ax.plot(xs,ys,marker=m,color=c,label=site,linewidth=1.6)
  ax.set_xticks(xs);ax.set_yticks(range(8));ax.set_xlabel('Multiplier on the learned adjustment');ax.legend(frameon=False)
 ax.set_ylabel('Documents changed');ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);f.tight_layout();f.savefig('Figure%d.png'%fig,dpi=240)
