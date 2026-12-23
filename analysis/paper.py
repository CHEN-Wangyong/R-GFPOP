"""Compute manuscript table entries from run outputs and check printed precision."""
from pathlib import Path
import re, csv
import pandas as pd
import numpy as np
from collections import defaultdict

paper = Path(__file__).resolve().parents[1] / 'paper'
dest = Path('paper')
dest.mkdir(exist_ok=True)
def read(name, keys):
    return pd.read_csv(name+'.csv').set_index(keys.split())
g = read('summary','dist scenario method')
a = read('paired_jaccard','dist scenario')
m = read('matched','dist graph free method')
h = read('short','dist scenario method')
p = read('penalty_metrics','dist multiplier')
o = read('peak_overlap','dist multiplier')
G,R='GFPOP','R-GFPOP(3)'
D=['N(0,1)','t(5)']
factors=[0.5,1.0,1.5,2.0]
scenarios=['baseline','heights','widths','two','spikes','ma1','joint']
known=['known','ma1_known','joint_known']
penalties=['penalty0.5','baseline','penalty1.5','penalty2.0']
tables=defaultdict(list)
def row(name,label,values):
    tables[str(name)].append([label,*values])

for group in [scenarios[:6],known[:2]]:
    for d in D:
        for s in group:
            r=a.loc[(d,s)]
            row(1,d+' '+s,[r.F_GFPOP,r.F_RGFPOP3,r.J_GFPOP,r.J_RGFPOP3])
for graph,free in [('baseline','baseline'),('baseline','matched'),('penalty2.0','baseline')]:
    for method in [G,R]:
        row(2,' '.join([graph,free,method]),[x for d in D for x in m.loc[(d,graph,free,method)]])
for d in D:
    for k in factors:
        v=p.loc[(d,k)]
        w=o.loc[(d,k)]
        row(3,d+' '+str(k),[v.under,v.CRN,v.over,v.F,w.mean_J,v.null_any])
        row('S4',d+' '+str(k),[v.TPR,v.FDR]+([] if k==1 else [v.delta_F,v.paired_SE,w.delta_J_vs_B,w.paired_SE]))
    for method in [G,R]:
        for k in [6,7,8]:
            s='target'+str(k)
            key=(d,s,method)
            r=h.loc[key]
            f=g.loc[key]
            j=a.loc[(d,s),'J_GFPOP' if method==G else 'J_RGFPOP3']
            row(4,' '.join(key),[r['0']/5000,r.iloc[2:].sum()/5000,f.crn,f.fscore1,j])
    for k in [6,7,8]:
        for method in ([G,'R-GFPOP(2)',R] if k==7 else [G,R]):
            key=(d,'target'+str(k),method)
            r=h.loc[key]
            row('S3',' '.join(key),[r['0'],r['1'],r.iloc[2:].sum(),g.loc[key,'fscore1']])
for s in penalties+known+scenarios[1:]:
    row('S1',s,[a.loc[(d,s),col] for d in D for col in ['F_GFPOP','F_RGFPOP3','F_difference','F_paired_mcse']])
for scale in ['nullM','nullK']:
    for k in factors:
        s=scale+str(k)
        row('S2',s,[1-g.loc[(d,s,method),'crn'] for d in D for method in [G,R]])
for s in scenarios+[penalties[i] for i in [0,2,3]]+known+['target6','target7','target8']:
    row('S5',s,[a.loc[(d,s),col] for d in D for col in ['J_GFPOP','J_RGFPOP3','J_difference','J_paired_mcse']])

heads={'1':'F_G F_R J_G J_R','2':'normal_delta normal_se t5_delta t5_se',
'3':'under correct over F J null_any','4':'attained short2plus correct F J',
'S1':'normal_G normal_R normal_diff normal_se t5_G t5_R t5_diff t5_se',
'S2':'normal_G normal_R t5_G t5_R','S3':'short0 short1 short2plus F',
'S4':'TPR FDR deltaF seF deltaJ seJ'}
heads['S5']=heads['S1']
errors=[]
for name, rows in sorted(tables.items()):
    lines=(paper/'tables'/('Table_'+name+'.tex')).read_text().splitlines()
    cols={'1':2,'2':3,'3':2,'4':3,'S1':1,'S2':2,'S3':3,'S4':2,'S5':1}[name]
    expected=[]
    for line in lines:
        if '&' not in line or 'midrule' in line or 'multicolumn' in line: continue
        body=' '.join(line.split('&')[cols:])
        nums=re.findall(r'[+-]?\d+\.\d+|\b\d+\b',body)
        if nums: expected.append(nums)
    assert len(rows)==len(expected),(name,len(rows),len(expected))
    with (dest/f'Table_{name}.csv').open('w',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['design']+heads[name].split())
        for (label,*values),nums in zip(rows,expected):
            assert len(nums)==len(values),(name,label,nums,values)
            for x,y in zip(values,nums):
                tol=0.5*10**(-len(y.split('.')[1])) if '.' in y else 0
                if not abs(x-float(y))<=tol+1e-12:errors.append((name,label,x,y))
            w.writerow([label]+values+['']*(len(heads[name].split())-len(values)))
    print('Table',name,sum(map(len,expected)),'reported values')
if errors: raise ValueError(errors)
print('All reported cells agree at printed precision.')
