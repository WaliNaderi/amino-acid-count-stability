import os,json,csv,collections
from pathlib import Path
from scipy.stats import binomtest
os.chdir(Path(__file__).parent)
def read(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
def save(f,rows):
 with open(f+'.csv','w',newline='') as h:csv.writer(h).writerows(rows)
D={x['ID']:x for x in read('joined')};names=list(next(iter(D.values())))[5:]
M={i for i,x in D.items() if int(x['K'])>1}
V={(x['ID'],x['Value']) for x in read('scores')}
assert len(V)==151 and len(M)==41
a=[['Site','Changed','N','low','high','Unanimous','Numeric','Conflicts','MultiTargets']]
for s in ('CA','AU'):
 b=[x for x in D.values() if x['Site']==s];n=len(b);q=sum(x['NoML']!=x['Hybrid'] for x in b)
 c=[x for x in b if len({x[k] for k in names})==1]
 a.append([s,q,n,*binomtest(q,n).proportion_ci(),len(c),sum(bool(x['NoML']) for x in c),sum(x['NoML']!=x['Target'] for x in c),sum(x['ID'] in M and bool(x['Target']) for x in b)])
save('endpoints7',a)
w=read('window7');assert len(w)==2650 and sum(int(x['Changed']) for x in w)==0
for l in (20,40,60,80,105):
 for r in (24,48,72,94,110):
  h=[x for x in w if int(x['Left'])==l and int(x['Right'])==r]
  assert {x['ID'] for x in h}==set(D) and sum(int(x['ScoresChanged']) for x in h)==(18 if l==20 else 0)
def lines(f):return [json.loads(l) for l in open(f+'.jsonl')]
g=collections.defaultdict(list)
for i,mode,k,opts,reply in lines('control7'):g[i,mode,k].append((opts,reply))
for k,rev,opts,reply,_ in json.load(open('direct6.json'))['results']:
 if not rev:g[0,'joint',k].append((opts,reply))
z=[['Wording','Mode','ID','Prediction','Invalid','Calls','ExactNumeric','Match']]
for i in [0,1]:
 for mode in ['separate','joint']:
  for k in sorted(M):
   b=g[i,mode,k];sel=[];invalid=0
   assert {v for ls,a in b for v in ls}=={v for j,v in V if j==k}
   for ls,a in b:
    if a=='NONE':continue
    if len(a)==1 and 0<=ord(a)-65<len(ls):sel.append(ls[ord(a)-65])
    else:invalid+=1
   pred=sel[0] if len(sel)==1 and not invalid else ''
   z.append([i,mode,k,pred,invalid,len(b),int(bool(pred) and pred==D[k]['Target']),int(pred==D[k]['Target'])])
  print(i,mode,[sum(int(bool(x[j])) if j==3 else x[j] for x in z[-41:]) for j in range(3,8)])
save('control_outcomes7',z)
L={(i,k):a for i,k,a in lines('large7')};assert set(L)==V
S={x['id']:x for x in json.load(open('mean7.json'))['outputs']};assert set(S)==set(D)
print(collections.Counter(L.values()))
rows=[['ID','Site','Mean','Large','Invalid']]
for i,x in D.items():
 y=[k for j,k in V if i==j and L[j,k]=='YES'];bad=sum(L[j,k] not in ('YES','NO') for j,k in V if j==i)
 rows.append([i,x['Site'],S[i]['prediction'],y[0] if not bad and len(y)==1 else '',bad])
save('probes7',rows)
for s in ('CA','AU'):
 for j in (2,3):
  b=[r for r in rows[1:] if r[1]==s]
  print(s,j,'given,matches,changes,multi_hits,invalid',sum(bool(r[j]) for r in b),sum(r[j]==D[r[0]]['Target'] for r in b),sum(r[j]!=D[r[0]][names[j+3]] for r in b),sum(r[0] in M and bool(r[j]) and r[j]==D[r[0]]['Target'] for r in b),sum(r[4] for r in b))
assert len(lines('control7'))==223 and len(lines('large7'))==151
assert len(z)==165 and all(not row[3] for row in z[1:]) and sum(r[4] for r in z[1:])==12
for i in D:
 score=S[i]['scores'];assert set(score)=={k for j,k in V if i==j}
 best=max(score.values(),default=0)
 assert S[i]['prediction']==(max(score,key=score.get) if best>0 and list(score.values()).count(best)==1 else '')
assert collections.Counter(L.values())=={'YES':4,'NO':147}
for fn in ['expandedsci','expandedq']:
 r=next(r for r in json.load(open(fn+'.json'))['outputs'] if r['id']=='AU252')
 assert not r['prediction'] and set(r['scores'])=={'105','254','359'}
 assert all((v<0 if fn=='expandedsci' else v=='YES') for v in r['scores'].values())
print('Additional checks passed.')
