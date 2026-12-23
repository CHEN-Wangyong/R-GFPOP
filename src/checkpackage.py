"""Compare boundaries and reconstructed objectives on 10,000 paired signals."""
import numpy as np
import pandas as pd
from simulate import N, gen, mad_scale
from core import solve

tol = 1e-7
rows = []
with open("matched.txt") as data:
    for line in data:
        i, path, loss, valid, parameters = line.split()
        i = int(i)
        if valid != "TRUE":
            raise ValueError(f"Invalid gfpop output for series {i}")
        d = "t(5)" if i <= 5000 else "N(0,1)"
        seed = (i - 1) % 5000 + 1
        y = gen(seed, d)
        s = mad_scale(y)
        b, h = 2 * np.log(N) * s**2, 3 * s
        z, _, fitted, _ = solve(y, b, h)
        ends = np.array(path.split(","), dtype=int)
        levels = np.array(parameters.split(","), dtype=float)
        widths = np.diff(np.r_[0, ends])
        if (len(ends) != len(levels) or ends[-1] != N or len(ends) % 2 != 1
                or np.any(widths <= 0) or np.isnan(levels).any()):
            raise ValueError(f"Invalid segment representation for series {i}")
        # A saturated tail may be represented by +/-Inf. Use finite levels
        # beyond the data and all finite levels, preserving order and loss.
        infinite = int(np.isinf(levels).sum())
        if infinite:
            bound = max(np.max(np.abs(y)), np.max(np.abs(levels[np.isfinite(levels)]),
                                                     initial=0.0)) + h + 1.0
            finite = np.clip(levels, -bound, bound)
            raw_loss = np.minimum((np.repeat(levels, widths) - y)**2, h**2)
            finite_loss = np.minimum((np.repeat(finite, widths) - y)**2, h**2)
            np.testing.assert_array_equal(raw_loss, finite_loss)
            levels = finite
        if np.any(np.diff(levels) * (-1)**np.arange(len(levels)-1) < -tol):
            raise ValueError(f"Order violation for series {i}")
        own = np.minimum((fitted - y)**2, h**2).sum() + b * (z.count(",") // 2)
        raw = np.minimum((np.repeat(levels, widths) - y)**2, h**2).sum()
        np.testing.assert_allclose(raw, float(loss), atol=tol, rtol=0)
        other = raw + b * (len(ends) // 2)
        delta = other - own
        if not np.isfinite(delta):
            raise ValueError(f"Nonfinite objective difference for series {i}")
        category = ("equal_cost" if abs(delta) <= tol else
                    "lower_RGFPOP" if delta > 0 else "lower_gfpop")
        rows.append([i, d, seed, z, path, own, other, path == z, delta, category, infinite])

t = pd.DataFrame(rows, columns=("id dist seed path gfpop_path objective "
                               "gfpop_objective same_boundaries delta category infinite_levels").split())
if sorted(t.id) != list(range(1, 10001)):
    raise ValueError("Missing or repeated series IDs")
t.to_csv("comparison.csv", index=False)
index = pd.MultiIndex.from_product([["t(5)", "N(0,1)"], [True, False]],
                                   names=["dist", "same_boundaries"])
counts = (t.groupby(["dist", "same_boundaries", "category"]).size()
          .unstack(fill_value=0).reindex(index=index,
          columns=["equal_cost", "lower_RGFPOP", "lower_gfpop"], fill_value=0))
counts["total"] = counts.sum(axis=1)
counts.to_csv("comparison_counts.csv")
print(counts.to_string())
np.testing.assert_array_equal(counts.to_numpy(), [
    [4893, 18, 0, 4911], [65, 24, 0, 89],
    [4983, 3, 0, 4986], [12, 2, 0, 14]])
print("Series with infinite package levels:", (t.infinite_levels > 0).sum())
print("Verified 10,000 paired fits.")
