# Scenario S1_M5_K5: 1 satellite, 5 APs, 5 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 285.64 | 0.000 / 0.000 | 4 / 10 | 0.091 | 5.0 / 5 | 4.751 | 22.3 |
| **Guard k=5** | 8,500 | **280.63** | 1.376 / 10.372 | — | — | 5.0 / 5 | 5.066 | 0.5 |
| GA | 8,500 | 216.46 | 25.490 / 103.899 | 18 / 2 | 8.2e-05 | 5.0 / 5 | 5.101 | 0.5 |
| HGA | 8,500 | 237.74 | 21.377 / 102.760 | 18 / 1 | 5.3e-05 | 5.0 / 5 | 4.655 | 0.5 |
| GA | 6,020 | 214.10 | 26.317 / 103.899 | 19 / 1 | 2.7e-05 | — | — | — |
| HGA | 6,020 | 237.02 | 21.634 / 102.761 | 18 / 1 | 3.8e-05 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 171,772 | 20/20 | 4,970 | 15/20 | 34.6× |
| 99.9 % | 297,758 | 20/20 | 5,650 | 15/20 | 52.7× |
| 99.99 % | 312,880 | 20/20 | 7,260 | 12/20 | 43.1× |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
