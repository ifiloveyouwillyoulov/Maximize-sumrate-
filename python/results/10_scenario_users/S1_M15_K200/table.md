# Scenario S1_M15_K200: 1 satellite, 15 APs, 200 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 865.00 | 0.000 / 0.000 | 3 / 17 | 0.0027 | 98.0 / 200 | 0.000 | 159.9 |
| **Guard k=5** | 8,500 | **849.05** | 1.673 / 18.129 | — | — | 98.8 / 200 | 0.000 | 3.6 |
| GA | 8,500 | 854.47 | 0.995 / 18.301 | 5 / 15 | 0.017 | 155.3 / 200 | 0.000 | 3.1 |
| HGA | 8,500 | 855.95 | 0.816 / 18.274 | 4 / 16 | 0.0042 | 149.2 / 200 | 0.000 | 3.3 |
| GA | 6,020 | 852.25 | 1.261 / 18.596 | 6 / 14 | 0.07 | — | — | — |
| HGA | 6,020 | 854.01 | 1.055 / 18.525 | 6 / 14 | 0.021 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 297,292 | 20/20 | 8,220 | 11/20 | 36.2× |
| 99.9 % | 322,701 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.99 % | 322,854 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
