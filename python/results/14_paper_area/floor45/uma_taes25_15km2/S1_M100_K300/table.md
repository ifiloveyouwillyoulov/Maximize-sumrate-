# Scenario S1_M100_K300: 1 satellite, 100 APs, 300 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 1431.16 | 0.000 / 0.000 | 4 / 16 | 0.076 | 300.0 / 300 | 1.995 | 515.5 |
| **Guard k=5** | 8,500 | **1484.25** | -287.442 / 1098.557 | — | — | 300.0 / 300 | 1.226 | 12.5 |
| GA | 8,500 | -16.27 | 270.685 / 941.325 | 12 / 8 | 0.33 | 300.0 / 300 | 0.298 | 8.3 |
| HGA | 8,500 | -18.35 | 360.352 / 1456.433 | 11 / 9 | 0.41 | 299.9 / 300 | 0.581 | 8.4 |
| GA | 6,020 | -21.76 | 396.359 / 1120.660 | 15 / 5 | 0.017 | — | — | — |
| HGA | 6,020 | -23.35 | 492.845 / 1645.901 | 14 / 6 | 0.03 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 334,521 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.9 % | 335,271 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.99 % | 335,900 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
