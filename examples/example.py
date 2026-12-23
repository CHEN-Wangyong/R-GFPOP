"""Compare fixed-penalty and peak-limited fits on a simulated signal."""
import numpy as np
from simulate import N, gen, mad_scale
from core import solve, target

y = gen(1307, "t(5)")
scale = mad_scale(y)
penalty = 2 * np.log(N) * scale * scale

for multiplier in (2, 3):
    cutoff = multiplier * scale

    def fit(beta):
        return solve(y, beta, cutoff)

    ends, cost, _, _ = fit(penalty)
    print(f"R-GFPOP({multiplier}) at B, segment ends {ends}, objective {cost:.4f}")
    print("RSA with at most seven peaks, segment ends", target(fit, N, cutoff, 7))

# Keep the original penalty and cutoff while masking observations 5 through 8.
masked = y.copy()
masked[4:8] = np.nan
ends, cost, _, _ = solve(masked, penalty, 3 * scale)
print(f"R-GFPOP(3) at B with missing observations, segment ends {ends}, objective {cost:.4f}")
