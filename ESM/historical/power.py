from scipy.stats import binom
import numpy as np,pandas as pd
n=np.arange(1,5001);crit=binom.ppf(.025,n,.05).astype(int)-1
crit+=binom.cdf(crit+1,n,.05)<=.025
out=[]
for loss in [0,.005,.01,.02,.03]:
 for target in [.8,.9]:
  p=binom.cdf(crit,n,loss);i=np.where(p>=target)[0][0];out.append([loss,target,n[i],crit[i],p[i],binom.cdf(crit[i],n[i],.05)])
pd.DataFrame(out,columns='TrueLoss TargetPower FixedN MaxLoss Power Size'.split()).to_csv('power.csv',index=False)
