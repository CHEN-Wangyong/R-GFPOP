import typography
from pathlib import Path
import matplotlib as mpl, matplotlib.pyplot as plt, pandas as pd

mpl.rcParams["pdf.fonttype"] = 42
BASE = Path(".")
DISTS = ["t(5)", "t(10)", "t(15)", "t(20)", "N(0,1)"]


YLIMS_TICKS = {
    "U": {
        "crn": ((0.38, 0.84), [0.4, 0.5, 0.6, 0.7, 0.8], "%.1f"),
        "ri": ((0.948, 0.994), [0.95, 0.96, 0.97, 0.98, 0.99], "%.2f"),
        "mse": ((0.046, 0.075), [0.05, 0.06, 0.07], "%.2f"),
        "tpr0": ((0.66, 0.79), [0.68, 0.72, 0.76], "%.2f"),
        "fscore0": ((0.69, 0.765), [0.70, 0.72, 0.74, 0.76], "%.2f"),
        "fdr0": ((0.215, 0.305), [0.22, 0.24, 0.26, 0.28, 0.30], "%.2f"),
        "fpr0": ((0.020, 0.038), [0.02, 0.03, 0.04], "%.2f"),
        "tpr1": ((0.815, 0.94), [0.82, 0.86, 0.90, 0.94], "%.2f"),
        "fscore1": ((0.85, 0.91), [0.85, 0.87, 0.89, 0.91], "%.2f"),
        "fdr1": ((0.068, 0.175), [0.08, 0.10, 0.12, 0.14, 0.16], "%.2f"),
        "fpr1": ((0.006, 0.023), [0.008, 0.012, 0.016, 0.020], "%.3f"),
    },
    "T": {
        "crn": ((0.985, 1.0005), [0.985, 0.990, 0.995, 1.000], "%.3f"),
        "ri": ((0.988, 0.993), [0.988, 0.990, 0.992], "%.3f"),
        "mse": ((0.0425, 0.057), [0.045, 0.050, 0.055], "%.3f"),
        "tpr0": ((0.70, 0.782), [0.70, 0.72, 0.74, 0.76, 0.78], "%.2f"),
        "fscore0": ((0.70, 0.782), [0.70, 0.72, 0.74, 0.76, 0.78], "%.2f"),
        "fdr0": ((0.218, 0.298), [0.22, 0.24, 0.26, 0.28], "%.2f"),
        "fpr0": ((0.0225, 0.0315), [0.024, 0.026, 0.028, 0.030], "%.3f"),
        "tpr1": ((0.882, 0.931), [0.89, 0.90, 0.91, 0.92, 0.93], "%.2f"),
        "fscore1": ((0.882, 0.931), [0.89, 0.90, 0.91, 0.92, 0.93], "%.2f"),
        "fdr1": ((0.068, 0.118), [0.07, 0.08, 0.09, 0.10, 0.11], "%.2f"),
        "fpr1": ((0.0070, 0.0123), [0.007, 0.008, 0.009, 0.010, 0.011, 0.012], "%.3f"),
    },
}

METRICS_TOP = [
    ("crn", "CRN", "CRN"),
    ("ri", "Rand Index", "Rand Index"),
    ("mse", "MSE", "MSE"),
]
METRICS_Z0 = [
    ("tpr0", "TPR (Z = 0)", "TPR"),
    ("fscore0", "F-score (Z = 0)", "F-score"),
    ("fdr0", "FDR (Z = 0)", "FDR"),
    ("fpr0", "FPR (Z = 0)", "FPR"),
]
METRICS_Z1 = [
    ("tpr1", "TPR (Z = 1)", "TPR"),
    ("fscore1", "F-score (Z = 1)", "F-score"),
    ("fdr1", "FDR (Z = 1)", "FDR"),
    ("fpr1", "FPR (Z = 1)", "FPR"),
]


from matplotlib.ticker import FormatStrFormatter

import numpy as np
mpl.rcParams.update({'font.family':'serif','font.size':7.5,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.52,'xtick.major.width':.52,'ytick.major.width':.52,'xtick.major.size':2,'ytick.major.size':2,'xtick.major.pad':2,'ytick.major.pad':2,'legend.frameon':False})
summary=pd.read_csv('summary.csv')
styles={'FPOP':('#14877D','o','-'),'R-FPOP(3)':('#8060A6','s','--'),'GFPOP':('#28568C','^','-'),'R-GFPOP(3)':('#D65225','o','-'),'R-GFPOP(2)':('#8060A6','D','--')}
for setting,methods in [('U',list(styles)[:4]),('T',['GFPOP','R-GFPOP(2)','R-GFPOP(3)'])]:
 fig,axes=plt.subplots(3,4,figsize=(370/72,277/72))
 fig.subplots_adjust(left=.081,right=.986,bottom=.105,top=.941,hspace=.48,wspace=.57)
 axes[0,3].axis('off')
 for i,(metric,title,_) in enumerate(METRICS_TOP+METRICS_Z0+METRICS_Z1):
  ax=axes.flat[i+(i>=3)]
  vals=[]
  for m in methods:
   v=summary[(summary.setting==setting)&(summary.method==m)].set_index('dist').reindex(DISTS)[metric]
   assert np.isfinite(v).all()
   vals.extend(v)
   c,mk,ls=styles[m]
   ax.plot(range(5),v,color=c,marker=mk,ls=ls,lw=.85,ms=3.15,mew=.65,mfc='white' if m=='FPOP' else c,label=m)
  (a,b),ticks,fmt=YLIMS_TICKS[setting][metric]
  step=ticks[1]-ticks[0]
  while ticks[0]>min(vals)+step*.45:ticks.insert(0,round(ticks[0]-step,6))
  while ticks[-1]<max(vals)-step*.45:ticks.append(round(ticks[-1]+step,6))
  if len(ticks)>5:ticks=ticks[::2]
  pad=.055*max(b-a,max(vals)-min(vals))
  ax.set_yticks(ticks)
  ax.set_ylim(min(a,min(vals)-pad,min(ticks)),max(b,max(vals)+pad,max(ticks)))
  ax.yaxis.set_major_formatter(FormatStrFormatter(fmt))
  ax.set_xlim(-.23,4.23)
  ax.set_xticks(range(5),[r'$t_5$',r'$t_{10}$',r'$t_{15}$',r'$t_{20}$',r'$N$'])
  ax.tick_params(labelbottom=i>=7)
  ax.set_title(title.replace('Rand Index','Rand index').replace('Z = 0','$Z=0$').replace('Z = 1','$Z=1$'),fontsize=7.7,pad=5)
  ax.text(-.41,1.09,chr(97+i),transform=ax.transAxes,fontsize=9,weight='bold')
 axes[0,3].legend(*axes[0,0].get_legend_handles_labels(),loc='center',fontsize=7.5,handlelength=1.65,handletextpad=.55,borderpad=0)
 fig.text(.53,.012,'Noise distribution',ha='center',fontsize=8)
 fig.savefig(BASE/f'simulation_{setting}.pgf')
 plt.close(fig)
