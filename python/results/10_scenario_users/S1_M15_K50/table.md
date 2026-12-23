# Scenario S1_M15_K50: 1 satellite, 15 APs, 50 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 510.30 | 0.000 / 0.000 | 0 / 20 | 1.9e-06 | 12.6 / 50 | 0.000 | 61.9 |
| **Guard k=5** | 8,500 | **491.65** | 3.836 / 20.661 | — | — | 10.4 / 50 | 0.000 | 1.5 |
| GA | 8,500 | 497.77 | 2.424 / 18.297 | 5 / 15 | 0.033 | 16.4 / 50 | 0.000 | 1.3 |
| HGA | 8,500 | 497.74 | 2.944 / 15.675 | 5 / 15 | 0.18 | 16.1 / 50 | 0.000 | 1.3 |
| GA | 6,020 | 496.16 | 2.819 / 18.344 | 5 / 15 | 0.07 | — | — | — |
| HGA | 6,020 | 496.68 | 3.217 / 17.448 | 6 / 14 | 0.29 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 201,793 | 20/20 | not reached | 7/20 | guard misses (7/20 reached) |
| 99.9 % | 306,030 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.99 % | 324,042 | 20/20 | not reached | 0/20 | guard misses (0/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
