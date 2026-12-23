# N = K sweep at 15 km² — floor45, 8,500 calls

Guard k=5, GA and HGA get 8,500 calls per channel; fresh MetaDE 365,040. GA/HGA in the configuration of the recovered GECCO '24 / TAES '25 code (not tuned). `feas` = channels (of 20) meeting R_k >= 4.5 Mbps for every user. Wins = channels where the guard's final value is higher (feasible beats infeasible; among infeasible, smaller shortfall wins).

| N = K | feas fresh / guard / GA / HGA | guard > GA (p) | guard > HGA (p) | guard > fresh (p) | sum-rate guard / fresh, both feasible (Mbps) |
|---|---|---|---|---|---|
| [10](nk_sweep_15km2/S1_M10_K10/table.md) | 19 / 16 / 9 / 7 | 16 (0.0037) | 16 (0.0014) | 5 (0.0083) | 475 / 514 (15) |
| [20](nk_sweep_15km2/S1_M20_K20/table.md) | 12 / 9 / 8 / 6 | 9 (0.76) | 11 (0.67) | 2 (0.0001) | 1113 / 1210 (9) |
| [30](nk_sweep_15km2/S1_M30_K30/table.md) | 16 / 13 / 13 / 14 | 5 (0.0049) | 5 (0.0094) | 3 (0.00085) | 1956 / 2230 (13) |
| [40](nk_sweep_15km2/S1_M40_K40/table.md) | 19 / 19 / 19 / 19 | 6 (0.097) | 7 (0.12) | 9 (0.65) | 3246 / 3116 (19) |
| [50](nk_sweep_15km2/S1_M50_K50/table.md) | 20 / 20 / 20 / 20 | 2 (0.00026) | 5 (0.0083) | 6 (0.097) | 4230 / 4330 (20) |
| [70](nk_sweep_15km2/S1_M70_K70/table.md) | 20 / 20 / 20 / 20 | 7 (0.14) | 4 (0.0014) | 11 (0.7) | 6479 / 6404 (20) |
| [100](nk_sweep_15km2/S1_M100_K100/table.md) | 20 / 20 / 20 / 19 | 4 (0.0027) | 3 (0.0073) | 5 (0.22) | 9395 / 9734 (20) |
