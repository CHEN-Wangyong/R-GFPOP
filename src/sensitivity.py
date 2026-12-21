from pathlib import Path
import pandas as pd
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "code")
x = pd.read_csv(
    root / "raw.csv",
    usecols=[
        "seed",
        "dist",
        "scenario",
        "method",
        "ncp",
        "crn",
        "fscore1",
        "fdr1",
        "tpr1",
    ],
)
x = x[x.method == "R-GFPOP(3)"]
rows = []
for d in ["t(5)", "N(0,1)"]:
    t = x[x.dist == d].set_index(["scenario", "seed"]).sort_index()
    base = t.loc["baseline"]
    for k, name in zip(
        [0.5, 1.0, 1.5, 2.0], ["penalty0.5", "baseline", "penalty1.5", "penalty2.0"]
    ):
        u = t.loc[name]
        q = t.loc["nullM" + str(k)]
        assert (
            u.index.equals(base.index)
            and q.index.equals(u.index)
            and list(u.index) == list(range(1, 5001))
        )
        assert ((u.ncp == 14) == u.crn).all() and ((q.ncp == 0) == q.crn).all()
        z = u.fscore1 - base.fscore1
        rows.append(
            [
                d,
                k,
                u.crn.mean(),
                (u.ncp < 14).mean(),
                (u.ncp > 14).mean(),
                u.tpr1.mean(),
                u.fdr1.mean(),
                u.fscore1.mean(),
                z.mean(),
                z.sem(),
                (q.ncp > 0).mean(),
            ]
        )
a = pd.DataFrame(
    rows,
    columns="dist multiplier CRN under over TPR FDR F delta_F paired_SE null_any".split(),
)
a.to_csv("penalty_metrics.csv", index=False)
print(a.round(5).to_string(index=False))
