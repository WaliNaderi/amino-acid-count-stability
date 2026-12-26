import os,subprocess,csv,hashlib,concurrent.futures as cf
from pathlib import Path
os.chdir(Path(__file__).parent)
def get(x):
 i,url=x
 r=subprocess.run(['curl','-sSL','--max-time','16','--connect-timeout','7','-w','%{http_code}',url],capture_output=True)
 b=r.stdout[:-3];ok=b'%PDF-' in b[:100] and b'%%EOF' in b[-4096:]
 if ok:Path(i+'_'+hashlib.sha256(b).hexdigest()[:10]+'.pdf').write_bytes(b)
 return [i,url,r.returncode,r.stdout[-3:].decode(errors='replace'),len(b),ok,hashlib.sha256(b).hexdigest() if ok else '']
q=[(r['ID'],u) for r in csv.DictReader(open('conversion/manifest.csv',encoding='utf-8-sig')) if r['ID'].startswith('AU') and not r['file'] for u in dict.fromkeys(s.split('#')[0] for s in [r['URL'],r['AlternateURL']] if s)]
with cf.ThreadPoolExecutor(12) as ex,open('availability7.csv','w') as f:
 w=csv.writer(f);w.writerow('ID URL CurlStatus HTTP Bytes PDF Digest'.split())
 for row in ex.map(get,q):w.writerow(row);f.flush()
