import matplotlib.pyplot as plt, csv
from matplotlib.ticker import PercentFormatter
data=list(csv.DictReader(open('risk.csv')))
fig,ax=plt.subplots(1,2,figsize=(7,2.6),sharey=True,layout='constrained')
for a,s,t in zip(ax,['CA','AU'],['Canada','Australia']):
 for m,c,k in [('Hybrid','#aa5020','o'),('NoML','#005c77','s')]:
  r=[x for x in data if x['Method']==m and x['Site']==s and x['Risk']]
  a.plot([float(x['Coverage']) for x in r],[float(x['Risk']) for x in r],marker=k,color=c,label=m,ms=4 if m=='NoML' else 2.7,lw=1.2)
 a.set(title=t,xlabel='Coverage',xlim=(0,.8),xticks=[0,.2,.4,.6,.8]);a.grid(axis='y',alpha=.25)
 a.xaxis.set_major_formatter(PercentFormatter(1,0));a.yaxis.set_major_formatter(PercentFormatter(1,0))
 a.spines[['top','right']].set_visible(False)
ax[0].set_ylabel('Errors among answers');ax[0].legend(frameon=False,fontsize=8)
fig.savefig('Fig3.png',dpi=450)
