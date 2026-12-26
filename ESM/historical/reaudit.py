"""Run python reaudit.py CAPTURE_DIR P9/test.json OUT.csv with archived numbered captures and the private replay inputs."""
import re,json,csv,sys,hashlib
from pathlib import Path
from model import contexts
from v3 import trace
from windows import fp
def digest(s):return hashlib.sha256(s.encode('utf8')).hexdigest()
def norm(a):return ' '.join(' '.join(a).split())
def read(n):return list(csv.DictReader((Path(__file__).parent/n).open(encoding='utf-8-sig')))
if __name__=='__main__':
 root,test,out=sys.argv[1:]
 T={k:(g,y,set(f),d,h) for k,g,y,f,d,h in json.load(open(test))}
 A={r['ID']:r for r in read('AU7_Text_Audit.csv')}
 R=[]
 for x in read('decisions.csv'):
  if x['Site']!='AU':continue
  i=x['ID'];g,y,f,d,h=T[i]
  assert g==x['Family'] and y==x['Target']
  s=(Path(root)/(i+'.txt')).read_text(encoding='utf8')
  a=re.findall(r'^L\d+(?:@P\d+)?: (.*)',s,re.M)
  b=re.findall(r'^L(\d+)(?:@P\d+(?:-\d+)?)?: (.*)',s,re.M)
  declared=int(re.search(r'Total lines: (\d+)',s)[1])
  ids=[int(j) for j,_ in b]
  assert ids==sorted(set(ids)),i
  t=norm(a);full=norm([v for _,v in b])
  sha=digest(t);match=sha==x['StudyHash']
  if i in A:assert sha==A[i]['AuditSHA256']
  c=contexts(t);expanded=contexts(full)
  same=lambda z:json.loads(json.dumps(trace(z)))==h
  R.append([i,x['URL'],A[i]['TextSource'] if i in A else x['URL'],x['DeclaredLines'],x['RecoveredLines'],declared,len(a),len(b),len(b)-len(a),x['StudyHash'],sha,match,len(c),d==c,set(c)==set(d),f==fp(t),same(t),digest(full),expanded==c,trace(full)==trace(t),fp(full)==fp(t),False])
 assert len(R)==43
 with open(out,'w',newline='') as o:
  w=csv.writer(o);w.writerow('ID URL AuditURL StudyDeclared StudyRecovered AuditDeclared ExtractedRecords AllNumbered BoundaryRecords StudyTextSHA256 AuditTextSHA256 Match CandidateCount ExactMaskedContexts SameCandidateValues SameLocalWindows SameTrace ExpandedSHA256 ExpandedContextsStable ExpandedTraceStable ExpandedWindowsStable PDFBytesVerified'.split());w.writerows(R)
