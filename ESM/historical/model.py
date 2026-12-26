import re, json, csv, hashlib, math
from pathlib import Path
from v3 import trace,select
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from collections import defaultdict
def norm(t):
 t=re.sub('[‐‑‒–−]','-',t.lower())
 t=re.sub(r'(?<=\d)[, ](?=\d{3}\b)','',t)
 return re.sub(r'amino[- ]+acid','amino acid',t)
def contexts(t):
 hits=trace(t);t=norm(t);d=defaultdict(list)
 for m in re.finditer(r'(?<![\w.,])(\d{1,5})[ -]+(?:(n[- ]terminal|c[- ]terminal|naturally[- ]occurring|identical|consecutive|individual|additional|specific|different|essential|non-essential|non-proteinogenic|standard|contiguous)[ -]+)?(amino acids?|residues?)\b',t):
  l=re.split(r'[.;!?]',t[max(0,m.start()-105):m.start()])[-1];part=re.search(r'(?:first |contains? |consists of )(\d+) of (?:the )?$',l)
  indices=[m.span(1)]
  if part:indices.insert(0,(m.start()-len(l)+part.start(1),m.start()-len(l)+part.end(1)))
  for a,b in indices:
   left=t[max(0,a-105):a];right=t[b:b+110]
   ctx=re.sub(r'\d+','NUM',left+' TARGET '+right)
   d[str(int(t[a:b]))].append(ctx)
 assert sorted(int(k) for k,v in d.items() for _ in v)==sorted(h[0] for h in hits)
 return {k:' BREAK '.join(sorted(set(v))) for k,v in d.items()}
def write(n,h,rows):
 with open(n+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
def train(data):
 texts=[];y=[]
 for id,target,d in data:
  for k,v in d.items():texts.append(v);y.append(int(k==target))
 v=FeatureUnion([('char',TfidfVectorizer(analyzer='char',ngram_range=(3,5),sublinear_tf=True)),('word',TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True))])
 X=v.fit_transform(texts)
 mods=[LogisticRegression(class_weight='balanced',C=1,max_iter=4000,random_state=17),LinearSVC(class_weight='balanced',C=1,random_state=17,max_iter=10000)]
 for m in mods:m.fit(X,y)
 print(len(data),len(texts),sum(y),X.shape)
 return v,mods
def predict(model,d):
 if not d:return ['',''],[]
 v,models=model;X=v.transform(list(d.values()));p=[];scores=[]
 for m in models:
  s=m.decision_function(X);scores.append(s.tolist());mx=max(s)
  p.append(list(d)[int(s.argmax())] if mx>0 and sum(s==mx)==1 else '')
 return p,[[x,*[round(y[i],6) for y in scores]] for i,x in enumerate(d)]
