# Scenario S1_M10_K25: 1 satellite, 10 APs, 25 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 391.96 | 0.000 / 0.000 | 1 / 14 | 0.00012 | 5.8 / 25 | 0.000 | 51.1 |
| **Guard k=5** | 8,500 | **390.37** | 0.429 / 6.759 | — | — | 5.2 / 25 | 0.000 | 1.2 |
| GA | 8,500 | 383.67 | 1.984 / 12.017 | 13 / 6 | 0.14 | 5.7 / 25 | 0.000 | 1.1 |
| HGA | 8,500 | 387.11 | 1.405 / 9.650 | 14 / 5 | 0.06 | 5.7 / 25 | 0.000 | 1.1 |
| GA | 6,020 | 383.11 | 2.134 / 12.025 | 13 / 6 | 0.045 | — | — | — |
| HGA | 6,020 | 386.61 | 1.534 / 9.700 | 17 / 3 | 0.014 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 8,271 | 20/20 | 2,250 | 18/20 | 3.7× |
| 99.9 % | 20,464 | 20/20 | 3,350 | 17/20 | 6.1× |
| 99.99 % | 136,470 | 20/20 | 5,810 | 12/20 | 23.5× |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
