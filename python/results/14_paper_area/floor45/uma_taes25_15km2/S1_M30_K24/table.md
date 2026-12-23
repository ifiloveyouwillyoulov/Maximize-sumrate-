# Scenario S1_M30_K24: 1 satellite, 30 APs, 24 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 1443.43 | 0.000 / 0.000 | 3 / 17 | 0.0023 | 24.0 / 24 | 6.199 | 40.4 |
| **Guard k=5** | 8,500 | **1312.81** | 231.811 / 4379.748 | — | — | 24.0 / 24 | 4.898 | 0.9 |
| GA | 8,500 | 1411.93 | 235.321 / 4608.709 | 6 / 14 | 0.017 | 24.0 / 24 | 6.521 | 0.8 |
| HGA | 8,500 | 1354.06 | 244.983 / 4674.342 | 10 / 10 | 0.43 | 24.0 / 24 | 6.028 | 0.8 |
| GA | 6,020 | 1386.52 | 238.010 / 4625.901 | 11 / 9 | 0.43 | — | — | — |
| HGA | 6,020 | 1325.40 | 249.068 / 4724.041 | 10 / 10 | 0.87 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 309,008 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |
| 99.9 % | 313,386 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.99 % | 313,694 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
