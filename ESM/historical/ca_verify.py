"""python ca_verify.py DIRECTORY_WITH_PDFS OUTPUT.csv"""
from pathlib import Path
import csv,hashlib,subprocess,sys
base=Path(__file__).resolve().parent
def read(name):return {r['ID']:r for r in csv.DictReader((base/name).open(encoding='utf-8-sig'))}
def h(x):return hashlib.sha256(x).hexdigest()
refs=read('benchset.csv');out=[]
for i,x in read('decisions.csv').items():
 if x['Site']!='CA':continue
 p=Path(sys.argv[1])/(i+'.pdf')
 b=h(p.read_bytes());t=h(' '.join(subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode().split()).encode())
 out.append([i,x['StudyHash'],b,refs[i]['Digest'],t])
assert len(out)==63
with open(sys.argv[2],'w') as f:
 w=csv.writer(f);w.writerow(['ID','StudyFileHash','AuditFileHash','StudyTextHash','AuditTextHash']);w.writerows(out)
print('Matches',sum(b==a for _,a,b,c,d in out),sum(c==d for _,a,b,c,d in out))
