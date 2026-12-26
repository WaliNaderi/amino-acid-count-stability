from pathlib import Path
import re,html,json,xml.etree.ElementTree as ET
def words(t):
 return re.findall('[a-z]+|#',re.sub(r'\d+(?:[.,]\d+)*','#',t.lower()))
def feats(t):
 w=words(t);g={tuple(w[i:i+5]) for i in range(len(w)-4)}
 local={tuple(w[i-3:i+4]) for i,z in enumerate(w) if z=='#' and i>=3 and i+4<=len(w) and any(x in ['amino','residue','residues'] for x in w[i+1:i+5])}
 return g,local
import gzip,hashlib
def fp(s):return {hashlib.sha256(' '.join(t).encode()).hexdigest()[:16] for t in feats(s)[1]}
