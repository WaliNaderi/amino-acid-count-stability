"""Fixed-fit sensitivity. Run python boundary.py CAPTURE_DIR TRAIN_JSON > log.txt"""
from reaudit import *
from hybrid import combine
from model import train,predict
from v3 import select
root,training=sys.argv[1:]
d=json.load(open(training));assert len(d)==227
aliases={'NZ_cosentyxinj':'secukinumab','P6_00081315':'bulevirtide'}
assert all(sum(r[0]==key for r in d)==1 for key in aliases)
for r in d:r[3]=aliases.get(r[0],r[3])
cases=read('AU_Verification.csv')
m=train([x[:3] for x in d])
for r in cases:
 if r['ExpandedContextsStable']==r['ExpandedTraceStable']==r['ExpandedWindowsStable']=='True':continue
 i=r['ID'];assert i=='AU252'
 s=(Path(root)/(i+'.txt')).read_text(encoding='utf8')
 for mode,pattern in [('archived',r'^L\d+(?:@P\d+)?: (.*)'),('expanded',r'^L\d+(?:@P\d+(?:-\d+)?)?: (.*)')]:
  t=norm(re.findall(pattern,s,re.M));h=trace(t);c=contexts(t)
  assert digest(t)==r['AuditTextSHA256' if mode=='archived' else 'ExpandedSHA256']
  print('overlaps',sum(bool(fp(t).intersection(x[4])) or x[3]=='andexanet' for x in d))
  (lr,sv),margins=predict(m,c)
  z,scores=combine(h,c,margins);n,rules=combine(h,c,margins,False)
  print(mode,h,margins,rules,scores)
  out=dict(NoML=n,Hybrid=z,V3=str(select(h)),LR=lr,SVM=sv,Sole=next(iter(c)) if len(c)==1 else '')
  if mode=='archived':
   x=next(x for x in read('decisions.csv') if x['ID']==i)
   assert all(x[k]==v for k,v in out.items())
  print(out)
  if mode=='expanded':
   with open('AU252_expanded.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['ID','SourceReading',*out]);w.writeheader();w.writerow(dict(ID=i,SourceReading='359',**out))
