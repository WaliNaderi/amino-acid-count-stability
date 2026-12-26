"""Sayed Wali Naderi | see README.txt.
Run with Python 3.12 from any working directory. No third-party packages."""
from pathlib import Path
from math import comb
import csv
D=Path(__file__).resolve().parent
rows=list(csv.DictReader((D/'decisions.csv').open(encoding='utf-8-sig')))
assert len(rows)==len(set(x['ID'] for x in rows))==106
sets={c:{x['Family'] for x in rows if x['Site']==c} for c in ('CA','AU')}
shared=sets['CA'] & sets['AU']
assert len(shared)==27 and len(set.union(*sets.values()))==79
for c in sets:
 b=[x for x in rows if x['Site']==c]
 assert len(b)==len(sets[c])
 print(c,'method, N, correct, numeric TP, proposed, targets, F1, changed, wins, losses, p')
 for m in ['NoML','Hybrid','V3','SVM','LR','NoVeto','NoBoost','NoGap','Sole']:
  k=sum(x[m]==x['Target'] and bool(x[m]) for x in b)
  ok=sum(x[m]==x['Target'] for x in b)
  t=sum(bool(x['Target']) for x in b)
  u=sum(bool(x[m]) for x in b)
  w=sum(x['NoML']==x['Target']!=x[m] for x in b)
  l=sum(x['NoML']!=x['Target']==x[m] for x in b)
  p=min(1,2*sum(comb(w+l,i) for i in range(min(w,l)+1))/2**(w+l))
  print(m,len(b),ok,k,u,t,round(2*k/(u+t),5),sum(x[m]!=x['NoML'] for x in b),w,l,round(p,5))
 print('Subset, N, targets, NoML agreements, Hybrid agreements')
 for name,sub in [('shared',[x for x in b if x['Family'] in shared]),('panel only',[x for x in b if x['Family'] not in shared]),('no matched target in query',[x for x in b if x['NumericQuery']=='False']),('original access filter (16 Dec)',[x for x in b if x['Access']!='older index'])]+[(str(i),[x for x in b if int(x['K'])==i]) for i in range(4)]:
  print(name,len(sub),sum(bool(x['Target']) for x in sub),*[sum(x[m]==x['Target'] for x in sub) for m in ['NoML','Hybrid']])
 print('NoML errors',[x['ID'] for x in b if x['Target']!=x['NoML']])
 print('NoML vs Hybrid',[x['ID'] for x in b if x['Hybrid']!=x['NoML']])
 if c=='AU':
  assert not any(x['Hybrid']==x['Target']!=x['NoML'] for x in b)
  print('Conservative p and lower bound',.95**len(b),.025**(1/len(b))-1)
from math import tanh
values=list(csv.DictReader((D/'candidates.csv').open()))
assert len(values)==151
for x in rows:
 vs=[v for v in values if v['ID']==x['ID']]
 assert len(vs)==int(x['K'])
 for v in vs:
  s=float(v['RuleScore'])+.5*tanh(float(v['LR_margin']))+.5*tanh(2*float(v['SVM_margin']))
  assert round(s,6)==float(v['HybridScore'])
 for model,field in [('NoML','RuleScore'),('Hybrid','HybridScore')]:
  order=sorted([(float(v[field]),v['Value']) for v in vs],reverse=True)
  pred=order[0][1] if order and order[0][0]>0 and (len(order)==1 or order[0][0]-order[1][0]>.18) else ''
  assert pred==x[model],x['ID']
print('151 candidate scores and both selection decisions checked for all 106 documents.')

A={r['ID']:r for r in csv.DictReader((D/'AU_Verification.csv').open())}
for r in rows:
 if r['Site']=='AU':assert r['StudyHash']==A[r['ID']]['StudyTextSHA256']
for ca in csv.DictReader((D/'CA_Verification.csv').open()):
 assert ca['StudyFileHash']==ca['AuditFileHash'] and ca['StudyTextHash']==ca['AuditTextHash']
b=[r for r in rows if r['Site']=='AU' and A[r['ID']]['Match']=='True']
assert len(b)==38
print('17 Dec matched texts, archived readings, N, targets, NoML, Hybrid',len(b),sum(bool(r['Target']) for r in b),*[sum(r[m]==r['Target'] for r in b) for m in ['NoML','Hybrid']])
