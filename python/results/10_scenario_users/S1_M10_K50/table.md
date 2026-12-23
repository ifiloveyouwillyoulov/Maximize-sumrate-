# Scenario S1_M10_K50: 1 satellite, 10 APs, 50 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 475.09 | 0.000 / 0.000 | 1 / 19 | 3.8e-06 | 9.8 / 50 | 0.000 | 58.4 |
| **Guard k=5** | 8,500 | **463.29** | 2.496 / 13.228 | — | — | 8.7 / 50 | 0.000 | 1.3 |
| GA | 8,500 | 466.07 | 1.949 / 8.790 | 7 / 13 | 0.33 | 11.4 / 50 | 0.000 | 1.3 |
| HGA | 8,500 | 468.07 | 1.539 / 8.695 | 5 / 15 | 0.058 | 11.9 / 50 | 0.000 | 1.3 |
| GA | 6,020 | 465.61 | 2.055 / 8.809 | 7 / 13 | 0.39 | — | — | — |
| HGA | 6,020 | 465.79 | 2.044 / 11.500 | 5 / 15 | 0.09 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 134,597 | 20/20 | 4,440 | 12/20 | 30.3× |
| 99.9 % | 314,416 | 20/20 | not reached | 3/20 | guard misses (3/20 reached) |
| 99.99 % | 315,534 | 20/20 | not reached | 1/20 | guard misses (1/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
