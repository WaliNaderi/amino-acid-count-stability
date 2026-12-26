from pathlib import Path
import csv,math,collections
def read(f):return list(csv.DictReader(Path(f+'.csv').open(encoding='utf-8-sig')))
a=read('audit22')
assert len(a)==len({x['sha256'] for x in a})==22
p=[x for x in a if x['decision']=='provisional']
assert collections.Counter(x['area'] for x in p)=={'US':10,'EU':6,'ID':1}
assert len([x for x in a if x['decision']=='exploratory'])==4
assert [x['active'] for x in a if x['decision']=='hold_lineage']==['margetuximab']
assert sum(x['active']=='nimotuzumab' for x in p)==1
assert all(x['prior_sha']=='False' and x['prior_setid']=='False' for x in a)
for row in read('design'):
 n=int(row['n']);k=int(row['largest_passing_loss_count'])
 def cdf(p,k):return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
 assert cdf(.05,k)<.025<=cdf(.05,k+1)
 assert abs(float(row['zero_loss_upper'])-(1-.025**(1/n)))<1e-10
 for j in [1,2]:assert abs(float(row['power_true_loss_0'+str(j)])-cdf(j/100,k))<1e-10
assert math.ceil(math.log(.025)/math.log(.95))==72
assert abs(.025**(1/17)-.8049356770312616)<1e-10
print('22 intake records, 17 provisional, 4 exploratory, one withheld. Planning checks passed.')
