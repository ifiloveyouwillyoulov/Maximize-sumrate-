# Floor 4.5 Mbps: too strict, or hard to reach? (PROGRESS §33, 25/11/2026)

§32 target channels (8100–8119), 15 km². `reached` = channels where at least one stored run met the floor (fresh, GA, HGA, 5 library θ, pool θ with target curves): feasible for sure. `proved infeasible` = some user's rigorous upper bound (all links, full power, no interference) is below 4.5 Mbps. `alone < 4.5` = not reached and some user, ALONE in the system at full power with its best link set (satellite on/off × n strongest APs), still gets < 4.5 Mbps: almost surely infeasible (not a proof). Unresolved = not reached and no such certificate.

| M / K | runs per channel | reached | proved infeasible | alone < 4.5 | unresolved | smallest shortfall on unresolved (Mbps, median) | weakest user's best alone rate (Mbps, median) |
|---|---|---|---|---|---|---|---|
| 10 / 10 | 11 | 20 | 0 | 0 | 0 | — | 35.6 |
| 20 / 20 | 11 | 12 | 0 | 0 | 8 | 3.4 | 36.8 |
| 30 / 30 | 11 | 16 | 0 | 0 | 4 | 1.3 | 40.2 |
| 40 / 40 | 11 | 19 | 0 | 0 | 1 | 8.7 | 50.0 |
| 50 / 50 | 11 | 20 | 0 | 0 | 0 | — | 72.1 |
| 70 / 70 | 11 | 20 | 0 | 0 | 0 | — | 79.7 |
| 100 / 100 | 11 | 20 | 0 | 0 | 0 | — | 107.5 |
| 30 / 24 | 11 | 16 | 0 | 0 | 4 | 1.0 | 39.5 |
| 30 / 60 | 11 | 16 | 0 | 0 | 4 | 8.1 | 34.3 |
| 50 / 70 | 11 | 20 | 0 | 0 | 0 | — | 55.4 |
| 70 / 50 | 11 | 20 | 0 | 0 | 0 | — | 88.1 |
| 50 / 100 | 11 | 19 | 0 | 0 | 1 | 0.1 | 45.4 |
| 70 / 150 | 11 | 19 | 0 | 0 | 1 | 2.2 | 68.2 |
| 60 / 125 | 11 | 20 | 0 | 0 | 0 | — | 63.4 |
| 80 / 200 | 11 | 20 | 0 | 0 | 0 | — | 80.8 |
| 90 / 250 | 11 | 19 | 0 | 0 | 1 | 3.2 | 92.6 |
| 100 / 300 | 11 | 13 | 0 | 0 | 7 | 2.9 | 95.7 |

Total over 340 channels: reached 309, proved infeasible 0, alone < 4.5 0, unresolved 31.
