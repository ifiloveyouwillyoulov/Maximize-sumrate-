# Scenario S1_M70_K50: 1 satellite, 70 APs, 50 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 5441.39 | 0.000 / 0.000 | 10 / 10 | 0.73 | 50.0 / 50 | 9.846 | 68.0 |
| **Guard k=5** | 8,500 | **5406.33** | 0.178 / 10.745 | — | — | 50.0 / 50 | 9.021 | 1.6 |
| GA | 8,500 | 5665.49 | -4.619 / 3.747 | 5 / 15 | 0.0064 | 50.0 / 50 | 9.775 | 1.2 |
| HGA | 8,500 | 5627.45 | -3.925 / 8.039 | 4 / 16 | 0.033 | 50.0 / 50 | 9.230 | 1.2 |
| GA | 6,020 | 5602.04 | -3.433 / 5.083 | 5 / 15 | 0.04 | — | — | — |
| HGA | 6,020 | 5584.15 | -3.133 / 9.133 | 4 / 16 | 0.064 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 324,600 | 20/20 | 7,210 | 11/20 | 45.0× |
| 99.9 % | 335,675 | 20/20 | not reached | 10/20 | guard misses (10/20 reached) |
| 99.99 % | 339,224 | 20/20 | not reached | 10/20 | guard misses (10/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
