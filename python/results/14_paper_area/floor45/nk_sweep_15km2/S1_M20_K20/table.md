# Scenario S1_M20_K20: 1 satellite, 20 APs, 20 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 717.44 | 0.000 / 0.000 | 2 / 18 | 0.0001 | 20.0 / 20 | 3.809 | 43.4 |
| **Guard k=5** | 8,500 | **498.82** | 86.587 / 1164.846 | — | — | 20.0 / 20 | 3.184 | 1.0 |
| GA | 8,500 | 483.97 | 98.933 / 1185.785 | 8 / 11 | 0.77 | 20.0 / 20 | 3.190 | 0.9 |
| HGA | 8,500 | 377.53 | 52.413 / 272.287 | 11 / 9 | 0.67 | 20.0 / 20 | 3.371 | 0.9 |
| GA | 6,020 | 468.75 | 100.834 / 1195.565 | 11 / 9 | 0.6 | — | — | — |
| HGA | 6,020 | 372.64 | 70.312 / 460.589 | 11 / 9 | 0.57 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 330,533 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.9 % | 339,806 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |
| 99.99 % | 340,534 | 20/20 | not reached | 2/20 | guard misses (2/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
