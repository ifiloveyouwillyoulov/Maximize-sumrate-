# Scenario S1_M40_K40: 1 satellite, 40 APs, 40 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 2960.20 | 0.000 / 0.000 | 9 / 11 | 0.65 | 40.0 / 40 | 5.335 | 52.9 |
| **Guard k=5** | 8,500 | **3083.56** | -6.030 / 6.397 | — | — | 40.0 / 40 | 6.391 | 1.4 |
| GA | 8,500 | 3149.25 | -8.059 / 12.118 | 6 / 14 | 0.097 | 40.0 / 40 | 6.089 | 1.0 |
| HGA | 8,500 | 3156.38 | -7.881 / 19.973 | 7 / 13 | 0.12 | 40.0 / 40 | 6.249 | 1.0 |
| GA | 6,020 | 3099.14 | -6.292 / 16.385 | 8 / 12 | 0.47 | — | — | — |
| HGA | 6,020 | 3058.48 | -4.940 / 52.019 | 8 / 12 | 0.39 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 324,070 | 20/20 | 7,660 | 11/20 | 42.3× |
| 99.9 % | 334,131 | 20/20 | not reached | 9/20 | guard misses (9/20 reached) |
| 99.99 % | 334,691 | 20/20 | not reached | 9/20 | guard misses (9/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
