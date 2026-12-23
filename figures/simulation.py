from pathlib import Path
import matplotlib
matplotlib.use('Agg')
dest=Path('paper')
dest.mkdir(exist_ok=True)
import pandas as pd,matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
s=pd.read_csv(Path('summary.csv')).query("setting=='U'")
plt.rcParams.update({'pdf.fonttype':42,'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,'xtick.major.size':2.8,'ytick.major.size':2.8})
styles={'FPOP':('#14877D','o','-'),'R-FPOP(3)':('#8060A6','s','--'),'GFPOP':('#28568C','^','-'),'R-GFPOP(3)':('#D65225','o','-')}
for extra in [False,True]:
 fig,axs=plt.subplots(2,3,figsize=(7.2,4.6))
 fig.subplots_adjust(left=.085,right=.986,bottom=.135,top=.81,wspace=.42,hspace=.4)
 metrics=['crn','ri','mse','tpr1','fdr1','fscore1']
 titles=['CRN','Rand index','MSE','TPR','FDR',r'$F_1$-score']
 lims=[(.27,.85),(.948,.996),(.048,.075),(.81,.945),(.065,.205),(.845,.915)]
 ticks=[[.3,.45,.60,.75],[.95,.96,.97,.98,.99],[.05,.055,.06,.065,.07],[.82,.86,.90,.94],[.08,.12,.16,.20],[.85,.87,.89,.91]]
 if extra:
  metrics=['tpr0','fdr0','fscore0','fpr0','fpr1']
  titles=['TPR','FDR',r'$F_1$-score',r'FPR, $Z=0$',r'FPR, $Z=1$']
  axs.flat[5].axis('off')
 for i,(a,col,title) in enumerate(zip(axs.flat,metrics,titles)):
  for m,(c,mk,ls) in styles.items():
   v=s[s.method==m].set_index('dist').reindex(['t(5)','t(10)','t(15)','t(20)','N(0,1)'])[col]
   if not extra:assert v.between(*lims[i]).all()
   a.plot(range(5),v,color=c,marker=mk,ls=ls,lw=1.2,ms=4.8 if m=='GFPOP' else 4,mew=.8,mfc='white' if m=='FPOP' else c,label=m)
  a.set_xlim(-.19,4.19);a.set_xticks(range(5),[r'$t_5$',r'$t_{10}$',r'$t_{15}$',r'$t_{20}$',r'$N$']);a.tick_params(labelbottom=i>=3 or extra)
  if not extra:
   a.set_yticks(ticks[i]);a.set_ylim(lims[i]);a.yaxis.set_major_formatter(FormatStrFormatter('%.3f' if i==2 else '%.2f'))
  a.grid(axis='y',color='#dce2e6',lw=.42);a.set_axisbelow(True);a.set_title(title,fontsize=11,pad=7)
  a.text(-.22,1.065,'abcdef'[i],transform=a.transAxes,fontsize=11)
 fig.legend(*axs[0,0].get_legend_handles_labels(),ncol=4,loc='upper center',frameon=False,handlelength=2,handletextpad=.6,fontsize=10.5)
 fig.text(.53,.028,'Error distribution',ha='center',fontsize=11)
 fig.savefig(dest/('Figure_S3.pdf' if extra else 'Figure_2.pdf'))

