import csv,os,itertools,collections,math
from pathlib import Path
from scipy.stats import binomtest
import matplotlib.pyplot as plt
os.chdir(Path(__file__).parent)
def read(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
def save(f,l):
 with open(f+'.csv','w',encoding='utf-8-sig',newline='') as h:
  w=csv.writer(h);w.writerows(l)
D=read('joined');V=read('scores');names=list(D[0])[5:]
assert len(names)==7 and len(D)==len(set(x['ID'] for x in D))==106 and len(V)==151
M=[['site','method','matches','N','pct','lower','upper','precision','recall','F1','coverage','abstain_pct','answers','exact','blank_matches']]
T=[['site','method','positive_matches','positive_targets','extra_numbers','reference_blanks','total_matches','N']]
C=[['site','method','TP','FP','FN','TN']]
P=[['site','first','second','different','N','percent']]
U=[['ID','distinct_outputs','unanimous','unanimous_mismatch']]
R=[['site','method','cut','answers','coverage','risk']]
for x in D:
 vals=set(x[k] for k in names);U.append([x['ID'],len(vals),int(len(vals)==1),int(len(vals)==1 and x['Target'] not in vals)])
 g=[v for v in V if v['ID']==x['ID']];assert len(g)==int(x['K'])
 for m,field in zip(names[:-1],['RuleScore','HybridScore','Priority','SVM_margin','LR_margin','Sci']):
  a=sorted([(float(v[field]),v['Value']) for v in g],reverse=True)
  x[m+'Score']=a[0][0] if a else 0
  z=a[0][1] if a and a[0][0]>0 and (len(a)==1 or a[0][0]-a[1][0]>(.18 if m in names[:2] else 0)) else ''
  if m not in ('LR','SVM'):assert z==x[m],(x['ID'],m)
 q=[v['Value'] for v in g if v['Qwen']=='YES'];assert (q[0] if len(q)==1 else '')==x['Qwen']
for f in ['interval','risk','matrix']:
 fig,axes=plt.subplots(1,2,figsize=(11,5.25 if f=='matrix' else 4.7),layout='constrained')
 for ax,site in zip(axes,['CA','AU']):
  b=[x for x in D if x['Site']==site];n=len(b);a=[x for x in b if int(x['K'])>1];t=sum(bool(x['Target']) for x in b);v=sum(bool(x['Target']) for x in a)
  ax.set_title(site+'    n = '+str(n))
  if f=='matrix':
   mm=[[sum(x[i]!=x[j] for x in b) for i in names] for j in names]
   ax.imshow([[100*y/n for y in row] for row in mm],vmin=0,vmax=53,cmap='Blues');ax.set_yticks(range(7),names);ax.set_xticks(range(7),names,rotation=35,ha='right')
   for i,j in itertools.product(range(7),repeat=2):
    k=mm[i][j];ax.text(j,i,str(k)+'\n%.1f%%'%(100*k/n),ha='center',va='center',fontsize=10.4,color='white' if k/n>.27 else '#132b44')
    if i<j:P.append([site,names[i],names[j],k,n,100*k/n])
   continue
  for j,m in enumerate(names):
   k=sum(x[m]==x['Target'] for x in b);h=sum(bool(x[m]) for x in b);tp=sum(bool(x[m]) and x[m]==x['Target'] for x in b)
   if f=='interval':
    lo,hi=binomtest(k,n).proportion_ci();M.append([site,m,k,n,100*k/n,100*lo,100*hi,100*tp/h,100*tp/t,200*tp/(h+t),100*h/n,100*(n-h)/n,h,tp,k-tp])
    T.append([site,m,sum(bool(x[m]) and x[m]==x['Target'] for x in a),v,sum(bool(x[m]) and not x['Target'] for x in a),len(a)-v,sum(x[m]==x['Target'] for x in a),len(a)])
    ax.plot([lo*100,hi*100],[6-j]*2,color='#336881');ax.scatter(k*100/n,6-j,c='#a83817',marker='o' if j<5 else 'D',zorder=4)
   elif m!='Qwen':
    pts=[]
    for cut in sorted({0}|{x[m+'Score'] for x in b if x[m]}):
     g=[x for x in b if x[m] and x[m+'Score']>cut]
     if g:
      risk=sum(x[m]!=x['Target'] for x in g)/len(g);pts.append([100*len(g)/n,100*risk]);R.append([site,m,cut,len(g),len(g)/n,risk])
    ax.plot(*zip(*pts),label=m,marker='o^sDvx'[j],markersize=4,linewidth=1.1,linestyle=['-','--',':','-.','--','-'][j])
  if f=='interval':
   ax.set_yticks(range(7),names[::-1]);ax.set_xlim(50,101);ax.set_xlabel('Exact agreement (%)');ax.grid(axis='x',alpha=.15)
  else:
   ax.set_ylim(-1,62);ax.set_xlim(0,80);ax.set_xlabel('Coverage (%)');ax.set_ylabel('Numeric disagreement (%)');ax.legend(fontsize=8,ncol=2);ax.grid(alpha=.2)
 fig.savefig(f+'.png',dpi=300)
for site in ['CA','AU']:
 for m in ['RuleScore','HybridScore','Priority','SVM_margin','LR_margin','Sci','Qwen']:
  c=collections.Counter()
  for v in V:
   if v['Site']!=site:continue
   gold=next(x['Target'] for x in D if x['ID']==v['ID'])==v['Value']
   c[gold,v[m]=='YES' if m=='Qwen' else float(v[m])>0]+=1
  C.append([site,m,c[1,1],c[0,1],c[1,0],c[0,0]])
for f,x in zip(['metrics','multi','candidate','pairs','consensus','risk'],[M,T,C,P,U,R]):save(f,x)
