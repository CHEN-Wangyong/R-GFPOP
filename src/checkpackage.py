import numpy as np
from simulate import N, gen, mad_scale
from core import solve, target
import pandas as pd

rows = []
for line in open("matched.txt"):
    i, _, p, q, loss, valid, *rest = line.split()
    i = int(i)
    if i > 10000:
        continue
    d = "t(5)" if i <= 5000 else "N(0,1)"
    y = gen((i - 1) % 5000 + 1, d)
    s = mad_scale(y)
    b = 2 * np.log(N) * s**2
    z, v, *_ = solve(y, b, 3 * s)
    assert valid == "TRUE"
    rows.append(
        [
            i,
            d,
            z,
            int(z != p),
            int(float(loss) + b * (p.count(",") // 2) > v + 1e-7),
            int(abs(float(loss) - float(q)) > 1e-7),
        ]
    )
t = pd.DataFrame(rows, columns="id dist path diff higher mismatch".split())
print(t.groupby("dist")[["diff", "higher", "mismatch"]].sum())
t.to_csv("comparison.csv", index=False)
assert sorted(t.id) == list(range(1, 10001))
