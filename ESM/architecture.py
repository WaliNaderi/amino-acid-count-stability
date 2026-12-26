import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig,ax=plt.subplots(figsize=(11,4.4));ax.axis('off');ax.set(xlim=(0,12),ylim=(0,5))
def box(x,y,w,h,t,c):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03,rounding_size=.09',facecolor=c,edgecolor='none'))
 ax.text(x+w/2,y+h/2,t,ha='center',va='center',color='white',fontsize=12,fontweight='medium')
def arrow(x,y,a,b):ax.annotate('',(a,b),(x,y),arrowprops=dict(arrowstyle='->',lw=1.6,color='#465f70'))
c='#183e59';g='#046b68'
box(.1,3.35,3,1.3,'Canadian PDFs\nThree conversions',c)
box(3.55,3.35,4,1.3,'Detect and group integers\nMask context for each value',c)
box(8,3.35,3.9,1.3,'NoML across modes\nSets, scores, outputs',g)
arrow(3.1,4,3.55,4);arrow(7.55,4,8,4)
box(.1,.45,3,1.65,'Archived CA + AU\n151 value pairs\n106 records',c)
box(3.55,.45,4,1.65,'Rules: NoML, V3   /   Hybrid\nLinear: LR, SVM\nFrozen SciBERT + LR   /   Qwen',c)
box(8,.45,3.9,1.65,'Integer or abstention\nPairwise disagreement\nProvisional agreement',g)
arrow(3.1,1.28,3.55,1.28);arrow(7.55,1.28,8,1.28)
ax.text(6,2.73,'Only the upper path varies PDF conversion.',ha='center',color=c,fontsize=12)
fig.savefig('architecture.png',bbox_inches='tight',dpi=300)
