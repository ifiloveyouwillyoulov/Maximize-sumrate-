# Guard variants, robustness checks — small sizes of GECCO '24 / '26, floor 4.5 Mbps, 15 km² (PROGRESS §33)

θ choices are frozen from the 5 source channels; nothing is re-tuned. Verdict: W = Wilcoxon p < 0.05 and more than 10 of 20 channel wins, L = significant loss, · = tie; the number is the channels won. Online calls: V0 8,500, V1/V2 6,020, V4 9,040; GA/HGA 8,500 (untuned).

## (a) 20 new target channels (seeds 8200–8219)

Entry: vs GA / vs HGA (channels meeting the floor).

| M/K | feas GA/HGA | V0 guard | V1 lib5-src | V2 pool-src | V4 top2-150 |
|---|---|---|---|---|---|
| 3/5 | 17/17 | **W** 18 / **W** 19 (20) | **W** 19 / **W** 19 (20) | **W** 17 / **W** 19 (20) | **W** 17 / **W** 19 (20) |
| 4/5 | 17/18 | **W** 18 / **W** 17 (20) | **W** 16 / **W** 16 (18) | **W** 17 / **W** 16 (19) | **W** 20 / **W** 19 (20) |
| 5/5 | 14/13 | **W** 18 / **W** 19 (20) | **W** 16 / **W** 18 (19) | **W** 17 / **W** 17 (18) | **W** 19 / **W** 20 (20) |
| 15/15 | 8/8 | · 14 / **W** 13 (14) | · 14 / **W** 14 (14) | **W** 17 / **W** 16 (16) | **W** 16 / **W** 15 (16) |

Tally — win / tie / loss:

| Variant | vs GA | vs HGA |
|---|---|---|
| V0 guard | 3/1/0 | 4/0/0 |
| V1 lib5-src | 3/1/0 | 4/0/0 |
| V2 pool-src | 4/0/0 | 4/0/0 |
| V4 top2-150 | 4/0/0 | 4/0/0 |

## (b) θ picked in a neighbouring cell, used on this cell's §27 targets (8100–8119)

Donors: the 2 nearest cells in (log M, log K). `vs own-cell pick` compares with the θ this cell picks itself.

| M/K | θ used | feas | vs GA | vs HGA | vs own-cell pick |
|---|---|---|---|---|---|
| 3/5 | V1 from 4/5 | 20 | **W** 19 | **W** 19 | · 15 |
| 3/5 | V2 from 4/5 | 20 | **W** 15 | **W** 19 | · 10 |
| 3/5 | V1 from 5/5 | 20 | **W** 19 | **W** 18 | · 10 |
| 3/5 | V2 from 5/5 | 20 | **W** 20 | **W** 19 | · 9 |
| 4/5 | V1 from 5/5 | 20 | · 14 | **W** 16 | L 5 |
| 4/5 | V2 from 5/5 | 20 | **W** 16 | **W** 18 | · 8 |
| 4/5 | V1 from 3/5 | 19 | **W** 17 | **W** 17 | L 6 |
| 4/5 | V2 from 3/5 | 19 | **W** 19 | **W** 18 | · 10 |
| 5/5 | V1 from 4/5 | 20 | **W** 19 | **W** 18 | · 11 |
| 5/5 | V2 from 4/5 | 20 | **W** 16 | · 13 | · 11 |
| 5/5 | V1 from 3/5 | 19 | **W** 20 | **W** 20 | · 9 |
| 5/5 | V2 from 3/5 | 19 | **W** 18 | **W** 18 | · 14 |
| 15/15 | V1 from 5/5 | 11 | **W** 13 | · 14 | · 7 |
| 15/15 | V2 from 5/5 | 12 | **W** 16 | **W** 17 | · 7 |
| 15/15 | V1 from 4/5 | 10 | **W** 16 | **W** 16 | · 7 |
| 15/15 | V2 from 4/5 | 7 | · 9 | · 12 | L 6 |

Tally — win / tie / loss:

| θ from neighbour | vs GA | vs HGA | vs own-cell pick |
|---|---|---|---|
| V1 | 7/1/0 | 7/1/0 | 0/6/2 |
| V2 | 7/1/0 | 6/2/0 | 0/7/1 |
