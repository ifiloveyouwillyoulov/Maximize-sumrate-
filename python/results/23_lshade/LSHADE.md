# L-SHADE (Tanabe & Fukunaga 2014, population 20 -> 4) - Thursday 10/12/2026

Population 20 -> 4 (linear reduction), H = 6, p = 0.11, r_arc = 2.6; 6,020 evaluations per channel (same as OPS-DE, GA, HGA). Same initial population as OPS-DE on every channel. Verdicts are for **OPS-DE against L-SHADE** (and L-SHADE against GA/HGA/full MetaDE), per-size two-sided Wilcoxon, p < 0.05.

## S1 (17 sizes)

| A/U | met test L-SHADE / OPS-DE / GA / HGA / full | mean test L-SHADE / OPS-DE | OPS-DE vs L-SHADE test (A12, p) | OPS-DE vs L-SHADE unseen | L-SHADE vs GA test | L-SHADE vs HGA test | L-SHADE vs full test | time L-SHADE (s) |
|---|---|---|---|---|---|---|---|---|
| 10/10 | 12 / 14 / 9 / 7 / 19 | 253 / 316 | win (0.61, 0.04) | win (0.62, 0.007) | tie (0.57, 0.3) | win (0.58, 0.04) | loss (0.21, 6e-06) | 0.6 |
| 20/20 | 10 / 9 / 8 / 6 / 12 | 551 / 553 | win (0.55, 0.02) | win (0.69, 2e-05) | tie (0.53, 0.8) | tie (0.54, 0.4) | loss (0.41, 0.006) | 0.7 |
| 30/30 | 14 / 15 / 13 / 14 / 16 | 1445 / 1679 | win (0.60, 1e-05) | win (0.69, 0.0005) | tie (0.49, 0.3) | tie (0.47, 0.3) | loss (0.42, 0.006) | 0.9 |
| 40/40 | 19 / 19 / 19 / 19 / 19 | 3002 / 3209 | win (0.64, 1e-05) | win (0.66, 0.0001) | tie (0.47, 0.1) | loss (0.46, 0.05) | tie (0.49, 0.4) | 1.1 |
| 50/50 | 20 / 19 / 19 / 20 / 20 | 4240 / 4299 | win (0.71, 0.0009) | win (0.75, 2e-06) | loss (0.35, 0.01) | tie (0.42, 0.1) | tie (0.39, 0.05) | 1.3 |
| 70/70 | 20 / 20 / 20 / 20 / 20 | 6303 / 6878 | win (0.85, 2e-06) | win (0.79, 1e-05) | tie (0.31, 0.09) | loss (0.21, 0.0002) | tie (0.40, 0.3) | 2.5 |
| 100/100 | 20 / 20 / 20 / 19 / 20 | 9696 / 10241 | win (0.84, 4e-05) | win (0.88, 4e-06) | tie (0.40, 0.3) | tie (0.30, 0.08) | tie (0.40, 0.6) | 4.1 |
| 30/24 | 13 / 15 / 15 / 14 / 16 | 1215 / 1405 | win (0.58, 4e-05) | win (0.62, 4e-05) | loss (0.47, 0.01) | tie (0.46, 0.1) | loss (0.43, 0.002) | 0.8 |
| 30/60 | 9 / 9 / 9 / 8 / 14 | 1190 / 1413 | win (0.61, 0.007) | win (0.58, 0.02) | tie (0.45, 0.2) | tie (0.45, 0.6) | loss (0.33, 0.008) | 1.2 |
| 50/70 | 20 / 20 / 15 / 17 / 18 | 4587 / 5208 | win (0.82, 1e-05) | win (0.80, 2e-06) | tie (0.39, 0.8) | tie (0.35, 0.3) | tie (0.35, 0.2) | 1.8 |
| 70/50 | 20 / 20 / 20 / 20 / 20 | 5431 / 5793 | win (0.82, 1e-05) | win (0.77, 2e-06) | loss (0.36, 0.02) | tie (0.36, 0.06) | tie (0.47, 0.3) | 1.5 |
| 50/100 | 14 / 16 / 13 / 10 / 15 | 3723 / 4643 | win (0.67, 0.008) | win (0.70, 0.001) | tie (0.43, 0.3) | tie (0.57, 0.7) | tie (0.40, 0.2) | 2.9 |
| 70/150 | 15 / 18 / 11 / 7 / 17 | 6103 / 8305 | win (0.88, 4e-06) | win (0.90, 3e-05) | win (0.60, 0.02) | win (0.63, 0.04) | loss (0.27, 0.008) | 5.0 |
| 60/125 | 18 / 18 / 11 / 9 / 18 | 6028 / 6641 | win (0.73, 0.02) | win (0.80, 0.002) | tie (0.56, 0.2) | tie (0.62, 0.08) | loss (0.26, 0.02) | 3.7 |
| 80/200 | 11 / 16 / 3 / 2 / 17 | 5349 / 8604 | win (0.83, 0.003) | win (0.83, 4e-05) | win (0.72, 0.009) | win (0.78, 0.004) | loss (0.18, 0.0003) | 6.9 |
| 90/250 | 2 / 16 / 0 / 0 / 11 | 1200 / 10382 | win (0.94, 4e-06) | win (0.95, 4e-05) | tie (0.64, 0.1) | win (0.62, 0.02) | loss (0.21, 0.0003) | 9.5 |
| 100/300 | 0 / 9 / 0 / 0 / 2 | -20 / 6499 | win (0.96, 2e-06) | win (0.92, 2e-06) | tie (0.55, 0.6) | tie (0.60, 0.3) | loss (0.16, 0.01) | 12.4 |

