import pandas as pd, numpy as np

x = pd.read_csv("raw.csv")
by = ["dist", "scenario", "method"]
assert not x.duplicated(by + ["seed"]).any()
g = x.groupby(by)
assert (g.size() == 5000).all() and len(g) == 127
a = g.mean(numeric_only=True).drop(columns="seed")
a["median"] = g.scale.median()
a["setting"] = a.index.get_level_values(1).map({"baseline": "U", "target7": "T"})
a.to_csv("summary.csv")
g.sem(numeric_only=True).drop(columns="seed").to_csv("mcse.csv")
p = x.pivot(
    index=["dist", "scenario", "seed"],
    columns="method",
    values=["fscore1", "fscore0", "tpr1", "fdr1", "ncp"],
)
r = p.xs("R-GFPOP(3)", level=1, axis=1) - p.xs("GFPOP", level=1, axis=1)
z = r.groupby(level=[0, 1])
z.mean().join(z.sem().add_suffix("_se")).dropna().to_csv("differences.csv")
rows = []
for d in ["t(5)", "N(0,1)"]:
    for c, m in [
        ("baseline", "baseline"),
        ("baseline", "matched"),
        ("penalty2.0", "baseline"),
    ]:
        for j, k in [("GFPOP", "FPOP"), ("R-GFPOP(3)", "R-FPOP(3)")]:
            v = p.loc[(d, c), ("fscore1", j)] - p.loc[(d, m), ("fscore1", k)]
            rows.append([d, c, m, j, v.mean(), v.sem()])
pd.DataFrame(rows, columns="dist graph free method delta se".split()).to_csv(
    "matched.csv", index=False
)
u = x[x.scenario.str.startswith("target")].copy()
u["short"] = u.scenario.str[-1].astype(int) - u.ncp // 2
assert u.short.min() >= 0
u.groupby(by + ["short"]).size().unstack(fill_value=0).to_csv("short.csv")
print(len(x), "rows in", len(g), "groups")
