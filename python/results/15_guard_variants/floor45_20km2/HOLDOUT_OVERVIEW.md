# Guard variants, robustness checks — sizes of GECCO '26 at its 20 km², floor 4.5 Mbps (PROGRESS §33)

θ choices are frozen from the 5 source channels; nothing is re-tuned. Verdict: W = Wilcoxon p < 0.05 and more than 10 of 20 channel wins, L = significant loss, · = tie; the number is the channels won. Online calls: V0 8,500, V1/V2 6,020, V4 9,040; GA/HGA 8,500 (untuned).

## (a) 20 new target channels (seeds 8200–8219)

Entry: vs GA / vs HGA (channels meeting the floor).

| M/K | feas GA/HGA | V0 guard | V1 lib5-src | V2 pool-src | V4 top2-150 |
|---|---|---|---|---|---|
| 5/5 | 15/14 | **W** 15 / **W** 17 (20) | **W** 13 / **W** 15 (19) | **W** 18 / **W** 20 (19) | **W** 18 / **W** 20 (20) |
| 10/10 | 8/9 | **W** 17 / **W** 17 (13) | · 11 / · 13 (9) | **W** 20 / **W** 19 (14) | **W** 20 / **W** 19 (14) |
| 15/15 | 6/5 | · 10 / · 9 (8) | **W** 16 / **W** 16 (9) | **W** 16 / **W** 16 (9) | · 14 / **W** 17 (10) |
| 30/60 | 5/3 | L 4 / · 8 (3) | · 9 / · 11 (6) | · 7 / · 11 (6) | · 14 / · 12 (8) |

Tally — win / tie / loss:

| Variant | vs GA | vs HGA |
|---|---|---|
| V0 guard | 2/1/1 | 2/2/0 |
| V1 lib5-src | 2/2/0 | 2/2/0 |
| V2 pool-src | 3/1/0 | 3/1/0 |
| V4 top2-150 | 2/2/0 | 3/1/0 |

## (b) θ picked in a neighbouring cell, used on this cell's §27 targets (8100–8119)

Donors: the 2 nearest cells in (log M, log K). `vs own-cell pick` compares with the θ this cell picks itself.

| M/K | θ used | feas | vs GA | vs HGA | vs own-cell pick |
|---|---|---|---|---|---|
| 5/5 | V1 from 10/10 | 19 | · 14 | · 15 | · 10 |
| 5/5 | V2 from 10/10 | 20 | **W** 18 | **W** 17 | · 9 |
| 5/5 | V1 from 15/15 | 20 | **W** 18 | **W** 16 | · 12 |
| 5/5 | V2 from 15/15 | 20 | **W** 18 | **W** 16 | · 9 |
| 10/10 | V1 from 15/15 | 19 | **W** 19 | **W** 20 | **W** 19 |
| 10/10 | V2 from 15/15 | 19 | **W** 19 | **W** 20 | **W** 13 |
| 10/10 | V1 from 5/5 | 14 | · 9 | · 12 | · 8 |
| 10/10 | V2 from 5/5 | 18 | **W** 17 | **W** 19 | · 13 |
| 15/15 | V1 from 10/10 | 4 | · 11 | · 11 | L 3 |
| 15/15 | V2 from 10/10 | 7 | **W** 17 | **W** 19 | · 7 |
| 15/15 | V1 from 30/60 | 7 | · 12 | · 12 | · 7 |
| 15/15 | V2 from 30/60 | 4 | · 9 | · 11 | L 3 |
| 30/60 | V1 from 15/15 | 6 | · 10 | · 12 | · 14 |
| 30/60 | V2 from 15/15 | 6 | · 10 | · 12 | · 12 |
| 30/60 | V1 from 10/10 | 1 | L 5 | L 6 | L 7 |
| 30/60 | V2 from 10/10 | 9 | · 12 | · 11 | · 15 |

Tally — win / tie / loss:

| θ from neighbour | vs GA | vs HGA | vs own-cell pick |
|---|---|---|---|
| V1 | 2/5/1 | 2/5/1 | 1/5/2 |
| V2 | 5/3/0 | 5/3/0 | 1/6/1 |
