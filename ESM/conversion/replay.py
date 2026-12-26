import subprocess,csv,hashlib,sys,concurrent.futures as cf
from pathlib import Path
from hybrid import trace,contexts,combine,judge
def sha(x):return hashlib.sha256(x).hexdigest()
def load(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
D={r['ID']:r for r in load('decisions')}
V=load('candidates')
def process(r):
 i=r['ID'];p=Path(sys.argv[1])/(i+'.pdf')
 assert sha(p.read_bytes())==r['StudyFileHash']
 result=[]
 for mode,flags in [('layout',['-layout']),('default',[]),('raw',['-raw'])]:
  t=' '.join(subprocess.check_output(['pdftotext',*flags,str(p),'-'],stderr=subprocess.DEVNULL).decode().split())
  d=contexts(t);h=trace(t);k=[(v,0,0) for v in d]
  a,s=combine(h,d,k,False)
  v={x['Value']:float(x['RuleScore']) for x in V if x['ID']==i}
  scores={x[0]:x[2] for x in s}
  result.append([i,mode,sha(t.encode()),int(sha(t.encode())==r['StudyTextHash']),len(d),int(set(v)!=set(d)),int(v!=scores),a,D[i]['NoML'],int(a!=D[i]['NoML']),str(sorted(scores.items()))])
 return result
if __name__=='__main__':
 with cf.ProcessPoolExecutor(5) as pool:
  with open('extraction.csv','w') as f:
   w=csv.writer(f);w.writerow('ID mode text_hash match K values_changed scores_changed answer archived changed scores'.split())
   for rows in pool.map(process,load('hashes')):w.writerows(rows);f.flush()
