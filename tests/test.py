import numpy as np
from core import solve, target
from itertools import combinations


def oracle(y, h):
    n = len(y)
    # Every maximal block of tied levels has a common mean of some active subset.
    grid = np.unique(
        [
            np.mean(z)
            for k in range(1, n + 1)
            for z in combinations(y[np.isfinite(y)], k)
        ]
    )
    l = np.minimum((grid - y[:, None]) ** 2, h * h)
    l[np.isnan(l)] = 0
    pre = np.vstack([np.zeros(len(grid)), l.cumsum(axis=0)])
    paths = {}
    for k in range(0, n, 2):
        for cuts in combinations(range(1, n), k):
            p = cuts + (n,)
            v = pre[p[0]]
            for j, (a, b) in enumerate(zip(p, p[1:])):
                z = (
                    np.minimum.accumulate(v)
                    if j % 2 == 0
                    else np.minimum.accumulate(v[::-1])[::-1]
                )
                v = (pre[b] - pre[a]) + z
            paths[",".join(map(str, p))] = min(v)
    return paths, pre


for i, line in enumerate(open("cases.txt")):
    g, b, h, *z = line.split()
    y = np.array(z, float)
    b = float(b)
    h = float(h)
    for miss in (False, True):
        if miss:
            y[::3] = np.nan
        n = len(y)
        paths, pre = oracle(y, h)
        for beta in (0, b):
            p, u, *_ = solve(y, beta, h)
            assert (
                abs(u - min(v + beta * (k.count(",") // 2) for k, v in paths.items()))
                < 1e-7
            )
            if not miss:
                q = [-beta]
                for t in range(1, n + 1):
                    q.append(min(q[j] + beta + min(pre[t] - pre[j]) for j in range(t)))
                assert abs(solve(y, beta, h, True)[1] - q[-1]) < 1e-7
        f = lambda x: solve(y, x, h)
        for k in range(1, (n + 1) // 2):
            p = target(f, n, h, k)
            j = p.count(",") // 2
            costs = [
                min(v for a, v in paths.items() if a.count(",") == 2 * r)
                for r in range((n + 1) // 2)
            ]
            assert j <= k and abs(paths[p] - costs[j]) < 1e-7
            if j < k:
                assert (
                    max(
                        [0]
                        + [
                            (costs[k] - costs[r]) / (r - k)
                            for r in range(k + 1, len(costs))
                        ]
                    )
                    >= min((costs[r] - costs[k]) / (k - r) for r in range(k)) - 1e-7
                )
print(i + 1, "pairs passed")
