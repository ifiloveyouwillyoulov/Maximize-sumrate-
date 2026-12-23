# Scenario S1_M15_K15: 1 satellite, 15 APs, 15 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 459.04 | 0.000 / 0.000 | 3 / 17 | 0.002 | 15.0 / 15 | 4.321 | 60.9 |
| **Guard k=5** | 8,500 | **176.48** | -8918.311 / 202.627 | — | — | 15.0 / 15 | 3.046 | 1.5 |
| GA | 8,500 | 101.82 | 102.646 / 277.411 | 12 / 7 | 0.14 | 15.0 / 15 | 2.582 | 1.3 |
| HGA | 8,500 | 101.28 | 99.984 / 272.748 | 15 / 4 | 0.04 | 15.0 / 15 | 2.220 | 1.3 |
| GA | 6,020 | 98.69 | 105.860 / 277.892 | 14 / 6 | 0.033 | — | — | — |
| HGA | 6,020 | 58.52 | 108.815 / 273.408 | 16 / 4 | 0.0049 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 324,138 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.9 % | 329,904 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.99 % | 331,025 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
