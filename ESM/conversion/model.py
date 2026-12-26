import re, json, csv, hashlib, math
from pathlib import Path
from v3 import trace,select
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
