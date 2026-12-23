import numpy as np
from simulate import N, gen, mad_scale
from functools import lru_cache
from multiprocessing import Pool
import os
from core import solve, target


def count(arg):
    i, d = arg
    y = gen(i, d)
    s = mad_scale(y)
    ret = []
    for h in [np.ptp(y) + 1, 2 * s, 3 * s]:
        f = lru_cache(None)(lambda b: solve(y, b, h))
        target(f, N, h, 7)
        ret.append(f.cache_info().misses)
    return ret


if __name__ == "__main__":
    with Pool(int(os.getenv("RGFPOP_WORKERS", "4"))) as pool:
        a = np.array(
            pool.map(
                count,
                [
                    (i, d)
                    for i in range(1, 5001)
                    for d in ["t(5)", "t(10)", "t(15)", "t(20)", "N(0,1)"]
                ],
                chunksize=10,
            )
        )
        print(a.min(0), a.mean(0), a.max(0))
        np.testing.assert_array_equal(a.mean(0).round(2), [4.65, 4.75, 4.58])
