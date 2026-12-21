# R-GFPOP

**Robust Changepoint Detection for Traffic Travel-Time Analysis Using Generalized Functional Pruning**  
Wangyong Chen, Mingju Shang and Yao Hu

R-GFPOP fits alternating background and peak segments using a bounded biweight loss. The repository includes the C++ solver, Python penalty search, Monte Carlo simulations and a synthetic travel-time example. Observed traffic records are restricted.

## Quick start

Tested on Linux with Python 3.12 and GCC 14.2 (C++17).

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py quick
```

Open `outputs/quick/synthetic_fits.pdf` to compare a fixed penalty with a three-peak target. The example generates its own data.

## Reproduction

Run commands from the repository root. Results are written to `outputs/<task>/`.

| Command | Result |
| --- | --- |
| `python reproduce.py test` | Exhaustive checks on 928 short-series configurations, with and without gaps |
| `python reproduce.py replay` | Eight simulation tables and two plots from archived paths, with four seeds recomputed per noise distribution |
| `python reproduce.py full` | All 5,000 replications per setting, followed by the same summaries and checks |
| `python reproduce.py figures` | Figures 1–7 using the reference summary and pdfLaTeX (standalone, PGF/TikZ, Latin Modern) |
| `python reproduce.py calls` | Minimum, mean and maximum solver calls for squared loss and caps of two and three scale units, respectively |
| `python reproduce.py gfpop` | Comparison with the R implementation (requires Rscript and gfpop 1.1.2) |

Allow 250 MiB per simulation task. Set `RGFPOP_WORKERS` to change the default of four worker processes for `full` and `calls`.

[Simulation settings and output definitions](METHODS.md) · [BibTeX](citation.bib)
