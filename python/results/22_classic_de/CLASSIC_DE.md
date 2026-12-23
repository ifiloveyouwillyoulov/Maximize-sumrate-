# Original DE (DE/rand/1/bin, F = 0.5, CR = 0.9) - Wednesday 09/12/2026

n = 20, 300 generations = 6,020 evaluations per channel (same as OPS-DE, GA, HGA). Same initial population as OPS-DE on every channel. Verdicts are for **OPS-DE against the original DE** (and DE against GA/HGA/full MetaDE), per-size two-sided Wilcoxon, p < 0.05.

## S1 (17 sizes)

| A/U | met test DE / OPS-DE / GA / HGA / full | mean test DE / OPS-DE | OPS-DE vs DE test (A12, p) | OPS-DE vs DE unseen | DE vs GA test | DE vs HGA test | DE vs full test | time DE (s) |
|---|---|---|---|---|---|---|---|---|
| 10/10 | 10 / 14 / 9 / 7 / 19 | 204 / 316 | win (0.66, 0.004) | win (0.69, 0.0002) | tie (0.51, 0.9) | tie (0.52, 0.7) | loss (0.17, 2e-06) | 0.5 |
| 20/20 | 6 / 9 / 8 / 6 / 12 | 320 / 553 | win (0.65, 2e-06) | win (0.70, 1e-05) | loss (0.41, 0.02) | loss (0.42, 0.006) | loss (0.30, 4e-06) | 0.7 |
| 30/30 | 15 / 15 / 13 / 14 / 16 | 1415 / 1679 | win (0.67, 2e-06) | win (0.77, 2e-06) | loss (0.41, 0.02) | loss (0.39, 0.003) | loss (0.35, 3e-05) | 0.8 |
| 40/40 | 19 / 19 / 19 / 19 / 19 | 2745 / 3209 | win (0.78, 2e-06) | win (0.83, 2e-06) | loss (0.30, 2e-06) | loss (0.30, 0.001) | loss (0.38, 0.03) | 0.9 |
| 50/50 | 19 / 19 / 19 / 20 / 20 | 3765 / 4299 | win (0.88, 2e-06) | win (0.90, 6e-06) | loss (0.16, 2e-06) | loss (0.22, 8e-05) | loss (0.20, 0.0005) | 1.1 |
| 70/70 | 20 / 20 / 20 / 20 / 20 | 6084 / 6878 | win (0.93, 2e-06) | win (0.96, 2e-06) | loss (0.20, 0.005) | loss (0.11, 6e-06) | loss (0.30, 0.01) | 2.0 |
| 100/100 | 20 / 20 / 20 / 19 / 20 | 9245 / 10241 | win (0.97, 2e-06) | win (0.97, 2e-06) | loss (0.18, 0.002) | loss (0.15, 0.01) | loss (0.26, 0.02) | 2.8 |
| 30/24 | 13 / 15 / 15 / 14 / 16 | 1138 / 1405 | win (0.61, 1e-05) | win (0.75, 2e-06) | loss (0.41, 0.002) | loss (0.43, 0.005) | loss (0.39, 0.0001) | 0.7 |
| 30/60 | 7 / 9 / 9 / 8 / 14 | 958 / 1413 | win (0.66, 1e-05) | win (0.66, 0.0003) | loss (0.40, 0.006) | loss (0.40, 0.007) | loss (0.30, 0.001) | 1.0 |
| 50/70 | 18 / 20 / 15 / 17 / 18 | 4198 / 5208 | win (0.85, 4e-06) | win (0.88, 2e-06) | tie (0.35, 0.5) | tie (0.33, 0.08) | loss (0.33, 0.02) | 1.4 |
| 70/50 | 20 / 20 / 20 / 20 / 20 | 5120 / 5793 | win (0.96, 2e-06) | win (0.92, 2e-06) | loss (0.13, 1e-05) | loss (0.17, 2e-06) | loss (0.26, 0.002) | 1.2 |
| 50/100 | 10 / 16 / 13 / 10 / 15 | 2762 / 4643 | win (0.77, 6e-05) | win (0.76, 4e-06) | loss (0.31, 0.001) | tie (0.39, 0.3) | loss (0.32, 0.009) | 2.1 |
| 70/150 | 2 / 18 / 11 / 7 / 17 | 828 / 8305 | win (0.93, 2e-06) | win (0.96, 2e-06) | loss (0.24, 0.001) | loss (0.28, 0.003) | loss (0.15, 5e-05) | 3.4 |
| 60/125 | 7 / 18 / 11 / 9 / 18 | 2308 / 6641 | win (0.95, 2e-06) | win (0.88, 2e-06) | loss (0.31, 0.02) | tie (0.37, 0.06) | loss (0.12, 5e-05) | 2.6 |
| 80/200 | 1 / 16 / 3 / 2 / 17 | 494 / 8604 | win (0.98, 1e-05) | win (0.99, 2e-06) | loss (0.28, 0.007) | tie (0.36, 0.1) | loss (0.11, 2e-05) | 5.8 |
| 90/250 | 0 / 16 / 0 / 0 / 11 | -24 / 10382 | win (1.00, 2e-06) | win (0.99, 2e-06) | loss (0.30, 0.01) | loss (0.29, 0.04) | loss (0.06, 5e-05) | 8.2 |
| 100/300 | 0 / 9 / 0 / 0 / 2 | -46 / 6499 | win (1.00, 2e-06) | win (1.00, 2e-06) | loss (0.10, 1e-05) | loss (0.13, 4e-06) | loss (0.10, 0.004) | 10.9 |

