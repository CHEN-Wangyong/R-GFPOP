"""Python 3.10+. Run with the path to outputs/replay/raw.csv. No model refitting."""
from collections import defaultdict
import csv, math, statistics as st, sys
from itertools import accumulate

dist = ['N(0,1)','t(5)']
design = ['baseline','heights','widths','two','spikes','ma1','joint']
extra = ['penalty0.5','penalty1.5','penalty2.0','known','ma1_known','joint_known','target6','target7','target8']
methods = ['GFPOP','R-GFPOP(3)']

def mask(end):
    # The path contains 1-based inclusive segment ends, starting in background.
    assert end[-1]==150 and len(end)%2 and all(a<b for a,b in zip([0]+end,end))
    return sum((1<<b)-(1<<a) for a,b in zip(end[::2],end[1::2]))

def truth(s):
    if s=='two':
        return [30,45,91,111,150]
    widths=[6,12,14,8,10,7,13] if s in ('widths','joint','joint_known') else [10]*7
    return list(accumulate([10]+[x for w in widths for x in (w,10)]))

def summarize(raw):
    data=defaultdict(dict)
    ends={s:truth(s) for s in design+extra}
    masks={s:mask(v) for s,v in ends.items()}
    with open(raw,newline='') as f:
        for r in csv.DictReader(f):
            d,s,m,i=r['dist'],r['scenario'],r['method'],int(r['seed'])
            if d not in dist or m not in methods or s not in ends:continue
            p=list(map(int,r['path'].split(',')))
            assert len(p)==int(r['ncp'])+1
            pred=mask(p)
            ref=masks[s]
            j=(pred&ref).bit_count()/(pred|ref).bit_count()
            # Compare to the original Z=1 F-score. True tolerance windows are disjoint.
            hits=sum(any(abs(x-y)<=1 for y in p[:-1]) for x in ends[s][:-1])
            score=2*hits/(len(p)+len(ends[s])-2)
            assert abs(score-float(r['fscore1']))<1e-10
            g=data[d,s,m]
            assert i not in g
            g[i]=(j,score,r['scale'],r['pen'])
    for d in dist:
        for s in design+extra:
            a,b=(data[d,s,m] for m in methods)
            assert a.keys()==b.keys() and len(a)==5000
            assert all(a[i][2:]==b[i][2:] for i in a)
            row=[d,s,len(a)]
            for k in (0,1):
                diff=[b[i][k]-a[i][k] for i in sorted(a)]
                row.extend([st.mean(v[k] for v in a.values()),st.mean(v[k] for v in b.values()),st.mean(diff),st.stdev(diff)/math.sqrt(len(diff))])
            yield row
if __name__=='__main__':
    rows=list(summarize(sys.argv[1]))
    with open('paired_jaccard.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['dist','scenario','pairs']+[k+'_'+m for k in ('J','F') for m in ['GFPOP','RGFPOP3','difference','paired_mcse']])
        w.writerows(rows)
