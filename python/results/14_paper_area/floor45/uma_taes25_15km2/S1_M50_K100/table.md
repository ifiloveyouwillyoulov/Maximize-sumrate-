# Scenario S1_M50_K100: 1 satellite, 50 APs, 100 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 4334.01 | 0.000 / 0.000 | 4 / 16 | 0.0064 | 100.0 / 100 | 3.968 | 101.2 |
| **Guard k=5** | 8,500 | **2777.16** | -21864.591 / 178.538 | — | — | 100.0 / 100 | 3.836 | 2.5 |
| GA | 8,500 | 4193.75 | -29860.636 / 100.086 | 4 / 16 | 0.00039 | 100.0 / 100 | 3.650 | 1.8 |
| HGA | 8,500 | 3223.49 | -23377.550 / 280.715 | 8 / 12 | 0.39 | 100.0 / 100 | 3.389 | 1.8 |
| GA | 6,020 | 3848.60 | -27521.739 / 125.891 | 4 / 16 | 0.002 | — | — | — |
| HGA | 6,020 | 2869.62 | -22660.365 / 313.336 | 8 / 12 | 0.62 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 322,264 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.9 % | 328,487 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |
| 99.99 % | 328,851 | 20/20 | not reached | 4/20 | guard misses (4/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
