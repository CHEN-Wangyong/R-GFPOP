"""Validate every simulated path and metric, in bounded memory."""
from pathlib import Path
import pandas as pd
ref = Path(__file__).resolve().parents[1]/'reference'/'replications.csv.gz'
def blocks(f):
    return pd.read_csv(f,chunksize=25000,float_precision='round_trip')
n=0
for x,y in zip(blocks(ref),blocks('raw.csv'),strict=True):
    pd.testing.assert_frame_equal(x[['seed','dist','scenario','method','path']],
                                  y[['seed','dist','scenario','method','path']],check_exact=True)
    pd.testing.assert_frame_equal(x,y,atol=1e-12,rtol=1e-12)
    n+=len(x)
assert n==635000
print(n,'replication records verified')

# Jaccard overlap for the additional cutoff in the seven-peak experiment.
import numpy as np
from collections import defaultdict
scores = defaultdict(dict)
truth = (np.arange(150) // 10) % 2 == 1
for frame in blocks("raw.csv"):
    selected = frame.loc[(frame.scenario == "target7") &
                         (frame.method == "R-GFPOP(2)") &
                         frame.dist.isin(["N(0,1)", "t(5)"])]
    for row in selected.itertuples():
        ends = np.array([int(i) for i in row.path.split(",")])
        lengths = np.diff(np.r_[0, ends])
        assert ends[-1] == 150 and len(ends) % 2 == 1 and np.all(lengths > 0)
        peak = np.repeat(np.arange(len(ends)) % 2 == 1, lengths)
        assert row.seed not in scores[row.dist]
        scores[row.dist][row.seed] = (peak & truth).sum() / (peak | truth).sum()
summary = []
for dist, expected in [("N(0,1)", "0.9027"), ("t(5)", "0.9252")]:
    values = scores[dist]
    assert set(values) == set(range(1, 5001))
    mean_j = np.mean(list(values.values()))
    assert f"{mean_j:.4f}" == expected
    print(f"R-GFPOP(2), target 7, {dist}, mean J = {mean_j:.4f}")
    summary.append([dist, 7, "R-GFPOP(2)", len(values), mean_j])
pd.DataFrame(summary, columns=["dist", "target", "method", "replications", "mean_J"]).to_csv(
    "target7_cutoff2.csv", index=False)
