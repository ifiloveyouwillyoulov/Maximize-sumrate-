# Scenario S1_M80_K200: 1 satellite, 80 APs, 200 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 9141.84 | 0.000 / 0.000 | 2 / 18 | 1.9e-05 | 200.0 / 200 | 4.231 | 309.1 |
| **Guard k=5** | 8,500 | **1028.03** | 77.575 / 188.781 | — | — | 200.0 / 200 | 1.761 | 7.5 |
| GA | 8,500 | 2569.16 | -933.938 / 404.497 | 8 / 12 | 0.37 | 200.0 / 200 | 2.287 | 4.9 |
| HGA | 8,500 | 2046.28 | -1054.328 / 521.429 | 11 / 9 | 0.93 | 200.0 / 200 | 1.753 | 4.9 |
| GA | 6,020 | 1542.50 | 82.800 / 429.829 | 10 / 10 | 0.93 | — | — | — |
| HGA | 6,020 | 1016.87 | -978.595 / 544.306 | 11 / 9 | 0.43 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 323,667 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.9 % | 329,260 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.99 % | 333,932 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
