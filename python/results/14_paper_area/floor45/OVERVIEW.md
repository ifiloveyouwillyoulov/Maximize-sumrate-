# Paper area (15 km²) — floor45

Sum-rate with every R_k >= 4.5 Mbps (ITU-R M.2410). `feas` = channels where the arm meets the floor; Mbps columns average only those channels. 1 satellite, AP path loss `uma` (= TAES '25), 20 target channels per row. Generations scaled to gene length (G = 300 K(S+M)/110); guard, GA and HGA get equal calls, fresh MetaDE 365,040. GA/HGA in the configuration of the recovered GECCO '24 / TAES '25 code (not tuned).

| M | K | G | Calls/arm | GA | HGA | Guard k=5 | Fresh | Guard vs GA p | Guard vs HGA p | Guard: sat only / AP only / both / not served |
|---|---|---|---|---|---|---|---|---|---|---|
| 30 | [24](uma_taes25_15km2/S1_M30_K24/scaled_generations/table.md) | 2029 | 56,920 | 1966.88 (15/20) | 1963.36 (15/20) | **1893.58** (15/20) | 1804.90 (16/20) | 0.39 | 0.73 | 0 / 43 / 57 / 0 % |
| 30 | [60](uma_taes25_15km2/S1_M30_K60/scaled_generations/table.md) | 5073 | 142,120 | 3310.31 (15/20) | 3496.25 (14/20) | **3122.03** (15/20) | 3013.26 (14/20) | 0.058 | 0.18 | 0 / 48 / 52 / 0 % |
| 50 | [70](uma_taes25_15km2/S1_M50_K70/scaled_generations/table.md) | 9736 | 272,740 | 5537.04 (20/20) | 5534.94 (20/20) | **5451.60** (20/20) | 4982.69 (18/20) | 0.16 | 0.053 | 0 / 41 / 59 / 0 % |
| 70 | [50](uma_taes25_15km2/S1_M70_K50/scaled_generations/table.md) | 9682 | 271,180 | 6028.40 (20/20) | 5987.61 (20/20) | **5979.52** (20/20) | 5441.39 (20/20) | 0.13 | 1 | 0 / 34 / 66 / 0 % |
| 50 | [100](uma_taes25_15km2/S1_M50_K100/scaled_generations/table.md) | 13909 | 389,560 | 6560.44 (19/20) | 6336.10 (19/20) | **5983.94** (19/20) | 5781.13 (15/20) | 4.8e-05 | 0.00071 | 0 / 48 / 52 / 0 % |
