# Scenario S1_M100_K100: 1 satellite, 100 APs, 100 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 9733.89 | 0.000 / 0.000 | 5 / 15 | 0.22 | 100.0 / 100 | 6.768 | 113.9 |
| **Guard k=5** | 8,500 | **9394.56** | 2.953 / 16.578 | — | — | 100.0 / 100 | 6.530 | 2.8 |
| GA | 8,500 | 10000.93 | -3.460 / 8.075 | 4 / 16 | 0.0027 | 100.0 / 100 | 5.591 | 1.6 |
| HGA | 8,500 | 9714.46 | -0.762 / 100.004 | 3 / 17 | 0.0073 | 100.0 / 100 | 5.228 | 1.6 |
| GA | 6,020 | 9791.56 | -1.293 / 14.618 | 4 / 16 | 0.027 | — | — | — |
| HGA | 6,020 | 9432.18 | 2.034 / 100.035 | 3 / 17 | 0.036 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 309,881 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |
| 99.9 % | 313,438 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |
| 99.99 % | 322,822 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
