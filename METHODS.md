# Study design and output definitions

## Estimation

The dynamic program in `src/solver.cpp` maintains piecewise quadratic costs. The constrained fit starts and ends in the background state. The level can rise at a background-to-peak transition and fall at the reverse transition. A peak incurs a single penalty on entry. The unconstrained comparator incurs a penalty per change.

In `src/core.py`, `solve(y, b, h)` uses penalty b and loss min((y − μ)², h²). A cap larger than the sample range gives the squared-loss fit. A missing value contributes zero loss on the original time grid. The unconstrained comparator requires complete input. The return values are comma-separated segment ends including n, the penalized objective, per-bin levels and per-bin state labels. An end of 10 corresponds to the Python slice y[0:10] for the first segment.

The search in `target(f, n, h, k)` calls a penalized solver f at intersections of candidate cost lines. It returns the lower-count solution when the path skips the requested count. See `examples/example.py` for both interfaces. The runner loads the compiled solver from the task directory.

## Monte Carlo study

Each seed from 1 through 5,000 generates a length-150 signal with Gaussian or variance-standardized Student noise (5, 10, 15 or 20 degrees of freedom). The baseline has seven unit peaks, 15 alternating segments of length ten and noise scale 0.4. The default scale estimate is the normalized median absolute deviation of first differences divided by √2. The baseline penalty is 2 log(n) times the estimated variance. A suffix (3) or (2) indicates the cap multiplier.

Within a seed and distribution, methods share the signal. The auxiliary random stream for the lagged innovation and spike locations uses seed + 400000. The extended designs use Gaussian and five-degree-of-freedom Student innovations. See `src/simulate.py` for exact arrays and multipliers.

| Scenario | Interpretation |
| --- | --- |
| baseline, matched, penalty* | Default penalty, half penalty per unconstrained change, or a multiplier of the default graph penalty |
| target6, target7, target8 | Requested peak counts |
| known, *_known | Use the generating noise scale |
| nullM*, nullK* | Constant level with estimated or known scale and the indicated penalty multiplier |
| heights, widths, ma1, joint | Unequal heights, unequal widths, moving-average noise or all three |
| two, spikes | Two peaks or three additional large errors |

## Files and checks

The compressed CSV contains 635,000 simulation records in 127 distribution–scenario–method groups. The unique key combines dist, scenario, method and seed. Fields scale, pen and path give the scale, fixed penalty (empty for target search) and segment ends. No observed traffic measurements enter this file.

| File | Contents |
| --- | --- |
| summary.csv | Group means, median scale and plot identifiers U and T |
| mcse.csv | Monte Carlo standard errors of group means |
| differences.csv | Paired R-GFPOP(3) minus GFPOP differences and standard errors |
| matched.csv | Paired graph minus unconstrained F1 comparisons at alternative penalty ratios |
| short.csv | Frequencies by requested minus attained peak count |
| penalty_metrics.csv | Count accuracy, F1, paired changes and probability of any detected change under the null |
| paired_jaccard.csv | Paired Jaccard and boundary F1 scores, differences and Monte Carlo standard errors |
| peak_overlap.csv | Peak count recovery and interval overlap across penalty multipliers |

The fields ncp and crn report the estimated number of changes and exact count recovery. ri is the Rand index. mse compares segment-wise arithmetic mean refits with the true signal. Suffixes 0 and 1 denote exact and one-bin one-to-one matching for recall (tpr), false discovery proportion (fdr), F1 (fscore) and false positive rate (fpr). The denominator of fpr counts non-change positions.

Replay and full compare eight tables with absolute and relative tolerances of 1e-10. For seeds 1, 1307, 2500 and 5000 in each family, they also compare paths and replication metrics with the task's expanded CSV at numerical tolerances of 1e-12. The optional R comparison reports differing paths, higher reconstructed objectives and discrepancies between package cost and reconstructed loss for 10,000 baseline fits.

## Synthetic application

The example generates 30 artificial days using seed 20261219, three elevated intervals per day, heavy-tailed noise, spikes and missing bins. Row one starts at midnight. Each row is a two-minute interval and the unit is seconds. The levels and durations are illustrative.

The first 23 windows starting at 04:00 calibrate the scale using windows with at least 85% coverage. The next six windows are fit under the settings in `examples/config.csv`. B denotes the baseline penalty and K3 the three-peak target. The B and K3 profiles and K3 residual diagnostics use the jointly fitted levels at three scale units. The sensitivity table reports peak counts, peak minutes and Jaccard overlap with the corresponding reference fit. For shifted origins the comparison uses the common 22 hours. obs22 restricts this comparison to observed synthetic bins and all22 uses the full common interval.
