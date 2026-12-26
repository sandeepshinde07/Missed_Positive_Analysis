# Result tables, as Markdown

Generated from `outputs/tables/*.tex`, which `src/make_tables_figures.py` writes from `results/*.jsonl`.

## Table I. Clean-label reference performance (mean over 15 held-out units).

| Model | F1 | AP |
|---|---|---|
| TabPFN v2 | 0.884 | 0.938 |
| TabICLv2 | 0.895 | 0.942 |
| LightGBM | 0.865 | 0.921 |

_source: `outputs/tables/clean.tex`_

## Table II. Harm Δm(ρ) of using recorded labels: clean-label metric minus recorded-label metric, for F1 at the 0.5 cut-off and for average precision (AP), by missed share. Larger is worse. TabICLv2 was run at 40% and 60% only.

| Model | Pattern | F1 10% | F1 20% | F1 40% | F1 60% | AP 10% | AP 20% | AP 40% | AP 60% |
|---|---|---|---|---|---|---|---|---|---|
| TabPFN v2 | Borderline-first | 0.021 | 0.057 | 0.183 | 0.425 | 0.006 | 0.015 | 0.028 | 0.049 |
| TabPFN v2 | Random | 0.016 | 0.041 | 0.177 | 0.770 | 0.005 | 0.012 | 0.024 | 0.040 |
| TabICLv2 | Borderline-first | – | – | 0.179 | 0.428 | – | – | 0.018 | 0.032 |
| TabICLv2 | Random | – | – | 0.130 | 0.776 | – | – | 0.014 | 0.025 |
| LightGBM | Borderline-first | 0.029 | 0.071 | 0.200 | 0.398 | 0.009 | 0.013 | 0.030 | 0.066 |
| LightGBM | Random | 0.031 | 0.073 | 0.240 | 0.507 | 0.010 | 0.015 | 0.041 | 0.068 |

_source: `outputs/tables/harm.tex`_

## Table III. F1 of each strategy at 40% and 60% missed positives (mean over 15 held-out units). “Recorded” uses the noisy labels at the default cut-off, “Removal” drops suspect rows, “Cut-off” uses the rescaled threshold, “Repair” relabels suspected missed positives, “Clean” is the clean-label reference.

| Model | Pattern | Missed | Recorded | Removal | Cut-off | Repair | Clean |
|---|---|---|---|---|---|---|---|
| TabPFN v2 | Borderline-first | 40% | 0.701 | 0.742 | 0.815 | 0.836 | 0.884 |
| TabPFN v2 | Borderline-first | 60% | 0.459 | 0.584 | 0.714 | 0.747 | 0.884 |
| TabPFN v2 | Random | 40% | 0.706 | 0.811 | 0.864 | 0.858 | 0.884 |
| TabPFN v2 | Random | 60% | 0.114 | 0.713 | 0.843 | 0.841 | 0.884 |
| TabICLv2 | Borderline-first | 40% | 0.716 | 0.761 | 0.829 | 0.861 | 0.895 |
| TabICLv2 | Borderline-first | 60% | 0.467 | 0.597 | 0.716 | 0.763 | 0.895 |
| TabICLv2 | Random | 40% | 0.765 | 0.837 | 0.886 | 0.886 | 0.895 |
| TabICLv2 | Random | 60% | 0.120 | 0.747 | 0.870 | 0.875 | 0.895 |
| LightGBM | Borderline-first | 40% | 0.665 | 0.701 | 0.740 | 0.802 | 0.865 |
| LightGBM | Borderline-first | 60% | 0.468 | 0.510 | 0.594 | 0.664 | 0.865 |
| LightGBM | Random | 40% | 0.626 | 0.718 | 0.767 | 0.816 | 0.865 |
| LightGBM | Random | 60% | 0.358 | 0.487 | 0.677 | 0.740 | 0.865 |

_source: `outputs/tables/recover.tex`_

## Table IV. Repair minus cut-off, F1 (mean over 15 units), paired Wilcoxon test over units; W/L are units where repair wins or loses. p_Holm is Holm-adjusted over these 12 tests.

| Model | Pattern | Missed | Repair − cut-off | W / L | p | p_Holm |
|---|---|---|---|---|---|---|
| TabPFN v2 | Borderline-first | 40% | +0.020 | 14 / 1 | 0.0067 | 0.0336 |
| TabPFN v2 | Borderline-first | 60% | +0.033 | 14 / 1 | 0.0015 | 0.0122 |
| TabPFN v2 | Random | 40% | -0.006 | 7 / 7 | 0.5509 | 1.0000 |
| TabPFN v2 | Random | 60% | -0.002 | 9 / 5 | 0.9250 | 1.0000 |
| TabICLv2 | Borderline-first | 40% | +0.032 | 15 / 0 | 0.0001 | 0.0007 |
| TabICLv2 | Borderline-first | 60% | +0.047 | 15 / 0 | 0.0001 | 0.0007 |
| TabICLv2 | Random | 40% | +0.000 | 6 / 8 | 0.5936 | 1.0000 |
| TabICLv2 | Random | 60% | +0.005 | 9 / 6 | 0.3591 | 1.0000 |
| LightGBM | Borderline-first | 40% | +0.062 | 15 / 0 | 0.0001 | 0.0007 |
| LightGBM | Borderline-first | 60% | +0.070 | 15 / 0 | 0.0001 | 0.0007 |
| LightGBM | Random | 40% | +0.049 | 13 / 2 | 0.0015 | 0.0122 |
| LightGBM | Random | 60% | +0.063 | 14 / 1 | 0.0020 | 0.0122 |

_source: `outputs/tables/repair_vs_cutoff.tex`_

