# Scenario S1_M50_K50: 1 satellite, 50 APs, 50 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 4329.55 | 0.000 / 0.000 | 6 / 14 | 0.097 | 50.0 / 50 | 7.347 | 59.7 |
| **Guard k=5** | 8,500 | **4230.29** | 1.455 / 15.208 | — | — | 50.0 / 50 | 6.880 | 1.4 |
| GA | 8,500 | 4502.68 | -4.890 / 16.396 | 2 / 18 | 0.00026 | 50.0 / 50 | 6.395 | 1.0 |
| HGA | 8,500 | 4438.91 | -3.477 / 14.970 | 5 / 15 | 0.0083 | 50.0 / 50 | 6.758 | 1.0 |
| GA | 6,020 | 4261.63 | 0.489 / 100.013 | 3 / 17 | 0.0064 | — | — | — |
| HGA | 6,020 | 4384.92 | -2.210 / 18.423 | 6 / 14 | 0.048 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 329,236 | 20/20 | not reached | 7/20 | guard misses (7/20 reached) |
| 99.9 % | 334,747 | 20/20 | not reached | 6/20 | guard misses (6/20 reached) |
| 99.99 % | 334,930 | 20/20 | not reached | 6/20 | guard misses (6/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
