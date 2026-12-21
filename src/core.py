import numpy as np, ctypes as c
from pathlib import Path

sol = c.CDLL(str(Path("solver.so").resolve())).solve
sol.argtypes = [
    c.c_int,
    c.c_void_p,
    c.c_double,
    c.c_double,
    c.c_void_p,
    c.c_void_p,
    c.c_void_p,
]
sol.restype = c.c_double


def solve(y, b, h, free=False):
    """Return segment ends (including n), objective, fitted levels and states."""
    y = np.ascontiguousarray(y, dtype=np.float64)
    if (
        y.ndim != 1
        or not np.isfinite(y).any()
        or np.isinf(y).any()
        or (free and np.isnan(y).any())
    ):
        raise ValueError("Invalid signal or missing values in unconstrained fit")
    if not (np.isfinite(b) and b >= 0 and np.isfinite(h) and h > 0):
        raise ValueError("Expected nonnegative penalty and positive finite cap")
    n = len(y)
    s = np.zeros(n, np.int32)
    m = np.zeros(n)
    u = (fr if free else sol)(
        n, y.ctypes.data, b, h, s.ctypes.data, m.ctypes.data, None
    )
    cp = np.flatnonzero(np.diff(s)) + 1
    assert free or s[0] == s[-1] == 0 and (np.diff(m) * np.diff(s) >= -1e-7).all()
    assert (
        abs(
            np.nansum(np.minimum((m - y) ** 2, h * h))
            + b * (len(cp) if free else len(cp) // 2)
            - u
        )
        < 1e-6
    ), (u, m)
    return ",".join(map(str, [*cp, n])), u, m, s


fr = c.CDLL(str(Path("solver.so").resolve())).freefit
fr.argtypes = sol.argtypes
fr.restype = c.c_double


def target(f, n, h, k):
    """Search the penalty path for k peaks, using the lower count if skipped."""
    if not isinstance(k, (int, np.integer)) or k < 0:
        raise ValueError("Expected a nonnegative integer target")

    def test(b):
        p, u = f(b)[:2]
        j = p.count(",") // 2
        return j, u - b * j, p

    a, A, pa = test(0.0)
    if a <= k:
        return pa
    c, C, pc = test(n * h * h + 1)
    assert c == 0
    while c < k < a:
        j, u, p = test((C - A) / (a - c))
        if j == k:
            return p
        if j in (a, c):
            return pc
        assert c < j < a
        if j > k:
            a, A, pa = j, u, p
        else:
            c, C, pc = j, u, p
    return pc
