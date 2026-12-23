# Scenario S1_M10_K100: 1 satellite, 10 APs, 100 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 589.02 | 0.000 / 0.000 | 0 / 20 | 1.9e-06 | 17.9 / 100 | 0.000 | 81.4 |
| **Guard k=5** | 8,500 | **528.55** | 10.414 / 32.608 | — | — | 17.5 / 100 | 0.000 | 1.9 |
| GA | 8,500 | 560.57 | 4.526 / 21.854 | 7 / 13 | 0.12 | 27.6 / 100 | 0.000 | 1.8 |
| HGA | 8,500 | 576.56 | 2.011 / 18.587 | 5 / 15 | 0.0094 | 26.8 / 100 | 0.000 | 1.7 |
| GA | 6,020 | 484.04 | 18.176 / 32.739 | 16 / 4 | 0.012 | — | — | — |
| HGA | 6,020 | 520.58 | 11.424 / 24.523 | 12 / 8 | 0.52 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 310,342 | 20/20 | not reached | 5/20 | guard misses (5/20 reached) |
| 99.9 % | 327,742 | 20/20 | not reached | 0/20 | guard misses (0/20 reached) |
| 99.99 % | 328,817 | 20/20 | not reached | 0/20 | guard misses (0/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
