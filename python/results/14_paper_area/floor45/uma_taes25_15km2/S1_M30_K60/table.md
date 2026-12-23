# Scenario S1_M30_K60: 1 satellite, 30 APs, 60 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 2107.24 | 0.000 / 0.000 | 4 / 16 | 0.0073 | 60.0 / 60 | 3.819 | 55.5 |
| **Guard k=5** | 8,500 | **1358.29** | -3668.030 / 671.888 | — | — | 60.0 / 60 | 3.429 | 1.4 |
| GA | 8,500 | 1566.59 | -6688.335 / 235.686 | 6 / 14 | 0.097 | 60.0 / 60 | 3.299 | 1.1 |
| HGA | 8,500 | 1520.35 | -6419.951 / 197.442 | 9 / 11 | 0.33 | 60.0 / 60 | 3.306 | 1.1 |
| GA | 6,020 | 1422.58 | -6287.529 / 273.017 | 6 / 14 | 0.14 | — | — | — |
| HGA | 6,020 | 1379.59 | -6345.765 / 268.950 | 10 / 10 | 0.67 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 340,668 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.9 % | 340,916 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.99 % | 340,916 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
