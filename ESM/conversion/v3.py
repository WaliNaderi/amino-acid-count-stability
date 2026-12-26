"""Role-aware selection with conflicts and abstention. No brand vocabulary."""
import re
def trace(t):
 t=re.sub('[‐‑‒–−]','-',t.lower())
 t=re.sub(r'(?<=\d)[, ](?=\d{3}\b)','',t)
 t=re.sub(r'amino[- ]+acid','amino acid',t)
 hits=[]
 for m in re.finditer(r'(?<![\w.,])(\d{1,5})[ -]+(?:(n[- ]terminal|c[- ]terminal|naturally[- ]occurring|identical|consecutive|individual|additional|specific|different|essential|non-essential|non-proteinogenic|standard|contiguous)[ -]+)?(amino acids?|residues?)\b',t):
  l=re.split(r'[.;!?]',t[max(0,m.start()-105):m.start()])[-1];r=t[m.end():m.end()+85];v=int(m[1]);q=m[2] or ''
  role='product';score=2
  part=re.search(r'(?:first |contains? |consists of )(\d+) of (?:the )?$',l)
  if part:hits.append((int(part[1]),'active_fragment',4));role='parent';score=0
  elif v==0 or re.match(r' (?:solution|infusion|concentration|mixture|substrate|assay|synthetic substrate|supplement)',r):role='other';score=0
  elif re.search(r'(?:substitut|mutat|delet|remov|insert|replac|associated with|positions? |polymorphism|changes?\b)',r[:44]) and not re.search(r'\b(?:contains|consists of|compris\w*|has) $',l):role='change';score=0
  elif re.search(r'\b(?:by|of up to|up to|addition of|loss of|position|positions|between|missing|substitution of|deletion of) $',l) or q in ('additional','specific','different','essential','non-essential','non-proteinogenic'):role='part';score=0
  elif re.search(r'(?:heavy|light|alpha|beta|α|β)[ -]?(?:chain|subunit)|subunit|\bchain [ab] |domain consists of|[αγβ]-chain',l[-60:]) or re.match(r' (?:heavy|light) chains?',r) or re.search(r'\d+ (?:and|or) $',l):role='subunit';score=0
  elif 'terminal' in q:
   if re.search('identical to|consist|compris|correspond|contains|represents|sequence of',l):role='active_fragment';score=4
   else:role='part';score=0
  elif re.search(r'(?:endogenous|native|parent|wild.type) $',l) or re.search('(?:removed|cleavage of|fragment of|portion of|domain of) (?:a |the )?$',l):role='parent_or_part';score=0
  elif re.search('consist|comprised|comprising|contains|composed|has |length of|monomer|sequence identical',l) or re.match(r' (?:protein|peptide|polypeptide|glycoprotein|in length)',r):score=3
  elif m[3].startswith('residue'):role='other';score=0
  hits.append((v,role,score))
 return hits
def select(h):
 best=max([s for v,r,s in h]+[0]);vals={v for v,r,s in h if s==best and s>0}
 return next(iter(vals)) if len(vals)==1 else ''
def v3(t):return select(trace(t))
