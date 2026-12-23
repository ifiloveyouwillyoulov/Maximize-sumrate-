# Scenario overview — 1 satellite, sum-rate

Mean sum-rate (Mbps) over 20 channels; GA/HGA/guard at 8,500 calls, fresh at 365,040. Last two columns: median calls to reach 99.9 % of the fresh final value.

| Scenario | GA | HGA | Guard k=5 | Fresh | Guard vs GA p | Guard vs HGA p | Calls to 99.9 %: fresh | guard | ratio |
|---|---|---|---|---|---|---|---|---|---|
| [S1_M10_K10](S1_M10_K10/table.md) | 296.23 | 296.69 | **300.86** | 300.86 | 0.12 | 0.25 | 1,966 | 1,300 | 1.5× |
| [S1_M10_K25](S1_M10_K25/table.md) | 383.67 | 387.11 | **390.37** | 391.96 | 0.14 | 0.06 | 20,464 | 3,350 | 6.1× |
| [S1_M10_K50](S1_M10_K50/table.md) | 466.07 | 468.07 | **463.29** | 475.09 | 0.33 | 0.058 | 314,416 | not reached | guard misses (3/20 reached) |
| [S1_M10_K100](S1_M10_K100/table.md) | 560.57 | 576.56 | **528.55** | 589.02 | 0.12 | 0.0094 | 327,742 | not reached | guard misses (0/20 reached) |
| [S1_M10_K150](S1_M10_K150/table.md) | 543.81 | 556.42 | **575.58** | 633.96 | 0.11 | 0.65 | 324,041 | not reached | guard misses (4/20 reached) |
| [S1_M10_K200](S1_M10_K200/table.md) | 673.20 | 675.18 | **681.28** | 692.17 | 0.45 | 0.87 | 328,812 | not reached | guard misses (5/20 reached) |
| [S1_M15_K50](S1_M15_K50/table.md) | 497.77 | 497.74 | **491.65** | 510.30 | 0.033 | 0.18 | 306,030 | not reached | guard misses (2/20 reached) |
| [S1_M15_K100](S1_M15_K100/table.md) | 599.91 | 633.23 | **597.23** | 653.79 | 0.99 | 0.036 | 340,142 | not reached | guard misses (4/20 reached) |
| [S1_M15_K150](S1_M15_K150/table.md) | 679.37 | 681.52 | **686.67** | 732.01 | 0.12 | 0.19 | 313,526 | not reached | guard misses (4/20 reached) |
| [S1_M15_K200](S1_M15_K200/table.md) | 854.47 | 855.95 | **849.05** | 865.00 | 0.017 | 0.0042 | 322,701 | not reached | guard misses (4/20 reached) |
