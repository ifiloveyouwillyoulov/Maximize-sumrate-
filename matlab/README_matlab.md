# matlab/ — layout mirrors the lost repo

> **ℹ Kiểm tra Thứ Năm 26/11/2026, 20:10.** Sửa lần cuối Chủ Nhật 27/09/2026. Đúng cho cây MATLAB. Lưu ý: từ khoảng PROGRESS §12 trở đi, mọi kịch bản (kể cả §27–§33 và guard V0–V6) **chỉ có bản Python** (`python/metade/scenario/`). Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

```
Algorithms/   Alg_GA  Alg_HGA  Alg_IDE  Alg_PSO  Alg_SDE  Alg_RandomSearch
              Alg_ExhaustiveSearch                     ← recovered
              Alg_PDE  Alg_MetaDE_Core  Alg_MetaDE_WithTransfer   ← NEW
Functions/    Func_C_Gamma_Letter  Func_ClosedFormRate_Letter
              Func_MonteCarloRate_Letter  Func_ObjectiveRate
              Func_EnergyEfficiency                    ← recovered
              Func_ObjectiveRate_{Geomean,QoS,BackhaulConstrained}
              evaluation_budget  gene_length           ← NEW
Helpers/      generatechannel  split_gene  convert_binary  individual2matrix
              sort_population  find_dimensions
              Crossover/  Mutation/  Selection/  DE_Operator/   ← recovered
              default_topology  normrnd                ← NEW
Demo_*.m      Convergence_Rate  Convergence_EE  MonteCarloClosedForm_Letter
              PercentageConnection  ConnectionEachUser  CombiningVector
              ComparedExhaustiveSearch                 ← recovered
              LandscapeStability  BaselineProbe        ← NEW
```

Run `startup` first — it adds every subfolder to the path.

**Recovered** = came back from `orginal_code_source/` (working tree or git
history). These are authoritative; do not "improve" them.

**NEW** = rebuilt in this session. They are the MetaDE integration plus the two
contributions, Transfer Learning and Landscape Learning — exactly the part that
was never committed and therefore genuinely lost. Every NEW file follows the
recovered calling convention

```
Alg_X(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, ...)
Func_X(individual, num_sats, num_aps, num_ues, power_fmax, fn, channel_params, ...)
```

so they drop straight into the recovered demos.

## What the recovered code changed about our understanding

1. `Functions/Func_ClosedFormRate_Letter.m` is the authoritative thesis rate
   function. The Python port was written from the GECCO source plus the paper
   draft and matches it essentially line for line — including the two places
   the paper draft is wrong (two separate noise variances; only the coherent
   LoS interference term excludes k' = k).

2. `Helpers/default_topology.m` now matches the recovered
   `Demo_Convergence_Rate.m`: APs and UEs dropped in a square **centred on the
   origin**, satellites at **(300,300), (200,400), (400,200) km** — to the
   side, not overhead. Elevation angle and slant range depend on this.

3. `Algorithms/Alg_IDE.m` is a SHADE-style adaptive DE: archive, Lehmer-mean
   memory of successful F/CR, Cauchy F, Normal CR, and **dynamic operator
   selection re-chosen every 10 iterations by success rate**. It already adapts
   online what MetaDE learns offline, so it is the benchmark that actually
   tests the contribution — much more than GA or HGA do.
