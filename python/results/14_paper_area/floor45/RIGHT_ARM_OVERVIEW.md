# Right arm of the U at 15 km² (M ≈ 3.3 K^0.6) — floor45, 8,500 calls

Guard k=5, GA and HGA get 8,500 calls per channel; fresh MetaDE 365,040. GA/HGA in the configuration of the recovered GECCO '24 / TAES '25 code (not tuned). `feas` = channels (of 20) meeting R_k >= 4.5 Mbps for every user. Wins = channels where the guard's final value is higher (feasible beats infeasible; among infeasible, smaller shortfall wins).

| M / K | feas fresh / guard / GA / HGA | guard > GA (p) | guard > HGA (p) | guard > fresh (p) | sum-rate guard / fresh, both feasible (Mbps) |
|---|---|---|---|---|---|
| [50 / 100](uma_taes25_15km2/S1_M50_K100/table.md) | 15 / 11 / 14 / 11 | 4 (0.00039) | 8 (0.39) | 4 (0.0064) | 5082 / 5971 (9) |
| [60 / 125](uma_taes25_15km2/S1_M60_K125/table.md) | 18 / 19 / 14 / 11 | 13 (0.09) | 15 (0.0049) | 10 (0.73) | 7405 / 7421 (17) |
| [70 / 150](uma_taes25_15km2/S1_M70_K150/table.md) | 17 / 18 / 12 / 9 | 17 (0.0001) | 17 (0.00017) | 12 (0.41) | 9032 / 8928 (16) |
| [80 / 200](uma_taes25_15km2/S1_M80_K200/table.md) | 17 / 2 / 5 / 4 | 8 (0.37) | 11 (0.93) | 2 (1.9e-05) | 10338 / 11385 (2) |
| [90 / 250](uma_taes25_15km2/S1_M90_K250/table.md) | 11 / 2 / 0 / 2 | 13 (0.0094) | 14 (0.053) | 4 (0.0014) | 13193 / 13438 (2) |
| [100 / 300](uma_taes25_15km2/S1_M100_K300/table.md) | 2 / 2 / 0 / 0 | 12 (0.33) | 11 (0.41) | 4 (0.076) | 15012 / 13681 (1) |