## Table V. NHANES 2017–2020, real missed positives (undiagnosed diabetes). Mean over 20 seeds of F1 and average precision (AP). “Clean” trains on reference labels. Rep.−cut is repair minus cut-off in F1; W/L are seeds where repair wins or loses. The seeds resample one population and are not independent.

| Model | Recorded | Clean | Removal | Cut-off | Repair | AP rec. | AP clean | AP rep. | Rep.−cut | W / L |
|---|---|---|---|---|---|---|---|---|---|---|
| TabPFN v2 | 0.394 | 0.449 | 0.519 | 0.559 | 0.553 | 0.553 | 0.554 | 0.531 | -0.0066 | 3 / 17 |
| TabICLv2 | 0.411 | 0.459 | 0.533 | 0.564 | 0.561 | 0.579 | 0.580 | 0.542 | -0.0030 | 7 / 13 |
| LightGBM | 0.400 | 0.445 | 0.491 | 0.536 | 0.544 | 0.528 | 0.521 | 0.532 | +0.0086 | 14 / 6 |

_source: `outputs/tables/nhanes.tex`_

## Table VI. CIC-UNSW-NB15 (simulated missing; 1,500-row context, 3,000-row test; mean F1 over five seeds). W/L are seeds where repair wins or loses against the cut-off.

| Model | Pattern | Missed | Clean | Recorded | Cut-off | Repair | Rep.−cut | W / L |
|---|---|---|---|---|---|---|---|---|
| TabPFN v2 | Borderline-first | 40% | 0.946 | 0.774 | 0.876 | 0.898 | +0.021 | 5 / 0 |
| TabPFN v2 | Borderline-first | 60% | 0.946 | 0.478 | 0.786 | 0.826 | +0.039 | 5 / 0 |
| TabPFN v2 | Random | 40% | 0.946 | 0.861 | 0.940 | 0.939 | -0.001 | 2 / 3 |
| TabPFN v2 | Random | 60% | 0.946 | 0.019 | 0.932 | 0.935 | +0.003 | 2 / 2 |
| TabICLv2 | Borderline-first | 40% | 0.935 | 0.799 | 0.867 | 0.858 | -0.009 | 3 / 2 |
| TabICLv2 | Borderline-first | 60% | 0.935 | 0.478 | 0.774 | 0.834 | +0.059 | 5 / 0 |
| TabICLv2 | Random | 40% | 0.935 | 0.780 | 0.872 | 0.925 | +0.053 | 4 / 1 |
| TabICLv2 | Random | 60% | 0.935 | 0.288 | 0.881 | 0.903 | +0.022 | 4 / 1 |
| LightGBM | Borderline-first | 40% | 0.937 | 0.745 | 0.831 | 0.889 | +0.058 | 5 / 0 |
| LightGBM | Borderline-first | 60% | 0.937 | 0.505 | 0.691 | 0.770 | +0.079 | 5 / 0 |
| LightGBM | Random | 40% | 0.937 | 0.714 | 0.859 | 0.922 | +0.063 | 5 / 0 |
| LightGBM | Random | 60% | 0.937 | 0.419 | 0.778 | 0.866 | +0.087 | 5 / 0 |

_source: `outputs/tables/unsw.tex`_

## Table VII. The 23 KEEL benchmark datasets: rows after dropping missing values, features, positive (minority) share, and role. “dev” datasets are excluded from all reported numbers.

| Dataset | Rows | Features | Pos. % | Role | Dataset | Rows | Features | Pos. % | Role |
|---|---|---|---|---|---|---|---|---|---|
| banana | 5300 | 2 | 44.8 | test | twonorm | 7400 | 20 | 50.0 | test |
| chess | 3196 | 36 | 47.8 | test | kr-vs-k-zero-one_vs_draw | 2901 | 6 | 3.6 | test |
| german | 1000 | 20 | 30.0 | dev | page-blocks0 | 5472 | 10 | 10.2 | dev |
| magic | 19020 | 10 | 35.2 | test | segment0 | 2308 | 19 | 14.3 | test |
| mammographic | 830 | 5 | 48.6 | test | shuttle-c0-vs-c4 | 1829 | 9 | 6.7 | test |
| mushroom | 5644 | 22 | 38.2 | test | vehicle0 | 846 | 18 | 23.5 | test |
| phoneme | 5404 | 5 | 29.3 | dev | vehicle1 | 846 | 18 | 25.7 | test |
| pima | 768 | 8 | 34.9 | dev | vehicle2 | 846 | 18 | 25.8 | test |
| ring | 7400 | 20 | 49.5 | test | vehicle3 | 846 | 18 | 25.1 | test |
| spambase | 4597 | 57 | 39.4 | test | yeast1 | 1484 | 8 | 28.9 | dev |
| tic-tac-toe | 958 | 9 | 34.7 | test | yeast3 | 1484 | 8 | 11.0 | test |
| titanic | 2201 | 3 | 32.3 | test |  |  |  |  |  |

_source: `outputs/tables/datasets.tex`_

## Table VIII. Repair minus cut-off in F1 (mean over 15 units) over the full grid, by missed share.

| Model | Pattern | 10% | 20% | 40% | 60% |
|---|---|---|---|---|---|
| TabPFN v2 | Borderline-first | -0.005 | +0.003 | +0.020 | +0.033 |
| TabPFN v2 | Random | -0.013 | -0.011 | -0.006 | -0.002 |
| TabPFN v2 | Subgroup | -0.014 | -0.011 | +0.005 | +0.017 |
| LightGBM | Borderline-first | +0.005 | +0.023 | +0.062 | +0.070 |
| LightGBM | Random | +0.003 | +0.014 | +0.049 | +0.063 |
| LightGBM | Subgroup | +0.004 | +0.026 | +0.053 | +0.057 |

_source: `outputs/tables/fullgrid.tex`_
