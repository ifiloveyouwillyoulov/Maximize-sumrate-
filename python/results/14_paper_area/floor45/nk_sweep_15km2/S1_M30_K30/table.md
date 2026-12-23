# Scenario S1_M30_K30: 1 satellite, 30 APs, 30 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 1699.95 | 0.000 / 0.000 | 3 / 17 | 0.00085 | 30.0 / 30 | 4.558 | 47.5 |
| **Guard k=5** | 8,500 | **1270.21** | 46.377 / 365.380 | — | — | 30.0 / 30 | 4.574 | 1.1 |
| GA | 8,500 | 1467.06 | 37.475 / 337.367 | 5 / 15 | 0.0049 | 30.0 / 30 | 4.499 | 1.0 |
| HGA | 8,500 | 1547.41 | 29.526 / 317.230 | 5 / 15 | 0.0094 | 30.0 / 30 | 4.346 | 1.0 |
| GA | 6,020 | 1429.40 | 43.956 / 354.967 | 7 / 13 | 0.03 | — | — | — |
| HGA | 6,020 | 1507.53 | 34.486 / 350.875 | 6 / 14 | 0.024 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 317,543 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.9 % | 328,712 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.99 % | 328,856 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
