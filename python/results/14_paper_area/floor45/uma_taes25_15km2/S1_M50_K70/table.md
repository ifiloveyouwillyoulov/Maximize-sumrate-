# Scenario S1_M50_K70: 1 satellite, 50 APs, 70 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 4483.98 | 0.000 / 0.000 | 11 / 9 | 0.81 | 70.0 / 70 | 4.882 | 76.1 |
| **Guard k=5** | 8,500 | **4922.53** | -11697.572 / 11.252 | — | — | 70.0 / 70 | 5.307 | 1.7 |
| GA | 8,500 | 3968.83 | -6343.586 / 100.065 | 7 / 13 | 0.99 | 70.0 / 70 | 4.813 | 1.4 |
| HGA | 8,500 | 4589.58 | -11065.397 / 100.028 | 6 / 14 | 0.41 | 70.0 / 70 | 5.167 | 1.4 |
| GA | 6,020 | 3889.34 | -5408.193 / 100.068 | 8 / 12 | 0.73 | — | — | — |
| HGA | 6,020 | 4345.11 | -10102.599 / 100.030 | 7 / 13 | 0.87 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 317,484 | 20/20 | 6,260 | 11/20 | 50.7× |
| 99.9 % | 330,393 | 20/20 | 6,740 | 11/20 | 49.0× |
| 99.99 % | 330,806 | 20/20 | 6,760 | 11/20 | 48.9× |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
