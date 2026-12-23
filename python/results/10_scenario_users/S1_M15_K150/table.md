# Scenario S1_M15_K150: 1 satellite, 15 APs, 150 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 732.01 | 0.000 / 0.000 | 4 / 16 | 0.0056 | 53.9 / 150 | 0.000 | 104.8 |
| **Guard k=5** | 8,500 | **686.67** | 5.331 / 29.031 | — | — | 49.3 / 150 | 0.000 | 2.4 |
| GA | 8,500 | 679.37 | 6.556 / 26.234 | 13 / 7 | 0.12 | 87.2 / 150 | 0.000 | 2.2 |
| HGA | 8,500 | 681.52 | 6.275 / 24.918 | 14 / 6 | 0.19 | 78.0 / 150 | 0.000 | 2.2 |
| GA | 6,020 | 673.93 | 7.238 / 28.271 | 14 / 6 | 0.012 | — | — | — |
| HGA | 6,020 | 675.24 | 7.090 / 27.583 | 14 / 6 | 0.033 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 300,161 | 20/20 | not reached | 8/20 | guard misses (8/20 reached) |
| 99.9 % | 313,526 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.99 % | 319,796 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
