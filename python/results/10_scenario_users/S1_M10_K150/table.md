# Scenario S1_M10_K150: 1 satellite, 10 APs, 150 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 633.96 | 0.000 / 0.000 | 4 / 16 | 0.0012 | 40.2 / 150 | 0.000 | 99.8 |
| **Guard k=5** | 8,500 | **575.58** | 8.510 / 33.358 | — | — | 40.8 / 150 | 0.000 | 2.3 |
| GA | 8,500 | 543.81 | 14.050 / 33.757 | 11 / 9 | 0.11 | 62.0 / 150 | 0.000 | 2.2 |
| HGA | 8,500 | 556.42 | 12.206 / 34.154 | 10 / 10 | 0.65 | 56.1 / 150 | 0.000 | 2.2 |
| GA | 6,020 | 534.55 | 15.459 / 35.368 | 16 / 4 | 0.0049 | — | — | — |
| HGA | 6,020 | 545.56 | 13.896 / 35.491 | 13 / 7 | 0.03 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 322,393 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |
| 99.9 % | 324,041 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.99 % | 324,260 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
