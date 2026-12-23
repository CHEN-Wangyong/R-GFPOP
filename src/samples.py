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
