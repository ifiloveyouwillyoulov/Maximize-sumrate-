# Scenario S1_M10_K10: 1 satellite, 10 APs, 10 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 484.32 | 0.000 / 0.000 | 5 / 15 | 0.0083 | 10.0 / 10 | 4.632 | 39.2 |
| **Guard k=5** | 8,500 | **379.93** | -2532.553 / 101.118 | — | — | 10.0 / 10 | 4.289 | 1.0 |
| GA | 8,500 | 192.62 | 80.492 / 428.828 | 15 / 4 | 0.0039 | 10.0 / 10 | 3.510 | 0.9 |
| HGA | 8,500 | 159.87 | 81.601 / 292.906 | 16 / 4 | 0.0014 | 10.0 / 10 | 3.560 | 0.9 |
| GA | 6,020 | 189.36 | 81.196 / 429.480 | 15 / 4 | 0.0028 | — | — | — |
| HGA | 6,020 | 158.77 | 81.782 / 292.979 | 16 / 4 | 0.0014 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 333,462 | 20/20 | not reached | 7/20 | guard misses (7/20 reached) |
| 99.9 % | 337,254 | 20/20 | not reached | 6/20 | guard misses (6/20 reached) |
| 99.99 % | 340,228 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
