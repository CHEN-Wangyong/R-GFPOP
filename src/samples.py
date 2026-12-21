import numpy as np
from simulate import N, gen, mad_scale

with open("inputs.txt", "w") as f:

    def emit(gr, y, b, h):
        print(gr, float(b), float(h), *map(float, y), file=f)

    for d in ["t(5)", "N(0,1)"]:
        for i in range(1, 5001):
            y = gen(i, d)
            s = mad_scale(y)
            emit(d, y, 2 * np.log(N) * s**2, 3 * s)
    for y in [
        [0, 10, 0, 10, 0],
        [0, 0, 0, 0, 0],
        [0, 1, 0, 1, 0],
        [1, 0, 1, 0, 1],
        [3, 0, 1, 0, 3],
        [1, 1, 3, 3, 1, 1],
        [1, 9, 1, 2, 1, 9, 1],
    ]:
        for b in [0, 0.5, 1, 2]:
            emit("ties", y, b, 1)
    rng = np.random.default_rng(265126642)
    for i in range(300):
        n = 5 + i % 4
        y = rng.normal(size=n)
        if i % 3 == 0:
            y[2] += 8
        for b in [0.0, 0.35, 1.2]:
            emit("short", y, b, 1.5)
