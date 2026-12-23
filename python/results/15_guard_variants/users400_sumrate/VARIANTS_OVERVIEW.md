# Guard variants — §27 grid, sum-rate, 400 km² (PROGRESS §33)

Each variant keeps MetaDE (same Evolver, PDE executor, θ space); only the θ library and the θ choice change. Same target channels, executor seeds and GA/HGA/fresh results as §27 (results/10_scenario_users; no rate floor, so every arm is feasible). Cell entries: verdict vs GA (W = Wilcoxon p < 0.05 and guard wins on > 10 of 20 channels, L = significant loss, · = tie) and the number of channels where the variant beats GA.

| M/K | feas fresh/GA/HGA | V0 guard [8,500] | V1 lib5-src [6,020] | V2 pool-src [6,020] | V3 pool-frace [6,020] | V4 top2-150 [9,040] | V5 top3-60-150 [10,260] | V6 top3-guarded [10,260] | Spearman src→tgt (lib5) |
|---|---|---|---|---|---|---|---|---|---|
| 10/50 | 20/20/20 | · 7 | · 9 | **W** 13 | **W** 13 | **W** 12 | **W** 13 | **W** 12 | +0.95 |
| 10/100 | 20/20/20 | · 7 | **W** 14 | **W** 14 | **W** 14 | · 12 | · 12 | · 12 | +0.97 |
| 10/150 | 20/20/20 | · 11 | **W** 17 | **W** 16 | **W** 16 | **W** 18 | **W** 18 | **W** 17 | +0.90 |
| 10/200 | 20/20/20 | · 10 | · 13 | **W** 16 | **W** 16 | **W** 17 | **W** 17 | **W** 16 | +0.90 |
| 15/50 | 20/20/20 | L 5 | · 8 | · 8 | · 8 | · 9 | · 9 | · 9 | +0.97 |
| 15/100 | 20/20/20 | · 11 | · 12 | · 6 | · 6 | · 8 | · 11 | · 7 | -0.05 |
| 15/150 | 20/20/20 | · 13 | **W** 13 | **W** 18 | **W** 18 | **W** 18 | **W** 19 | **W** 18 | +0.95 |
| 15/200 | 20/20/20 | L 5 | · 13 | **W** 13 | **W** 13 | **W** 13 | **W** 12 | **W** 13 | +0.90 |

Tally over 8 cells — win / tie / loss:

| Variant | calls | vs GA | vs HGA | vs fresh |
|---|---|---|---|---|
| V0 guard | 8,500 | 0/6/2 | 0/5/3 | 0/0/8 |
| V1 lib5-src | 6,020 | 3/5/0 | 1/7/0 | 0/3/5 |
| V2 pool-src | 6,020 | 6/2/0 | 3/5/0 | 0/4/4 |
| V3 pool-frace | 6,020 | 6/2/0 | 3/5/0 | 0/4/4 |
| V4 top2-150 | 9,040 | 5/3/0 | 3/5/0 | 0/4/4 |
| V5 top3-60-150 | 10,260 | 5/3/0 | 3/5/0 | 0/6/2 |
| V6 top3-guarded | 10,260 | 5/3/0 | 3/5/0 | 0/3/5 |
