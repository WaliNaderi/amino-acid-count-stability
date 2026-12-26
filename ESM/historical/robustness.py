"""Exploratory analyses only. Run in the extracted folder with Python 3.12."""
from pathlib import Path
from math import sqrt,tanh
from statistics import NormalDist
import csv,collections
P=Path(__file__).resolve().parent
def read(f):return list(csv.DictReader((P/f).open(encoding='utf-8-sig')))
def save(f,header,rows):
 with (P/f).open('w',newline='') as o:
  w=csv.writer(o);w.writerow(header.split());w.writerows(rows)
D=read('decisions.csv');C=read('candidates.csv')
def score_interval(w,l,n):
 # Invert the score statistic for delta=p10-p01. Profile s=p10+p01 on [abs(delta),1].
 z=NormalDist().inv_cdf(.975);b=w-l;m=w+l
 def accept(d):
  a=m+b*d
  s=min(1,max(abs(d),(a+sqrt(max(0,a*a-4*n*(b*d-(n-m)*d*d))))/(2*n)))
  return n*(b/n-d)**2<=z*z*(s-d*d)
 def end(t):
  x=b/n
  for _ in range(70):
   mid=(x+t)/2
   if accept(mid):x=mid
   else:t=mid
  return x
 return end(-1),end(1)
def rank(id,mode,a=1,g=.18):
 h=[]
 for v in C:
  if v['ID']!=id:continue
  l,s,r=map(float,(v['LR_margin'],v['SVM_margin'],v['RuleScore']))
  if mode=='veto' and r==-5:continue
  z={'bounded':r+a*(tanh(l)+tanh(2*s))/2,'raw':r+a*(l+2*s)/2,'veto':(l+2*s)/2}[mode]
  h.append((round(z,6),v['Value']))
 h.sort(reverse=True)
 if not h or (len(h)>1 and h[0][0]-h[1][0]<=g):return 0,''
 return h[0]
S=[];R=[];B=[];T=[];A=[]
for site in ['CA','AU']:
 b=[x for x in D if x['Site']==site];n=len(b)
 for method in ['Hybrid','LR','SVM','V3','Sole']:
  w=sum(x['NoML']==x['Target']!=x[method] for x in b)
  l=sum(x['NoML']!=x['Target']==x[method] for x in b)
  B.append([site,method,w,l,(w-l)/n,*score_interval(w,l,n)])
 for mode in ['bounded','raw','veto']:
  for a in ([0,.5,1,2,4,8] if mode!='veto' else [1]):
   for g in [0,.18,.5,1]:
    h=[rank(x['ID'],mode,a,g) for x in b]
    preds=[v if s>0 else '' for s,v in h]
    if mode=='bounded' and a in (0,1) and g==.18:assert preds==[x['Hybrid' if a else 'NoML'] for x in b]
    S.append([site,mode,a,g,sum(p==x['Target'] for x,p in zip(b,preds)),sum(map(bool,preds)),sum(p!=x['NoML'] for x,p in zip(b,preds))])
    if mode=='bounded' and g==.18 and a in [0,1]:
     for cut in sorted({0}|{s for s,v in h if s>0}):
      yes=[(x,v) for x,(s,v) in zip(b,h) if s>cut]
      k=sum(x['Target']!=v for x,v in yes)
      R.append([site,'NoML' if not a else 'Hybrid',cut,len(yes),k,len(yes)/n,k/len(yes) if yes else ''])
 for scenario,drop in enumerate([set(),{'AU60','AU202'},{'AU60','AU202','00086396'},{'00060084'}]):
  for m in ['NoML','Hybrid','V3','SVM','LR','Sole']:
   y=['' if x['ID'] in drop else x['Target'] for x in b]
   A.append([site,scenario,m,sum(x[m]==t for x,t in zip(b,y)),sum(bool(t) for t in y),sum(x[m]==t and bool(t) for x,t in zip(b,y))])
 for role in ['modifier','chain/change','part','fragment','mature','length','prior']:
  values=[x for x in C if x['Site']==site and x['Role']==role]
  T.append([site,role,len(values),' '.join(x['ID']+'='+x['Value'] for x in values)])
save('grid.csv','Site Mode Weight Gap Correct Answered Changed_vs_NoML',S)
save('risk.csv','Site Method StrictCut Answered Wrong Coverage Risk',R)
save('paired_score.csv','Site Comparator W L Delta Lower Upper',B)
save('conventions.csv','Site Scenario Model Correct Positive NumericTP',A)
save('branches.csv','Site Role WinningContexts Examples',T)
from math import comb
tests=[]
for site,m,w,l,*_ in B:
 n=w+l
 tests.append([site,m,min(1,2*sum(comb(n,k) for k in range(min(w,l)+1))/2**n)])
prev=0
for j,row in enumerate(sorted(tests,key=lambda r:r[2])):
 prev=max(prev,min(1,(len(tests)-j)*row[2]))
 row.append(prev)
save('multiplicity.csv','Site Comparator ExactP HolmP',tests)
