"""Synthetic 2-minute travel times. All levels, times and gaps are artificial."""

import numpy as np
from core import solve, target, sol
from functools import lru_cache


def generate(seed=20261219):
    rng = np.random.default_rng(seed)
    values = []
    for day in range(30):
        level = np.full(720, 135.0)
        for start, width, height in [(233, 36, 73), (371, 22, 40), (537, 51, 97)]:
            i = start + rng.integers(-9, 10)
            level[i : i + width] += height + rng.normal(0, 4)
        y = level + 6 * rng.standard_t(5, 720)
        y[rng.choice(720, 4, replace=False)] += 92
        y[rng.random(720) < 0.025] = np.nan
        y[303:310] = np.nan
        values.append(y)
    return np.concatenate(values)


a = generate()
np.savetxt("synthetic_seconds.csv", a, header="travel_time_s", comments="")
import pandas as pd
from itertools import groupby


def mad(x):
    return 1.4826 * np.median(abs(x - np.median(x)))


def window(d, h=4):
    return a[(d - 1) * 720 + h * 30 : d * 720 + h * 30]


sc = [
    mad(np.diff(y[np.isfinite(y)]) / np.sqrt(2))
    for y in map(window, range(1, 24))
    if np.isfinite(y).sum() >= 612
]
s = np.median(sc)
b = 2 * np.log(720) * s * s
print(s, b, len(sc))


def J(x, y):
    return (x & y).sum() / (x | y).sum() if (x | y).any() else 1.0


out = []
diag = []
levels = [[], []]
prev = []
for d in range(24, 30):
    masks = {}
    y0 = window(d)
    obs = np.isfinite(y0)
    pr = np.zeros(720)
    sol(720, y0.ctypes.data, b, 3 * s, None, pr.ctypes.data, None)
    prev.append(pr)
    for r in pd.read_csv("config.csv").itertuples():
        y = window(d, r.hour)
        h = r.cap * s if np.isfinite(r.cap) else np.nanmax(y) - np.nanmin(y) + 1
        fits = {}

        def fit(v):
            result = solve(y, v, h)
            fits[result[0]] = result
            return result

        p = target(fit, 720, h, r.target) if r.target else fit(b * r.mult)[0]
        lens = np.diff([0] + list(map(int, p.split(","))))
        m = np.repeat(np.arange(len(lens)) % 2, lens).astype(bool)
        masks[r.id] = m
        q = masks["K3" if r.target else "B"]
        ix = (5 - r.hour) * 30
        u = m[ix : ix + 660]
        v = q[30:690]
        o = obs[30:690]
        out.append(
            [
                d,
                r.id,
                len(lens) // 2,
                2 * m.sum(),
                J(m, q) if r.hour == 4 else J(u, v),
                J(u[o], v[o]),
                J(u, v),
            ]
        )
        if r.id in ["B", "K3"]:
            z = fits[p][2]
            levels[int(r.target > 0)].append(z)
            if d == 28:
                print(r.id, p, z[np.cumsum(lens) - 1])
            if r.target:
                e = y - z
                good = obs[1:] & obs[:-1] & (m[1:] == m[:-1])
                t = masks["B"]
                diag.append(
                    [
                        d,
                        720 - obs.sum(),
                        2 * max(len(list(g)) for k, g in groupby(obs) if not k),
                        mad(e[obs]),
                        np.corrcoef(e[:-1][good], e[1:][good])[0, 1],
                        t.sum() * 2,
                        m.sum() * 2,
                        (m & t).sum() * 2,
                        J(m, t),
                        2 * ((m ^ t) & obs).sum(),
                    ]
                )
df = pd.DataFrame(out, columns="day id peaks minutes J obs22 all22".split())
df.to_csv("synthetic_sensitivity.csv", index=False)
t = pd.DataFrame(diag, columns="day missing gap MAD corr B K shared J disagree".split())
print(t.round(4))
t.to_csv("synthetic_diagnostics.csv", index=False)
print(
    df.groupby("id")
    .agg(
        {
            "peaks": ["min", "max"],
            "minutes": ["min", "max"],
            "J": ["min", "max", "median"],
            "obs22": ["min", "max"],
        }
    )
    .round(3)
)
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

plt.rcParams.update(
    {
        "font.family": ["Liberation Serif", "DejaVu Serif"],
        "font.size": 13,
        "pdf.fonttype": 42,
    }
)


def clock(t):
    return "%02d:00" % ((4 + int(t) // 30) % 24)


def ticks(ax, step):
    ticks = np.arange(0, 720, step)
    ax.set_xticks(ticks, [clock(t) for t in ticks], rotation=35 if step == 120 else 0)
    ax.set_xlabel("Time")


fig, axes = plt.subplots(2, 3, figsize=(10, 6.8), layout="constrained")
for i, ax in enumerate(axes.flat):
    ax.plot(
        np.arange(1, 720), prev[i][1:] - 1, color="crimson", lw=1, label="Provisional"
    )
    ax.plot([0, 719], [0, 719], "k-", lw=0.9, label="Current time")
    ticks(ax, 120)
    ax.set_yticks(np.arange(0, 720, 120), [clock(t) for t in range(0, 720, 120)])
    ax.set_ylabel("Provisional boundary")
    ax.set_xlabel(f"Time\n({chr(97+i)}) Synthetic days {24+i} to {25+i}")
    if i == 0:
        ax.legend(loc="lower right", fontsize=11)
fig.savefig("synthetic_boundaries.pdf")
for num in [9, 10]:
    fig, axes = plt.subplots(2, 1, figsize=(9, 4.9), layout="constrained")
    for j, ax in enumerate(axes):
        if num == 9:
            ax.scatter(
                range(720), window(28), s=6, color=".68", label="Simulated values"
            )
            z = levels[j][4]
            ax.hlines(
                z,
                np.arange(720),
                np.arange(1, 721),
                colors="black",
                lw=1.7,
                label="Segment level",
            )
            ax.set_ylabel("Travel time (s)")
            ax.margins(y=0.18)
            if j == 0:
                ax.legend(loc="upper left", frameon=False, fontsize=11)
        else:
            im = ax.imshow(
                levels[j],
                interpolation="none",
                aspect="auto",
                origin="lower",
                extent=[0, 720, 23.5, 29.5],
                vmin=125,
                vmax=250,
                cmap=LinearSegmentedColormap.from_list(
                    "orange", ["#fff2de", "#ffcf82", "#ee7800"]
                ),
            )
            ax.set_yticks(range(24, 30), [str(i) for i in range(24, 30)])
            ax.set_ylabel("Synthetic day")
            fig.colorbar(im, ax=ax, label="Travel time (s)")
        ax.set_xlim(0, 720)
        ticks(ax, 60)
        ax.set_xlabel(
            "Time\n" + ["(a) Fit selected by penalty", "(b) Fit with target $K^*=3$"][j]
        )
    fig.savefig("synthetic_fits.pdf" if num == 9 else "synthetic_profiles.pdf")
for d in range(24, 30):
    y = window(d)
    f = lru_cache(None)(lambda v: solve(y, v, 3 * s))
    target(f, 720, 3 * s, 3)
    print(d, f.cache_info().misses)
