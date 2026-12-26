from replay import *
from math import tanh
from collections import Counter
def select(g,scale,gap):
 a=sorted([(round(float(x['RuleScore'])+scale*(.5*tanh(float(x['LR_margin']))+.5*tanh(2*float(x['SVM_margin']))),6),x['Value']) for x in g],reverse=True)
 return a[0][1] if a and a[0][0]>0 and (len(a)==1 or a[0][0]-a[1][0]>gap) else ''
assert len(D)==106 and len(V)==len({(x['ID'],x['Value']) for x in V})==151
assert len(set(x['Family'] for x in D.values()))==79
for site in ['CA','AU']:
 b=[x for x in D.values() if x['Site']==site];groups=[]
 for x in b:
  g=[r for r in V if r['ID']==x['ID']];groups.append(g)
  assert len(g)==int(x['K'])
  for r in g:
   assert round(float(r['RuleScore'])+(.5*tanh(float(r['LR_margin']))+.5*tanh(2*float(r['SVM_margin']))),6)==float(r['HybridScore'])
  for k,key in enumerate(['NoML','Hybrid']):assert select(g,k,.18)==x[key]
 print(site,len(b),sum(map(len,groups)),Counter(map(len,groups)))
 print(Counter(r['Role'] for g in groups for r in g))
 for key in ['NoML','Hybrid','NoVeto','NoBoost','NoGap','Sole']:
  print(key,sum(bool(x[key]) for x in b),Counter(('add' if not x['NoML'] else 'drop' if not x[key] else 'swap') for x in b if x[key]!=x['NoML']))
 for k in [0,.25,.5,.75,1,1.5,2,3,4]:
  ans=[select(g,k,.18) for g in groups]
  print(k,sum(map(bool,ans)),sum(x['NoML']!=a for x,a in zip(b,ans)))
 for gap in [0,.1,.18,.3,.5,1]:
  print('gap',gap,*[sum(bool(select(g,k,gap)) for g in groups) for k in [0,1]])
E=load('extraction')
assert len(E)==189
for m in ['layout','default','raw']:
 b=[x for x in E if x['mode']==m];assert len(b)==63
 print(m,*[sum(int(x[k]) for x in b) for k in ['match','K','values_changed','scores_changed','changed']],sum(bool(x['answer']) for x in b))
 for x in b:
  if x['changed']=='1':print(x['ID'],x['archived'],'->',x['answer'],x['scores'])
assert len(load('decisions'))==106 and len(set(x['Family'] for x in D.values() if x['Site']=='CA'))==63 and len(set(x['Family'] for x in D.values() if x['Site']=='AU'))==43
for x in D.values():
 g=[v for v in V if v['ID']==x['ID']]
 assert x['Sole']==(g[0]['Value'] if len(g)==1 else '')
 assert x['NoGap']==select(g,0,0)
for x in E:
 if x['mode']=='layout':assert x['match']=='1' and x['scores_changed']==x['changed']=='0'