Win/tie/loss over 17 sizes:
- OPS-DE vs L-SHADE: test 17/0/0, unseen 17/0/0
- L-SHADE vs GA: test 2/12/3, unseen 0/14/3
- L-SHADE vs HGA: test 4/11/2, unseen 2/13/2
- L-SHADE vs full MetaDE (test): 0/7/10
- channels meeting the minimum rate, test (of 340): L-SHADE 237, OPS-DE 273, GA 205, HGA 192, full MetaDE 274
- unseen (of 340): L-SHADE 233, OPS-DE 282, GA 203, HGA 204

## S1-small (4 sizes)

| A/U | met test L-SHADE / OPS-DE / GA / HGA / full | mean test L-SHADE / OPS-DE | OPS-DE vs L-SHADE test (A12, p) | OPS-DE vs L-SHADE unseen | L-SHADE vs GA test | L-SHADE vs HGA test | L-SHADE vs full test | time L-SHADE (s) |
|---|---|---|---|---|---|---|---|---|
| 3/5 | 20 / 20 / 19 / 19 / 20 | 243 / 252 | tie (0.52, 0.1) | win (0.55, 0.001) | tie (0.56, 0.08) | tie (0.60, 0.06) | loss (0.45, 8e-05) | 0.5 |
| 4/5 | 18 / 20 / 19 / 19 / 20 | 228 / 263 | win (0.60, 0.002) | tie (0.50, 0.2) | tie (0.49, 1) | tie (0.51, 0.9) | loss (0.38, 0.0005) | 0.5 |
| 5/5 | 20 / 20 / 17 / 17 / 20 | 272 / 276 | tie (0.53, 0.09) | win (0.61, 0.05) | win (0.62, 0.004) | tie (0.56, 0.1) | loss (0.44, 2e-06) | 0.6 |
| 15/15 | 9 / 13 / 6 / 6 / 14 | 312 / 514 | win (0.66, 0.006) | win (0.69, 0.0006) | tie (0.55, 0.3) | tie (0.56, 0.2) | loss (0.27, 2e-06) | 0.7 |

Win/tie/loss over 4 sizes:
- OPS-DE vs L-SHADE: test 2/2/0, unseen 3/1/0
- L-SHADE vs GA: test 1/3/0, unseen 2/2/0
- L-SHADE vs HGA: test 0/4/0, unseen 1/3/0
- L-SHADE vs full MetaDE (test): 0/0/4
- channels meeting the minimum rate, test (of 80): L-SHADE 67, OPS-DE 73, GA 61, HGA 61, full MetaDE 74
- unseen (of 80): L-SHADE 61, OPS-DE 71, GA 55, HGA 55

