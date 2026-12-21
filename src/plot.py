from pathlib import Path
import matplotlib as mpl, matplotlib.pyplot as plt, pandas as pd

mpl.rcParams["pdf.fonttype"] = 42
BASE = Path(".")
DISTS = ["t(5)", "t(10)", "t(15)", "t(20)", "N(0,1)"]


YLIMS_TICKS = {
    "U": {
        "crn": ((0.38, 0.84), [0.4, 0.5, 0.6, 0.7, 0.8], "%.1f"),
        "ri": ((0.948, 0.994), [0.95, 0.96, 0.97, 0.98, 0.99], "%.2f"),
        "mse": ((0.046, 0.075), [0.05, 0.06, 0.07], "%.2f"),
        "tpr0": ((0.66, 0.79), [0.68, 0.72, 0.76], "%.2f"),
        "fscore0": ((0.69, 0.765), [0.70, 0.72, 0.74, 0.76], "%.2f"),
        "fdr0": ((0.215, 0.305), [0.22, 0.24, 0.26, 0.28, 0.30], "%.2f"),
        "fpr0": ((0.020, 0.038), [0.02, 0.03, 0.04], "%.2f"),
        "tpr1": ((0.815, 0.94), [0.82, 0.86, 0.90, 0.94], "%.2f"),
        "fscore1": ((0.85, 0.91), [0.85, 0.87, 0.89, 0.91], "%.2f"),
        "fdr1": ((0.068, 0.175), [0.08, 0.10, 0.12, 0.14, 0.16], "%.2f"),
        "fpr1": ((0.006, 0.023), [0.008, 0.012, 0.016, 0.020], "%.3f"),
    },
    "T": {
        "crn": ((0.985, 1.0005), [0.985, 0.990, 0.995, 1.000], "%.3f"),
        "ri": ((0.988, 0.993), [0.988, 0.990, 0.992], "%.3f"),
        "mse": ((0.0425, 0.057), [0.045, 0.050, 0.055], "%.3f"),
        "tpr0": ((0.70, 0.782), [0.70, 0.72, 0.74, 0.76, 0.78], "%.2f"),
        "fscore0": ((0.70, 0.782), [0.70, 0.72, 0.74, 0.76, 0.78], "%.2f"),
        "fdr0": ((0.218, 0.298), [0.22, 0.24, 0.26, 0.28], "%.2f"),
        "fpr0": ((0.0225, 0.0315), [0.024, 0.026, 0.028, 0.030], "%.3f"),
        "tpr1": ((0.882, 0.931), [0.89, 0.90, 0.91, 0.92, 0.93], "%.2f"),
        "fscore1": ((0.882, 0.931), [0.89, 0.90, 0.91, 0.92, 0.93], "%.2f"),
        "fdr1": ((0.068, 0.118), [0.07, 0.08, 0.09, 0.10, 0.11], "%.2f"),
        "fpr1": ((0.0070, 0.0123), [0.007, 0.008, 0.009, 0.010, 0.011, 0.012], "%.3f"),
    },
}

METRICS_TOP = [
    ("crn", "CRN", "CRN"),
    ("ri", "Rand Index", "Rand Index"),
    ("mse", "MSE", "MSE"),
]
METRICS_Z0 = [
    ("tpr0", "TPR (Z = 0)", "TPR"),
    ("fscore0", "F-score (Z = 0)", "F-score"),
    ("fdr0", "FDR (Z = 0)", "FDR"),
    ("fpr0", "FPR (Z = 0)", "FPR"),
]
METRICS_Z1 = [
    ("tpr1", "TPR (Z = 1)", "TPR"),
    ("fscore1", "F-score (Z = 1)", "F-score"),
    ("fdr1", "FDR (Z = 1)", "FDR"),
    ("fpr1", "FPR (Z = 1)", "FPR"),
]


from matplotlib.ticker import FormatStrFormatter

mpl.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["Liberation Serif", "DejaVu Serif"],
        "font.size": 14,
        "axes.labelsize": 14,
        "axes.titlesize": 15,
        "xtick.labelsize": 13.8,
        "ytick.labelsize": 13.8,
        "legend.fontsize": 14,
        "lines.linewidth": 1.35,
        "lines.markersize": 4.5,
    }
)
summary = pd.read_csv("summary.csv")
styles = {
    "FPOP": ("#1f77b4", "o", "-"),
    "R-FPOP(3)": ("#ff7f0e", "s", "--"),
    "GFPOP": ("#2ca02c", "^", "-"),
    "R-GFPOP(3)": ("#d62728", "o", "-"),
    "R-GFPOP(2)": ("#ff7f0e", "s", "--"),
}
for setting, methods, i in [
    ("U", ["FPOP", "R-FPOP(3)", "GFPOP", "R-GFPOP(3)"], 6),
    ("T", ["GFPOP", "R-GFPOP(2)", "R-GFPOP(3)"], 7),
]:
    fig, axs = plt.subplots(3, 4, figsize=(11.2, 8.0), layout="constrained")
    for ax, (metric, title, ylabel) in zip(
        [axs.ravel()[j] for j in [0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11]],
        METRICS_TOP + METRICS_Z0 + METRICS_Z1,
    ):
        for method in methods:
            values = (
                summary[(summary.setting == setting) & (summary.method == method)]
                .set_index("dist")
                .reindex(DISTS)[metric]
            )
            col, m, ls = styles[method]
            ax.plot(DISTS, values, color=col, marker=m, ls=ls, label=method)
        (l, h), ticks, fmt = YLIMS_TICKS[setting][metric]
        minv = summary[(summary.setting == setting) & summary.method.isin(methods)][
            metric
        ].min()
        maxv = summary[(summary.setting == setting) & summary.method.isin(methods)][
            metric
        ].max()
        step = ticks[1] - ticks[0]
        while ticks[0] > minv + step * 0.45:
            ticks.insert(0, round(ticks[0] - step, 6))
        while ticks[-1] < maxv - step * 0.45:
            ticks.append(round(ticks[-1] + step, 6))
        if len(ticks) > 6:
            ticks = ticks[::2]
        ax.set_ylim(
            min(l, minv - 0.05 * (h - l), min(ticks)),
            max(h, maxv + 0.05 * (h - l), max(ticks)),
        )
        ax.set_yticks(ticks)
        ax.yaxis.set_major_formatter(FormatStrFormatter(fmt))
        ax.set_title(title, pad=5)
        ax.set_ylabel(ylabel, labelpad=5)
        ax.tick_params(axis="x", rotation=25, direction="out", length=3.5)
        ax.tick_params(axis="y", direction="out", length=3.5)
        ax.grid(False)
    axs[0, 3].axis("off")
    h, l = axs.ravel()[0].get_legend_handles_labels()
    axs[0, 3].legend(h, l, loc="center", frameon=False)
    fig.savefig(BASE / f"simulation_{setting}.pdf", bbox_inches="tight")
    plt.close(fig)
