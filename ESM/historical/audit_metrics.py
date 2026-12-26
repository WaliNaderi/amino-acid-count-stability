"""Compute edition and source sensitivities without changing the archived labels."""
from pathlib import Path
import csv
base=Path(__file__).resolve().parent
def read(n):return list(csv.DictReader((base/n).open(encoding='utf-8-sig')))
au={x['ID']:x for x in read('AU_Verification.csv')}
d=[x for x in read('decisions.csv') if x['Site']=='AU']
z=read('AU252_expanded.csv')[0]
M=['NoML','Hybrid','V3','SVM','LR','Sole']
assert len(au)==len(d)==43 and z['ID']=='AU252'
for x in d:
 r=au[x['ID']]
 assert (r['StudyTextSHA256']==x['StudyHash']) and (str(r['AuditTextSHA256']==x['StudyHash'])==r['Match'])
 assert int(r['CandidateCount'])==int(x['K'])
 assert all(r[k]=='True' for k in ['SameLocalWindows','SameTrace','ExactMaskedContexts','SameCandidateValues'])
assert {i for i,x in au.items() if x['Match']=='False'}==set('AU25 AU37 AU38 AU41 AU48'.split())
assert {i for i,x in au.items() if x['ExpandedTraceStable']=='False' or x['ExpandedContextsStable']=='False'}=={'AU252'}
assert sum(int(x['BoundaryRecords']) for x in au.values())==915
groups={'all':d,'initial36':[x for x in d if x['Access']!='older index'],'matched38':[x for x in d if au[x['ID']]['Match']=='True'],'unmatched5':[x for x in d if au[x['ID']]['Match']=='False']}
with (base/'source_sensitivity.csv').open('w',newline='') as o:
 w=csv.writer(o);w.writerow('Set Scenario Model N Correct AgreementPct Targets Answers NumericTP Precision Recall F1'.split())
 for k,b in groups.items():
  for scenario in (['archive'] if k in ('initial36','unmatched5') else ['archive','reference_only','expanded_input_and_reference']):
   for m in M:
    y=[z['SourceReading'] if scenario!='archive' and x['ID']==z['ID'] else x['Target'] for x in b]
    p=[z[m] if scenario=='expanded_input_and_reference' and x['ID']==z['ID'] else x[m] for x in b]
    t=sum(map(bool,y));a=sum(map(bool,p));tp=sum(bool(v) and v==u for v,u in zip(y,p));ok=sum(v==u for v,u in zip(y,p))
    w.writerow([k,scenario,m,len(y),ok,round(100*ok/len(y),2),t,a,tp,tp/a if a else '',tp/t if t else '',2*tp/(t+a) if t+a else ''])
    if m in M[:2]:print(k,scenario,m,ok,len(y),tp,t)
