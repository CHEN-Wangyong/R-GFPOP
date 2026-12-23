import matplotlib
matplotlib.use("pgf")
matplotlib.rcParams.update({
    "pgf.texsystem": "pdflatex",
    "pgf.rcfonts": False,
    "axes.unicode_minus": False,
    "pgf.preamble": r"\usepackage[T1]{fontenc}\usepackage{lmodern,amsmath}",
})
from pathlib import Path
dest=Path('paper')
dest.mkdir(exist_ok=True)
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams.update({'pdf.fonttype':42,'font.family':'serif','font.size':7.6,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.52,'xtick.major.width':.52,'ytick.major.width':.52,'xtick.major.size':2,'ytick.major.size':2,'xtick.major.pad':2,'ytick.major.pad':2,'legend.frameon':False,'axes.labelsize':8,'path.simplify':False})
from render_pgf import save_diagram


def diagrams():
 x=np.linspace(80,180,10001)
 less=np.minimum.accumulate
 def more(z):return less(z[::-1])[::-1]
 def cost(y):return np.minimum((x-y)**2,64)
 u=cost(100);v=less(u)+10
 for t in [2,3]:
  g=cost(150 if t==2 else 120)
  b=u+g;p=v+g
  l=less(b);r=more(p)
  w=np.minimum(b,r);q=np.minimum(p,l+10)
  def C(s,i,op=''):return 'C_{%d,%d}'%(s,i)+op
  B=C(0,t);P=C(1,t);L=B+r'^{\leq}';R=P+r'^{\geq}';D=L+r'+\beta'
  def minimum(a,b):return r'\min\{'+a+','+b+r'\}'
  G=r'\ell_%d'%t
  if t==2:U='C_{0,1}';V=U+r'^{\leq}+\beta'
  else:U,V=last
  last=minimum(B,R),minimum(P,D)
  panels=[[(u,U,0),(g,G,1)],[(b,B,0),(l,L,1),(l+10,D,2)],[(v,V,0),(g,G,1)],[(p,P,0),(r,R,2)],[(b,B,0),(r,R,1),(w,last[0],2)],[(p,P,0),(l+10,D,1),(q,last[1],2)]]
  fig,axes=plt.subplots(3,2,figsize=(370/72,263/72),sharex=True,sharey=True)
  fig.subplots_adjust(left=.10,right=.976,top=.915,bottom=.102,hspace=.45,wspace=.155)
  for i,(ax,lines) in enumerate(zip(axes.flat,panels)):
   if i in (0,2):
    for k in (-8,8):ax.axvline((150 if t==2 else 120)+k,color='#83AACF',ls=(0,(2,2)),lw=.65,zorder=0)
   for z,label,j in lines:
    lab='Pointwise minimum' if i>=4 and j==2 else '$'+label+'$'
    keep=np.r_[True,(np.diff(z)!=0)[:-1] | (np.diff(z)!=0)[1:],True]
    ax.plot(x[keep],z[keep],color=['#28568C','#14877D','#D65225'][j],ls=['-',('-' if i>=4 else (0,(1.4,1.65))),(0,(4,2))][j],lw=[1.1,1,.98][j],label=lab)
   ax.set(xlim=(79,181),xticks=[80,100,120,140,160,180],ylim=(-6,153 if t==2 else 208),yticks=[0,50,100,150] if t==2 else [0,50,100,150,200])
   ax.legend(loc='lower center',bbox_to_anchor=(.5,1.065),fontsize=7.1 if i>=4 else 8.2,handlelength=1.02,handletextpad=.30,columnspacing=.55,borderaxespad=0,borderpad=0,ncol=3)
   ax.text(-.115 if i%2==0 else -.075,1.12,chr(97+i),weight='bold',fontsize=9,transform=ax.transAxes)
  fig.text(.011,.5,'Cost',rotation=90,va='center',fontsize=8)
  fig.text(.534,.012,r'$\theta$',ha='center',fontsize=9)
  save_diagram(fig, dest/f'Figure_S{t+4}.pdf')
  u,v=w,q
def example():
 fig,axes=plt.subplots(1,2,figsize=(370/72,142/72),sharey=True)
 fig.subplots_adjust(left=.087,right=.986,top=.853,bottom=.205,wspace=.112)
 x=np.arange(1,151);mu=np.repeat([0,1]*7+[0],10)
 for i,ax in enumerate(axes):
  rng=np.random.default_rng(1)
  y=mu+.4*(rng.normal(size=150) if i else np.sqrt(.6)*rng.standard_t(5,size=150))
  ax.scatter(x,y,s=3.5,c='#28568C',linewidths=0)
  ax.step(x,mu,where='mid',lw=.93,ls=(0,(3,1.65)),color='#D65225')
  ax.set(xlim=(-1,152),ylim=(-2.5,2.8),xticks=[1,30,60,90,120,150],yticks=[-2,-1,0,1,2])
  ax.text(0,1.06,'ab'[i],weight='bold',fontsize=9,transform=ax.transAxes)
  ax.set_title([r"Student's $t_5$ innovations",'Gaussian innovations'][i],fontsize=8,pad=6)
 fig.text(.013,.52,'Observation',va='center',rotation=90,fontsize=8)
 fig.text(.54,.026,'Observation index',ha='center',fontsize=8)
 save_diagram(fig, dest/'Figure_S1.pdf')
if __name__=='__main__':
 diagrams()
 example()
