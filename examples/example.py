import numpy as np
from simulate import N, gen, mad_scale
from core import solve, target

y = gen(1307, "t(5)")
s = mad_scale(y)
for mult in (2, 3):
    h = mult * s
    f = lambda v: solve(y, v, h)
    print("Fixed penalty", f(2 * np.log(N) * s * s)[:2])
    print("Seven-peak target", target(f, N, h, 7))
y[4:8] = np.nan
print("With missing observations", solve(y, 2 * np.log(N) * s * s, 3 * s)[:2])
