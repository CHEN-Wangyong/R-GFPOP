from pathlib import Path
import matplotlib
from render_pgf import save_diagram
matplotlib.use("pgf")
matplotlib.rcParams.update({
    "pgf.texsystem": "pdflatex",
    "pgf.rcfonts": False,
    "pgf.preamble": r"\usepackage[T1]{fontenc}\usepackage{lmodern,amsmath}",
})
dest=Path('paper')
dest.mkdir(exist_ok=True)

import matplotlib.pyplot as plt
import pandas as pd

matplotlib.rcParams["pdf.fonttype"] = 42
DISTS = ["t(5)", "t(10)", "t(15)", "t(20)", "N(0,1)"]


YLIMS_TICKS = {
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
    ("fscore0", "$F_1$-score (Z = 0)", "$F_1$-score"),
    ("fdr0", "FDR (Z = 0)", "FDR"),
    ("fpr0", "FPR (Z = 0)", "FPR"),
]
METRICS_Z1 = [
    ("tpr1", "TPR (Z = 1)", "TPR"),
    ("fscore1", "$F_1$-score (Z = 1)", "$F_1$-score"),
    ("fdr1", "FDR (Z = 1)", "FDR"),
    ("fpr1", "FPR (Z = 1)", "FPR"),
]


from matplotlib.ticker import FormatStrFormatter

import numpy as np
matplotlib.rcParams.update({'font.family':'serif','font.size':7.5,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.52,'xtick.major.width':.52,'ytick.major.width':.52,'xtick.major.size':2,'ytick.major.size':2,'xtick.major.pad':2,'ytick.major.pad':2,'legend.frameon':False})
summary=pd.read_csv(Path('summary.csv'))
styles={'GFPOP':('#28568C','^','-'),'R-GFPOP(3)':('#D65225','o','-'),'R-GFPOP(2)':('#8060A6','D','--')}
for setting,methods in [('T',['GFPOP','R-GFPOP(2)','R-GFPOP(3)'])]:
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
   ax.plot(range(5),v,color=c,marker=mk,ls=ls,lw=.85,ms=3.15,mew=.65,mfc=c,label=m)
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
 fig.text(.53,.012,'Error distribution',ha='center',fontsize=8)
 save_diagram(fig, dest/'Figure_S2.pdf')
 plt.close(fig)
