import numpy as np, csv, os
from functools import lru_cache
from multiprocessing import Pool
from core import solve, target
import sys

N = 150
TRUE_CP = np.arange(10, 150, 10, dtype=int)  # segment-end convention in returned paths
MU = np.repeat(np.array([0, 1] * 7 + [0], float), 10)
SIGMA = 0.4
MAD_CONST = 1.482602218505602


def mad_scale(y):
    x = np.diff(y) / np.sqrt(2.0)
    med = np.median(x)
    return MAD_CONST * np.median(np.abs(x - med))


def gen(seed, dist):
    rng = np.random.default_rng(seed)
    if dist == "N(0,1)":
        e = rng.normal(size=N)
    else:
        df = int(dist[dist.index("(") + 1 : dist.index(")")])
        e = np.sqrt((df - 2.0) / df) * rng.standard_t(df, size=N)
    return MU + SIGMA * e


def clean_cp(path):
    p = np.asarray(path, dtype=int)
    # returned reverse path [n,...,0]; remove endpoints, sort ascending
    return np.sort(p[(p > 0) & (p < N)])


def calc(y, truth, path):
    assert path[0] == 150 and path[-1] == 0 and np.all(np.diff(path) < 0)
    cp = clean_cp(path)
    k = len(truth)
    kh = len(cp)
    rec = dict(ncp=kh, crn=int(k == kh))
    for z in (0, 1):
        i = j = tp = 0
        while i < k and j < kh:
            if cp[j] < truth[i] - z:
                j += 1
            elif cp[j] > truth[i] + z:
                i += 1
            else:
                i += 1
                j += 1
                tp += 1
        for key, v in [
            ("tpr", tp / k if k else int(kh == 0)),
            ("fdr", 1 - tp / kh if kh else 0.0),
            ("fscore", 2 * tp / (k + kh) if k + kh else 1.0),
        ]:
            rec[key + str(z)] = v
    return rec


def work(item):
    seed, dist = item
    y0 = gen(seed, dist)
    e = (y0 - MU) / 0.4
    out = []

    def group(name, y, mu, scale=None, mult=1.0):
        sh = mad_scale(y) if scale is None else scale
        b = 2 * np.log(N) * sh**2 * mult
        truth = np.flatnonzero(np.diff(mu)) + 1

        def row(label, p, pen):
            cp = list(map(int, p.split(",")))
            rec = calc(y, truth, cp[::-1] + [0])
            for z in (0, 1):
                rec["fpr" + str(z)] = (
                    len(cp) - 1 - round(rec["tpr" + str(z)] * len(truth))
                ) / (149 - len(truth))

            def pairs(c):
                v = np.diff([0] + c)
                return v @ (v - 1)

            ri = 1 - (
                pairs(cp) + pairs([*truth, N]) - 2 * pairs(sorted(set(cp) | set(truth)))
            ) / (N * (N - 1))
            lens = np.diff([0] + cp)
            fit = np.repeat(np.add.reduceat(y, [0] + cp[:-1]) / lens, lens)
            out.append(
                dict(
                    seed=seed,
                    dist=dist,
                    scenario=label,
                    method=method,
                    scale=sh,
                    pen=pen,
                    ri=ri,
                    mse=np.mean((fit - mu) ** 2),
                    path=p,
                    **rec
                )
            )

        for method in (
            ["FPOP", "R-FPOP(3)", "GFPOP", "R-GFPOP(3)", "R-GFPOP(2)"]
            if name == "baseline"
            else ["GFPOP", "R-GFPOP(3)"]
        ):
            cap = (
                (2 if "(2)" in method else 3) * sh
                if method.startswith("R-")
                else np.ptp(y) + 1
            )
            free = "G" not in method
            f = lru_cache(None)(lambda v: solve(y, v, cap, free))
            if "(2)" not in method:
                row(name, f(b)[0], b)
            if name == "baseline":
                extra = dist in ("t(5)", "N(0,1)")
                if free:
                    if extra:
                        row("matched", f(b / 2)[0], b / 2)
                else:
                    for k in ([7, 6, 8] if extra and "(2)" not in method else [7]):
                        row("target" + str(k), target(f, N, cap, k), "")

    group("baseline", y0, MU)
    if dist in ("t(5)", "N(0,1)"):
        for m in (0.5, 1.5, 2.0):
            group("penalty" + str(m), y0, MU, None, m)
        group("known", y0, MU, 0.4)
        for m in (0.5, 1.0, 1.5, 2.0):
            for known in (False, True):
                group(
                    ("nullK" if known else "nullM") + str(m),
                    y0 - MU,
                    np.zeros(N),
                    0.4 if known else None,
                    m,
                )
        heights = np.array([0.6, 1.4, 0.8, 1.2, 1.0, 0.7, 1.3])
        widths = np.array([6, 12, 14, 8, 10, 7, 13])

        def peaks(h, w):
            vals = np.zeros(15)
            vals[1::2] = h
            lens = np.full(15, 10)
            lens[1::2] = w
            return np.repeat(vals, lens)

        prev = np.random.default_rng(400000 + seed)
        x = prev.normal() if dist == "N(0,1)" else np.sqrt(0.6) * prev.standard_t(5)
        ma = (e + 0.5 * np.r_[x, e[:-1]]) / np.sqrt(1.25)
        loc = prev.choice(N, 3, replace=False)
        spike = e.copy()
        spike[loc] += prev.choice([-8.0, 8.0], 3)
        few = np.zeros(N)
        few[30:45] = 1
        few[91:111] = 1
        for name, mu, err in [
            ("heights", peaks(heights, 10), e),
            ("widths", peaks(1, widths), e),
            ("ma1", MU, ma),
            ("joint", peaks(heights, widths), ma),
            ("null", np.zeros(N), e),
            ("two", few, e),
            ("spikes", MU, spike),
        ]:
            y = mu + 0.4 * err
            if name != "null":
                group(name, y, mu)
            if name in ("ma1", "joint"):
                group(name + "_known", y, mu, 0.4)
    return out


if __name__ == "__main__":
    with Pool(int(os.getenv("RGFPOP_WORKERS", "4"))) as pool, open("raw.csv", "w") as o:
        for i, rows in enumerate(
            pool.imap(
                work,
                (
                    (s, d)
                    for s in range(1, int(sys.argv[1]) + 1)
                    for d in ("t(5)", "N(0,1)", "t(10)", "t(15)", "t(20)")
                ),
                chunksize=5,
            )
        ):
            if not i:
                w = csv.DictWriter(o, fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            if i % 1000 == 0:
                print(i, flush=True)
