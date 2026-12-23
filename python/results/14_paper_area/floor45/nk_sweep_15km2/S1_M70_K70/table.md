# Scenario S1_M70_K70: 1 satellite, 70 APs, 70 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 6403.55 | 0.000 / 0.000 | 11 / 9 | 0.7 | 70.0 / 70 | 6.305 | 78.6 |
| **Guard k=5** | 8,500 | **6479.18** | -2.008 / 10.182 | — | — | 70.0 / 70 | 6.573 | 1.9 |
| GA | 8,500 | 6625.11 | -4.364 / 21.455 | 7 / 13 | 0.14 | 70.0 / 70 | 6.153 | 1.3 |
| HGA | 8,500 | 6790.54 | -7.077 / 9.973 | 4 / 16 | 0.0014 | 70.0 / 70 | 6.687 | 1.3 |
| GA | 6,020 | 6505.54 | -2.439 / 27.580 | 7 / 13 | 0.6 | — | — | — |
| HGA | 6,020 | 6713.13 | -5.882 / 11.227 | 4 / 16 | 0.012 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 329,498 | 20/20 | 5,980 | 12/20 | 55.1× |
| 99.9 % | 333,458 | 20/20 | 7,630 | 11/20 | 43.7× |
| 99.99 % | 333,750 | 20/20 | 7,660 | 11/20 | 43.6× |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
