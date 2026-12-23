# Scenario S1_M5_K5: 1 satellite, 5 APs, 5 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 264.75 | 0.000 / 0.000 | 3 / 11 | 0.058 | 5.0 / 5 | 4.544 | 53.9 |
| **Guard k=5** | 8,500 | **260.90** | 1.450 / 18.576 | — | — | 5.0 / 5 | 4.549 | 1.2 |
| GA | 8,500 | 235.19 | 16.135 / 103.134 | 15 / 5 | 0.011 | 5.0 / 5 | 4.384 | 1.1 |
| HGA | 8,500 | 242.71 | 10.455 / 102.524 | 15 / 5 | 0.027 | 5.0 / 5 | 4.556 | 1.2 |
| GA | 6,020 | 234.82 | 16.253 / 103.134 | 16 / 4 | 0.0037 | — | — | — |
| HGA | 6,020 | 241.01 | 11.003 / 102.524 | 16 / 4 | 0.0094 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 144,885 | 20/20 | 4,150 | 16/20 | 34.9× |
| 99.9 % | 301,207 | 20/20 | 5,250 | 12/20 | 57.4× |
| 99.99 % | 302,026 | 20/20 | not reached | 9/20 | guard misses (9/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
