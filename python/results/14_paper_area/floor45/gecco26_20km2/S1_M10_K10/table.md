# Scenario S1_M10_K10: 1 satellite, 10 APs, 10 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 412.89 | 0.000 / 0.000 | 2 / 17 | 0.00052 | 10.0 / 10 | 5.200 | 57.5 |
| **Guard k=5** | 8,500 | **327.11** | 20.949 / 101.440 | — | — | 10.0 / 10 | 4.026 | 1.3 |
| GA | 8,500 | 240.67 | 53.593 / 158.219 | 15 / 5 | 0.04 | 10.0 / 10 | 3.561 | 1.2 |
| HGA | 8,500 | 177.93 | 57.286 / 101.440 | 14 / 5 | 0.0062 | 10.0 / 10 | 3.189 | 1.2 |
| GA | 6,020 | 216.17 | 58.751 / 158.989 | 15 / 4 | 0.0071 | — | — | — |
| HGA | 6,020 | 152.61 | 61.858 / 101.440 | 14 / 5 | 0.0039 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 324,460 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.9 % | 325,068 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.99 % | 325,601 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
