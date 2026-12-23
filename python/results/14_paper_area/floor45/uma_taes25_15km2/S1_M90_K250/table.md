# Scenario S1_M90_K250: 1 satellite, 90 APs, 250 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 6997.18 | 0.000 / 0.000 | 4 / 16 | 0.0014 | 250.0 / 250 | 3.268 | 422.8 |
| **Guard k=5** | 8,500 | **1314.33** | 196.516 / 2412.986 | — | — | 249.9 / 250 | 2.182 | 10.0 |
| GA | 8,500 | -10.79 | 355.192 / 5107.919 | 13 / 7 | 0.0094 | 249.9 / 250 | 1.312 | 6.7 |
| HGA | 8,500 | 1147.32 | 163.219 / 1539.422 | 14 / 6 | 0.053 | 250.0 / 250 | 1.176 | 6.7 |
| GA | 6,020 | -14.03 | 426.607 / 6185.688 | 17 / 3 | 0.00059 | — | — | — |
| HGA | 6,020 | -14.58 | 243.537 / 1913.998 | 17 / 3 | 8.2e-05 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 334,586 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.9 % | 334,864 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.99 % | 334,904 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
