# Scenario S1_M10_K10: 1 satellite, 10 APs, 10 users

Sum-rate, 20 target channels (seeds 8100–8119), every arm on the same channels. Guard library: 5 theta from seeds 8000–8004, built once for 1,825,200 calls.

## Algorithm comparison

| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) | Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |
|---|---|---|---|---|---|---|---|---|
| Fresh MetaDE | 365,040 | 300.86 | 0.000 / 0.000 | 0 / 0 | 1 | 2.2 / 10 | 0.000 | 46.1 |
| **Guard k=5** | 8,500 | **300.86** | 0.000 / 0.000 | — | — | 2.2 / 10 | 0.000 | 1.0 |
| GA | 8,500 | 296.23 | 1.861 / 13.555 | 4 / 0 | 0.12 | 2.2 / 10 | 0.000 | 1.0 |
| HGA | 8,500 | 296.69 | 1.563 / 16.264 | 3 / 0 | 0.25 | 2.3 / 10 | 0.000 | 1.0 |
| GA | 6,020 | 293.76 | 2.674 / 16.264 | 6 / 0 | 0.031 | — | — | — |
| HGA | 6,020 | 296.14 | 1.707 / 16.264 | 4 / 0 | 0.12 | — | — | — |

Wins/losses count channels where the guard is more than 0.001 Mbps above/below. Served = users above 0.01 Mbps.

## Fresh vs guard: calls needed to reach the same fitness

Target = (1 − ε) × fresh final value of that channel. Calls counted up to the first time the best-so-far reaches the target. Median over channels; solved = channels where the target is reached at all.

| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |
|---|---|---|---|---|---|
| 99 % | 1,482 | 20/20 | 1,050 | 20/20 | 1.4× |
| 99.9 % | 1,966 | 20/20 | 1,300 | 20/20 | 1.5× |
| 99.99 % | 4,075 | 20/20 | 2,000 | 20/20 | 2.0× |

Full runs for comparison: fresh 365,040 calls, guard 8,500 calls (42.9×). The library cost is paid once, not per channel.

Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`.
