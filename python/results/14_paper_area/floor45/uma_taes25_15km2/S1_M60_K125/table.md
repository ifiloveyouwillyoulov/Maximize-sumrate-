# Scenario S1_M60_K125: 1 satellite, 60 APs, 125 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 6691.58 | 0.000 / 0.000 | 10 / 10 | 0.73 | 125.0 / 125 | 4.660 | 158.5 |
| **Guard k=5** | 8,500 | **6934.71** | -16968.828 / 100.007 | — | — | 125.0 / 125 | 4.867 | 3.8 |
| GA | 8,500 | 5193.94 | -2256.645 / 100.111 | 13 / 7 | 0.09 | 125.0 / 125 | 3.726 | 2.5 |
| HGA | 8,500 | 3991.65 | -2125.287 / 100.172 | 15 / 5 | 0.0049 | 125.0 / 125 | 3.476 | 2.5 |
| GA | 6,020 | 4025.35 | -2112.390 / 100.145 | 16 / 4 | 0.001 | — | — | — |
| HGA | 6,020 | 3335.66 | -2106.783 / 100.178 | 15 / 5 | 0.0017 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 320,802 | 20/20 | 6,570 | 11/20 | 48.8× |
| 99.9 % | 322,805 | 20/20 | not reached | 10/20 | guard misses (10/20 reached) |
| 99.99 % | 325,314 | 20/20 | not reached | 10/20 | guard misses (10/20 reached) |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
