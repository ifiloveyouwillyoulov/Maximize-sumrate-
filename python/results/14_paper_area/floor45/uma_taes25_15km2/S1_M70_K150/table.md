# Scenario S1_M70_K150: 1 satellite, 70 APs, 150 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 7553.25 | 0.000 / 0.000 | 12 / 8 | 0.41 | 150.0 / 150 | 4.306 | 162.5 |
| **Guard k=5** | 8,500 | **8113.01** | -8095.753 / 100.013 | — | — | 150.0 / 150 | 4.440 | 4.3 |
| GA | 8,500 | 4984.82 | -2559.576 / 100.057 | 17 / 3 | 0.0001 | 150.0 / 150 | 3.658 | 2.6 |
| HGA | 8,500 | 3943.92 | 26.889 / 100.063 | 17 / 3 | 0.00017 | 150.0 / 150 | 3.735 | 2.6 |
| GA | 6,020 | 4369.26 | 23.292 / 100.088 | 19 / 1 | 3.8e-06 | — | — | — |
| HGA | 6,020 | 3053.50 | 37.976 / 100.065 | 18 / 2 | 2.7e-05 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 332,421 | 20/20 | 6,590 | 13/20 | 50.4× |
| 99.9 % | 333,581 | 20/20 | 6,760 | 12/20 | 49.3× |
| 99.99 % | 334,372 | 20/20 | 6,770 | 12/20 | 49.4× |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
