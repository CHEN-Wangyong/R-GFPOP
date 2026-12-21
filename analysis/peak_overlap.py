"""Calculate interval overlap and penalty sensitivity from simulated paths."""
import csv, sys, statistics as st, math
from collections import defaultdict
def summarize(filename):
    groups = defaultdict(dict)
    factors = {'baseline':1.0,'penalty0.5':0.5,'penalty1.5':1.5,'penalty2.0':2.0}
    # Bit zero is slot 1. The first peak covers slots 11 through 20.
    truth = sum(((1<<10)-1)<<a for a in range(10,140,20))
    with open(filename,newline='') as f:
        for r in csv.DictReader(f):
            if r['method']!='R-GFPOP(3)' or r['dist'] not in ('N(0,1)','t(5)') or r['scenario'] not in factors:
                continue
            p=list(map(int,r['path'].split(',')))
            assert p[-1]==150 and len(p)%2 and len(p)==int(r['ncp'])+1 and all(a<b for a,b in zip([0]+p,p))
            fit=sum((1<<b)-(1<<a) for a,b in zip(p[::2],p[1::2]))
            g=groups[r['dist'],factors[r['scenario']]]
            assert r['seed'] not in g
            g[r['seed']]=((fit&truth).bit_count()/(fit|truth).bit_count(),len(p)==15)
    for dist in ['N(0,1)','t(5)']:
        base=groups[dist,1.]
        for k in sorted(factors.values()):
            g=groups[dist,k]
            assert len(g)==5000 and g.keys()==base.keys()
            delta=[g[i][0]-base[i][0] for i in g]
            yield dist,k,st.mean(c for j,c in g.values()),st.mean(j for j,c in g.values()),st.mean(delta),st.stdev(delta)/math.sqrt(len(g))
if __name__=='__main__':
    w=csv.writer(sys.stdout)
    w.writerow(['dist','multiplier','correct','mean_J','delta_J_vs_B','paired_SE'])
    w.writerows(summarize(sys.argv[1]))
