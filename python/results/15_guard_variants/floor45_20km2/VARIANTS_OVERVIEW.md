# Guard variants — sizes of GECCO '26 at its 20 km², floor 4.5 Mbps (PROGRESS §33)

Each variant keeps MetaDE (same Evolver, PDE executor, θ space); only the θ library and the θ choice change. Same target channels, executor seeds and GA/HGA/fresh results as §27 (results/10_scenario_users; no rate floor, so every arm is feasible). Cell entries: verdict vs GA (W = Wilcoxon p < 0.05 and guard wins on > 10 of 20 channels, L = significant loss, · = tie) and the number of channels where the variant beats GA.

| M/K | feas fresh/GA/HGA | V0 guard [8,500] | V1 lib5-src [6,020] | V2 pool-src [6,020] | V3 pool-frace [6,020] | V4 top2-150 [9,040] | V5 top3-60-150 [10,260] | V6 top3-guarded [10,260] | Spearman src→tgt (lib5) |
|---|---|---|---|---|---|---|---|---|---|
| 5/5 | 20/18/19 | **W** 15 | · 10 | **W** 19 | **W** 19 | **W** 19 | **W** 19 | **W** 20 | +0.40 |
| 10/10 | 19/11/9 | **W** 15 | · 11 | · 13 | · 13 | **W** 18 | **W** 17 | **W** 17 | -0.60 |
| 15/15 | 13/3/3 | · 12 | **W** 18 | **W** 18 | **W** 18 | **W** 18 | **W** 19 | **W** 19 | +0.80 |
| 30/60 | 9/6/6 | L 5 | · 7 | · 7 | · 7 | · 10 | · 8 | · 9 | +0.82 |

Tally over 4 cells — win / tie / loss:

| Variant | calls | vs GA | vs HGA | vs fresh |
|---|---|---|---|---|
| V0 guard | 8,500 | 2/1/1 | 3/0/1 | 0/1/3 |
| V1 lib5-src | 6,020 | 1/3/0 | 1/3/0 | 0/0/4 |
| V2 pool-src | 6,020 | 2/2/0 | 3/1/0 | 0/1/3 |
| V3 pool-frace | 6,020 | 2/2/0 | 3/1/0 | 0/1/3 |
| V4 top2-150 | 9,040 | 3/1/0 | 3/1/0 | 0/3/1 |
| V5 top3-60-150 | 10,260 | 3/1/0 | 3/1/0 | 0/4/0 |
| V6 top3-guarded | 10,260 | 3/1/0 | 3/1/0 | 0/4/0 |
