# Scenario S1_M10_K200: 1 satellite, 10 APs, 200 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 692.17 | 0.000 / 0.000 | 5 / 15 | 0.0073 | 67.1 / 200 | 0.000 | 145.1 |
| **Guard k=5** | 8,500 | **681.28** | 1.412 / 7.674 | — | — | 81.1 / 200 | 0.000 | 3.4 |
| GA | 8,500 | 673.20 | 2.479 / 19.208 | 10 / 10 | 0.45 | 114.8 / 200 | 0.000 | 3.2 |
| HGA | 8,500 | 675.18 | 2.202 / 17.564 | 9 / 11 | 0.87 | 107.0 / 200 | 0.000 | 3.2 |
| GA | 6,020 | 670.78 | 2.847 / 19.911 | 12 / 8 | 0.097 | — | — | — |
| HGA | 6,020 | 672.67 | 2.562 / 19.274 | 11 / 9 | 0.31 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 301,806 | 20/20 | not reached | 9/20 | guard misses (9/20 reached) |
| 99.9 % | 328,812 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |
| 99.99 % | 331,765 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
