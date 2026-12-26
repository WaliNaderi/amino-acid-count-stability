from pathlib import Path
import json,csv,os
os.chdir(Path(__file__).parent)
def read(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
D={x['ID']:x for x in read('joined')}
assert len(D)==106 and len(set(x['Family'] for x in D.values()))==79
for x in read('historical/decisions'):
 assert all(x[k]==D[x['ID']][k] for k in ('Site','Family','Target','NoML','V3','SVM','LR','Hybrid','K'))
Q=json.load(open('direct6.json'))['results']
multi={i for i,x in D.items() if int(x['K'])>1}
assert len(Q)==82 and len(multi)==41
for i in multi:
 a,b=[r for r in Q if r[0]==i]
 assert [a[1],b[1]]==[False,True] and a[2]==b[2][::-1] and a[3:]==b[3:]==['NONE','']
 assert set(a[2])=={r['Value'] for r in read('scores') if r['ID']==i}
for i,x in D.items():
 rows=[r for r in read('scores') if r['ID']==i]
 assert len(rows)==int(x['K'])
 yes=[r['Value'] for r in rows if r['Qwen']=='YES']
 assert x['Qwen']==(yes[0] if len(yes)==1 else '')
 pos=sorted([(float(r['Sci']),r['Value']) for r in rows if float(r['Sci'])>0],reverse=True)
 assert x['SciBERT']==(pos[0][1] if pos and (len(pos)==1 or pos[0][0]>pos[1][0]) else '')
assert {r['ID'] for r in read('consensus') if r['unanimous_mismatch']=='1'}=={'00056562','00043006','AU70','AU187'}
subset=[x for i,x in D.items() if x['Site']=='AU' and i not in 'AU19 AU25 AU27 AU37 AU38 AU41 AU48'.split()]
assert len(subset)==36 and [sum(x[k]==x['Target'] for x in subset) for k in ['NoML','Hybrid']]==[32,31]
print('OK: 106 records, 79 family keys, original outputs, model gates, 82 prompt responses, consensus and AU subset')
