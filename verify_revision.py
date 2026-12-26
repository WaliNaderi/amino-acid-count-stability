from pathlib import Path
import csv,math
from scipy.stats import binomtest
E=Path('ESM')
def read(f):return list(csv.DictReader((E/(f+'.csv')).open(encoding='utf-8-sig')))
candidates=read('scores')
A=read('joined')
assert len(A)==106 and len(set(x['Family'] for x in A))==79
R=[]
for site,n in [('CA',63),('AU',43)]:
 D=[x for x in A if x['Site']==site];assert len(D)==n
 for m in ['Hybrid','V3','SVM','LR','Sole']:
  a=[x['NoML']==x['Target'] for x in D]
  b=[(x[m] if m!='Sole' else '' if int(x['K'])!=1 else next(y['Value'] for y in candidates if y['ID']==x['ID']))==x['Target'] for x in D]
  w=sum(i and not j for i,j in zip(a,b));l=sum(j and not i for i,j in zip(a,b))
  R.append([site,m,w,l,100*(w-l)/n,binomtest(w,w+l).pvalue if w+l else 1])
 for row in read('metrics'):
  if row['site']!=site:continue
  m=row['method'];k=sum(bool(x[m]) and x[m]==x['Target'] for x in D)
  assert int(row['matches'])==sum(x[m]==x['Target'] for x in D)
  assert math.isclose(float(row['F1']),200*k/sum(bool(x[m])+bool(x['Target']) for x in D))
v=0
for i,r in enumerate(sorted(R,key=lambda r:r[-1])):
 v=max(v,min(1,(len(R)-i)*r[-1]));r.append(v)
with open('Contrasts.csv','w') as f:
 w=csv.writer(f);w.writerow(['site','method','wins','losses','delta_pp','p','Holm']);w.writerows(R)
print('Verified 14 metric rows and computed ten paired comparisons.')
