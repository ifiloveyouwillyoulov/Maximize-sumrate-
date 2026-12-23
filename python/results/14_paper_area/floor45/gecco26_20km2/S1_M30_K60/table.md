# Scenario S1_M30_K60: 1 satellite, 30 APs, 60 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 1124.03 | 0.000 / 0.000 | 2 / 18 | 0.00039 | 60.0 / 60 | 3.026 | 97.8 |
| **Guard k=5** | 8,500 | **294.94** | 246.811 / 2523.115 | — | — | 60.0 / 60 | 1.945 | 2.4 |
| GA | 8,500 | 799.01 | -70976.955 / 565.991 | 5 / 15 | 0.0014 | 60.0 / 60 | 2.309 | 2.0 |
| HGA | 8,500 | 827.43 | 125.571 / 1197.534 | 4 / 16 | 8.2e-05 | 60.0 / 60 | 2.383 | 2.0 |
| GA | 6,020 | 683.11 | 67.877 / 573.045 | 5 / 15 | 0.0017 | — | — | — |
| HGA | 6,020 | 797.87 | 145.563 / 1298.464 | 4 / 16 | 0.0017 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 304,570 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.9 % | 304,787 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.99 % | 304,836 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
