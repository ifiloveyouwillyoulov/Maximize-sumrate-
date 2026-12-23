# Scenario S1_M15_K15: 1 satellite, 15 APs, 15 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 589.07 | 0.000 / 0.000 | 2 / 18 | 0.00071 | 15.0 / 15 | 3.922 | 25.6 |
| **Guard k=5** | 8,500 | **370.31** | 80.414 / 572.009 | — | — | 15.0 / 15 | 3.203 | 0.6 |
| GA | 8,500 | 252.58 | 113.298 / 599.482 | 9 / 11 | 0.26 | 15.0 / 15 | 2.919 | 0.5 |
| HGA | 8,500 | 253.27 | 115.470 / 598.366 | 12 / 6 | 0.027 | 15.0 / 15 | 3.005 | 0.5 |
| GA | 6,020 | 233.20 | 116.306 / 604.013 | 10 / 9 | 0.066 | — | — | — |
| HGA | 6,020 | 232.52 | 119.329 / 598.784 | 13 / 6 | 0.023 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 333,756 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.9 % | 343,365 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.99 % | 343,842 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
