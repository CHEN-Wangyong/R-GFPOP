# R-GFPOP

**Robust Changepoint Detection for Traffic Travel-Time Analysis Using Generalized Functional Pruning**

Wangyong Chen, Mingju Shang and Yao Hu

This repository contains the implementation and simulation code accompanying the paper.

Robust generalized functional pruning optimal partitioning (R-GFPOP) detects successive peaks in a time series under up–down constraints. It accommodates outliers and missing observations. The robust search algorithm (RSA) allows the user to specify an upper bound on the number of peaks.

The repository includes the simulation experiments reported in Section 4 and Section S1 of the supplementary material, synthetic examples and numerical checks of the implementation.

## Installation

The code was tested on Linux with Python 3.12 and GCC 14.2. A C++17 compiler is required.

From the repository root, create a virtual environment and install the Python dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The `replay`, `full` and `figures` commands require pdfLaTeX with PGF/TikZ, `standalone`, `lmodern`, `amsmath`, `geometry` and `hyperref`.

The independent comparison with `gfpop` requires R, Rcpp and `gfpop` 1.1.2. The reference computation used R 4.5.0 and Rcpp 1.0.14.

## Example

```bash
python reproduce.py quick
```

The [example](examples/example.py) illustrates peak detection with a fixed penalty, a prespecified upper bound on the number of peaks and missing observations.

## Reproducing the results

To reconstruct the simulation results from the archived Monte Carlo records, run

```bash
python reproduce.py replay
```

To repeat all simulation experiments with the original random seeds, run

```bash
python reproduce.py full
```

Both commands reproduce Tables 1–4 and S1–S5 and check the numerical results against the values reported in the paper. The complete simulation study comprises 127 settings with 5,000 replications each.

| Command | Description |
| --- | --- |
| `python reproduce.py figures` | Generate Figures 1–2, S1–S3 and S5–S7. |
| `python reproduce.py test` | Compare the implementation with exhaustive solutions for short series. |
| `python reproduce.py calls` | Calculate the number of penalized fits required by RSA. |
| `python reproduce.py gfpop` | Compare R-GFPOP with an equivalent configuration of the R package `gfpop` on 10,000 simulated series. |

Each task runs in a separate directory under `outputs/`. The simulation scripts use four worker processes by default. See [METHODS.md](METHODS.md) for the experimental settings, performance measures and output files.

To verify the integrity of the distributed files, run

```bash
sha256sum -c SHA256SUMS
```

## Data availability

All simulation data are included in this repository. The travel-time data used in Section 5 are subject to a confidentiality agreement and are not publicly available.

## Citation

If you use this code in your research, please cite the accompanying paper.

Chen, W., Shang, M., and Hu, Y. *Robust Changepoint Detection for Traffic Travel-Time Analysis Using Generalized Functional Pruning.*

A [BibTeX entry](citation.bib) is available.