Win/tie/loss over 17 sizes:
- OPS-DE vs original DE: test 17/0/0, unseen 17/0/0
- original DE vs GA: test 0/2/15, unseen 0/3/14
- original DE vs HGA: test 0/5/12, unseen 0/5/12
- original DE vs full MetaDE (test): 0/0/17
- channels meeting the minimum rate, test (of 340): DE 187, OPS-DE 273, GA 205, HGA 192, full MetaDE 274
- unseen (of 340): DE 174, OPS-DE 282, GA 203, HGA 204

## S1-small (4 sizes)

| A/U | met test DE / OPS-DE / GA / HGA / full | mean test DE / OPS-DE | OPS-DE vs DE test (A12, p) | OPS-DE vs DE unseen | DE vs GA test | DE vs HGA test | DE vs full test | time DE (s) |
|---|---|---|---|---|---|---|---|---|
| 3/5 | 20 / 20 / 19 / 19 / 20 | 231 / 252 | win (0.59, 0.003) | win (0.68, 2e-06) | tie (0.49, 1) | tie (0.53, 0.3) | loss (0.39, 4e-06) | 0.5 |
| 4/5 | 19 / 20 / 19 / 19 / 20 | 229 / 263 | win (0.60, 0.0002) | win (0.58, 0.002) | tie (0.49, 0.3) | tie (0.50, 0.6) | loss (0.39, 1e-05) | 0.5 |
| 5/5 | 17 / 20 / 17 / 17 / 20 | 227 / 276 | win (0.61, 0.01) | win (0.59, 0.002) | tie (0.52, 0.6) | tie (0.46, 0.2) | loss (0.36, 2e-06) | 0.5 |
| 15/15 | 6 / 13 / 6 / 6 / 14 | 196 / 514 | win (0.75, 2e-06) | win (0.70, 5e-05) | tie (0.46, 0.09) | tie (0.48, 0.2) | loss (0.20, 6e-06) | 0.6 |

Win/tie/loss over 4 sizes:
- OPS-DE vs original DE: test 4/0/0, unseen 4/0/0
- original DE vs GA: test 0/4/0, unseen 0/3/1
- original DE vs HGA: test 0/4/0, unseen 0/4/0
- original DE vs full MetaDE (test): 0/0/4
- channels meeting the minimum rate, test (of 80): DE 62, OPS-DE 73, GA 61, HGA 61, full MetaDE 74
- unseen (of 80): DE 60, OPS-DE 71, GA 55, HGA 55

