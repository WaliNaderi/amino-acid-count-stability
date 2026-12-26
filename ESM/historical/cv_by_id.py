from sklearn.model_selection import GroupKFold
from sklearn.metrics import f1_score
from model import *
import csv
D=json.load(open('train.json'))
aliases={'NZ_cosentyxinj':'secukinumab','P6_00081315':'bulevirtide'}
assert all(sum(r[0]==key for r in D)==1 for key in aliases)
for r in D:r[3]=aliases.get(r[0],r[3])
with open('grouped_cv.csv','w') as f:
 w=csv.writer(f);w.writerow('Fold TrainDocs TestDocs TrainPairs TestPairs C Model F1'.split())
 for j,(it,iv) in enumerate(GroupKFold(5).split(D,groups=[r[3] for r in D])):
  fingerprints=set().union(*(D[i][4] for i in iv))
  keep=[i for i in it if not fingerprints.intersection(D[i][4])]
  def examples(ind):return [(v,int(k==D[i][1])) for i in ind for k,v in D[i][2].items()]
  a,b=examples(keep),examples(iv)
  vec,_=train([D[i][:3] for i in keep])
  X=vec.transform([t for t,_ in a]);T=vec.transform([t for t,_ in b])
  for c in [.1,1,10]:
   for name,m in [('LR',LogisticRegression(max_iter=4000,C=c,class_weight='balanced',random_state=17)),('SVM',LinearSVC(max_iter=10000,C=c,class_weight='balanced',random_state=17))]:
    y=m.fit(X,[v for _,v in a]).predict(T)
    w.writerow([j+1,len(keep),len(iv),len(a),len(b),c,name,f1_score([v for _,v in b],y)])
