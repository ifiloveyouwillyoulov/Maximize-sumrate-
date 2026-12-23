# Guard variants — small sizes of GECCO '24 / '26, floor 4.5 Mbps, 15 km² (PROGRESS §33)

Each variant keeps MetaDE (same Evolver, PDE executor, θ space); only the θ library and the θ choice change. Same target channels, executor seeds and GA/HGA/fresh results as §27 (results/10_scenario_users; no rate floor, so every arm is feasible). Cell entries: verdict vs GA (W = Wilcoxon p < 0.05 and guard wins on > 10 of 20 channels, L = significant loss, · = tie) and the number of channels where the variant beats GA.

| M/K | feas fresh/GA/HGA | V0 guard [8,500] | V1 lib5-src [6,020] | V2 pool-src [6,020] | V3 pool-frace [6,020] | V4 top2-150 [9,040] | V5 top3-60-150 [10,260] | V6 top3-guarded [10,260] | Spearman src→tgt (lib5) |
|---|---|---|---|---|---|---|---|---|---|
| 3/5 | 20/19/19 | **W** 19 | **W** 17 | **W** 19 | **W** 19 | **W** 20 | **W** 20 | **W** 20 | +0.90 |
| 4/5 | 20/19/19 | **W** 17 | **W** 18 | · 14 | · 14 | **W** 18 | **W** 20 | **W** 20 | +0.70 |
| 5/5 | 20/17/17 | **W** 18 | **W** 17 | **W** 16 | **W** 16 | **W** 20 | **W** 20 | **W** 20 | +0.70 |
| 15/15 | 14/7/7 | · 9 | **W** 15 | **W** 18 | **W** 18 | **W** 18 | **W** 16 | **W** 17 | +0.56 |

Tally over 4 cells — win / tie / loss:

| Variant | calls | vs GA | vs HGA | vs fresh |
|---|---|---|---|---|
| V0 guard | 8,500 | 3/1/0 | 4/0/0 | 0/0/4 |
| V1 lib5-src | 6,020 | 4/0/0 | 4/0/0 | 0/1/3 |
| V2 pool-src | 6,020 | 3/1/0 | 2/2/0 | 0/1/3 |
| V3 pool-frace | 6,020 | 3/1/0 | 2/2/0 | 0/1/3 |
| V4 top2-150 | 9,040 | 4/0/0 | 4/0/0 | 0/2/2 |
| V5 top3-60-150 | 10,260 | 4/0/0 | 4/0/0 | 0/3/1 |
| V6 top3-guarded | 10,260 | 4/0/0 | 4/0/0 | 0/2/2 |
