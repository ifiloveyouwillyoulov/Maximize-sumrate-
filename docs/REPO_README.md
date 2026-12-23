# Meta-DE research — rebuilt codebase

Landscape-Aware Transfer Learning for Meta-Differential Evolution in
Space-Ground Cell-Free Massive MIMO.

The original MATLAB repository (`research-source-v3_19.10`) was deleted and is
unrecoverable. This is a rebuild. Two folders, **identical in behaviour**, one
per language:

> **Trạng thái — kiểm tra Thứ Năm 26/11/2026, 20:10.** Kết quả mới nhất là PROGRESS §33:
> - guard **V1** (`python/results/15_guard_variants/`), kết luận chờ user duyệt; V2/V4 lưu ở `V2_V4_ARCHIVE.md`;
> - file nào đã cũ: `docs/KIEM_TRA_TAI_LIEU.md`;
> - `docs/RUN_FOR_SLIDES.md` (checklist deck v9) đã xoá Thứ Năm 26/11/2026, nội dung có ở PROGRESS §16–§25;
> - `docs/RUI_RO_CAN_SUA.md` có trạng thái từng rủi ro ở đầu file.
> - **Thứ Bảy 13/12/2026:** bản chính `main6.tex` đã bỏ Algorithm 2 (bản còn Algorithm 2: `main6_v2.tex`, chỉ để ở máy). Gói Overleaf luôn nằm ở gốc dự án: `main6_overleaf_<dd_mm>/` + `.zip`. File cũ, hình cũ đã chuyển vào `~/.Trash/MetaDE_cleanup_13_12/` và `~/.Trash/figures_old_13_12/`. Chi tiết: PROGRESS (13/12), `PAPER_ONLY.md` §17.
> - **Thứ Bảy 28/11/2026 (đêm):** quy tắc viết bài ở `PAPER_ONLY.md`; bản nháp mới nhất `main6.tex` (viết lại theo góp ý của thầy, Introduction hoãn).
> - **Chủ Nhật 06/12/2026:** main6 so GA/HGA ở cùng 6.020 lượt; phần Results có thêm hình hội tụ 6 cỡ (`fig_conv6`), bảng lời giải `tab:system` (`20_system_view`), kiểm chứng chọn θ (`16_paper/SELECTION_CHECK.md`) và chạy lặp 10 lần.
> - **Thứ Tư 09/12/2026:** chạy DE gốc (DE/rand/1/bin, F 0,5, CR 0,9) ở 6.020 lượt trên 21 cỡ (`python/results/22_classic_de/CLASSIC_DE.md`): OPS-DE thắng 21/21 cỡ cả test và unseen; DE gốc thua GA ở 15/17 cỡ S1. Đã vào main6 (Algorithms + RQ1).
> - **Thứ Năm 10/12/2026:** L-SHADE (quần thể 20→4) ở 6.020 lượt trên 21 cỡ (`python/results/23_lshade/LSHADE.md`): OPS-DE thắng 19/2/0 (test) và 20/1/0 (unseen), không thua cỡ nào; đã vào main6 (lời + hình 5, 6). Lưu đồ OPS-DE vẽ lại theo ISO 5807.
> - **Thứ Ba 01/12/2026:** mọi lượt chạy 30/11 đã xong. Chẩn đoán: GA/HGA từng được nhiều hơn 41 % lượt gọi (8.500 so với 6.020); ở cùng 6.020 lượt OPS-DE thắng GA/HGA gốc 15/6/0 và 14/7/0. 20 km² yếu vì kênh nguồn khó. Mở **bài 2** (full MetaDE vs GA/HGA): `PAPER2_METADE_VS_GA.md`, `Report_MetaDEvsGA`. Ghi chú nội bộ: `PAPER_ONLY.md` §11.
> - **Thứ Hai 30/11/2026 (tối), quyết định của user:** bài báo chỉ còn bài toán tổng tốc độ **có sàn**. S2 bỏ khỏi main6; main6 còn **21 cỡ** (S1 + S1-small). Thống kê đổi sang **Wilcoxon theo từng cỡ, không Holm** (`Report_Paper`, bảng Holm vẫn giữ để tham khảo). main6 có 4 mệnh đề, 1 bổ đề, 1 hệ quả, chứng minh đầy đủ ở Phụ lục A. Đang chạy 20 km² (`run_area20.sh`).
> - **Thứ Hai 30/11/2026:** đang chạy mọi thứ còn treo: 20 km² (GECCO '26), GA/HGA tinh chỉnh + 10 lần lặp mỗi kênh, toàn bộ §32–§34 với nhiễu đầy đủ (`results/17_full_interference/`). Trùng lặp chữ của main6 với GECCO '24/'26: 0,2 % (8-gram).
> - **Thứ Bảy 28/11/2026:** (đã thay bởi main6; main2–5 đã xoá) bản bài báo đầy đủ `main5.tex` (hình ở `figures/`, số ở `python/results/16_paper/PAPER_RESULTS.md`), giữ mô hình can nhiễu của GECCO '24 — chờ user/thầy xác nhận.

```
Meta-DE research/
├── PROGRESS.md      research progress note — read this first
├── docs/
│   └── KIEM_TRA_TAI_LIEU.md   which docs are out of date (26/11/2026)
├── README.md        this file: how to run, and where each piece came from
├── python/
│   ├── run_all.py             entry point
│   ├── metade/functions/      channel, gene, rate, objectives
│   ├── metade/alg/            GA, HGA, PDE, MetaDE
│   ├── metade/demo/           drivers that regenerate figures and tables
│   ├── metade/scenario/       scenario grids, guard variants V0–V6 (PROGRESS §27–§33, Python only)
│   └── results/    grouped 00–15, see results/README.md
└── matlab/
    ├── startup.m              run this first to add the paths
    ├── functions/             incl. *_ORIGINAL_GECCO.m for cross-checking
    ├── alg/
    ├── demo/
    └── results/
```

Both trees expose the same functions under the same names (up to about PROGRESS §11–§14;
everything later, incl. §27–§33, is Python only — note 26/11/2026). Python is the one
that has actually been run. MATLAB needs no toolbox — `normrnd.m` is shimmed so
it works under plain Octave; run `startup` from `matlab/` before anything else.

Python needs `numpy`, `scipy`, `matplotlib`. MATLAB needs no toolbox —
`normrnd.m` is shimmed so it runs under plain Octave.

---

## What was recovered, and what was rebuilt

Being explicit about this matters, because it decides how much each piece can
be trusted.

| Component | Provenance |
|---|---|
| `generatechannel` | **Recovered verbatim.** Full MATLAB source was in the session transcript. |
| `Func_EnergyEfficiency` | **Recovered verbatim**, including every power constant. |
| `Alg_MetaDE_WithTransfer` | **Recovered verbatim** (the `if isempty(reuse_params)` branch). |
| `Func_C_Gamma_Letter` | **Recovered** from `SourceCode-gecco/EAs/`. Kept alongside as `*_ORIGINAL_GECCO.m`. |
| `Func_RateClosedForm_Letter` | **Recovered** from `SourceCode-gecco/EAs/`, then extended to S satellites, P antennas per AP and a per-user association matrix. |
| GA / HGA / DE operators | **Recovered** (`sb_crossover`, `polynomial_mutation`, `Crossover`, `Mutate`, `TournamentSelection`, `operate*Bin`) and ported. |
| PDE mutation form | **Reconstructed.** See the note below. |
| Objectives 3–5 | **Rebuilt** from `PAPER_DRAFT_EN.md` III-B with the calibrated constants. |

### The two things the paper draft alone would get wrong

Both were caught only because the GECCO source turned up.

1. **The noise term is not `DS_k · σ²_s / p_k`.** It is
   `σ²_s ·(satellite part of DS_k) + σ²_a ·(AP part of DS_k)` — two different
   noise variances, each attached to its own link type.
2. **Only the coherent line-of-sight interference term excludes `k' = k`.**
   The other three accumulate over *all* `k'`, the self index included; that
   self contribution is the incoherent residual of the use-and-then-forget
   bound.

### The one genuine reconstruction

The PDE mutation is written as

```
v = x_bl + F ( x_br - x_bl + Σ_{j=1..dn} (x_r1 - x_r2) )
```

`Alg_PDE.m` itself was not recovered, but this form reproduces both recovered
operators exactly, so it is a defensible reading rather than a guess:

* `bl = current, br = best, dn = 1` → `X + F(X_best − X + X_r1 − X_r2)` (`operateCurrentToPBest1Bin`)
* `bl = best, br = best, dn = 1` → `X_best + F(X_r1 − X_r2)` (`operatePBest1Bin`)

---

## Validation

The closed-form rate is checked against Monte Carlo before anything else is
trusted (`run_all.py montecarlo` / `Demo_MonteCarloClosedForm_Letter.m`):

| seed | closed form | Monte Carlo | error |
|---|---|---|---|
| 3 | 193.95 | 194.04 | **0.04 %** |
| 21 | 262.37 | 261.95 | **0.16 %** |
| 42 | 217.30 | 216.97 | **0.15 %** |

The combiner in the Monte Carlo must be the **MMSE channel estimate**, not the
true channel. Using perfect CSI instead makes the two disagree by tens of
percent — that was the first bug in this rebuild.

---

## Reproduced results

`run_all.py budget` gives the cost table with exact call counts (verified by
counting objective calls; the older 345,600 / 6,000 / 15.1x omitted the two
initial-population evaluations):

```
Stage 1 (Evolver)    366,000 calls   once
Stage 2 (Executor)     6,020 calls   every run
no transfer        7,440,400
with transfer        486,400
ratio                   15.3 x
```

`run_all.py rate` / `ee` — 20 runs x 300 generations (numbers after the
27/09/2026 bug fixes; the old 393.9 / 384.4 / 390.0 Mbps table predates them):

| | sum-rate | gen to 99 % | EE (bits/J) | gen to 99 % |
|---|---|---|---|---|
| GA | 312.9 Mbps | 55 | 3.314e6 | 139 |
| HGA | 309.8 Mbps | 45 | **3.402e6** | 145 |
| MetaDE (thesis) | **316.3 Mbps** | **14** | 3.318e6 | **25** |

Same final quality; MetaDE is faster **per Executor generation only**. Counted in
objective calls (`run_all.py fe`) the Evolver dominates. The current headline
results are in PROGRESS.md sections 13-14: paper-faithful MetaDE
(`Alg_MetaDE_Paper.py`), the per-instance transfer guard, and the hard
"no user left behind" constraint.

### Commands added 01-02/10/2026

```
python3 run_all.py fe            # rate/ee convergence vs objective calls
python3 run_all.py blind_ee      # matched blind-transfer loss, EE
python3 run_all.py guard         # transfer-guard ablation (needs blind + blind_ee)
python3 run_all.py rate_current  # sum-rate with `current` base vector (no gain)
python3 -m metade.demo.Demo_PaperMetaDE 10        # paper MetaDE, equal budget
python3 -m metade.demo.Demo_FullPipeline <obj>    # sumrate|ee|sumrate_minrate|ee_minrate
```

### Commands added 04/10/2026

```
python3 run_all.py figs                           # redraw the three slide figures
python3 -m metade.demo.Demo_SlideFigures          # same thing, directly
python3 -m metade.demo.Demo_ConvergenceEqualChannels <sumrate|ee>
```

`Demo_SlideFigures` writes `results/fig_sumrate.png`, `fig_ee.png`,
`fig_minrate.png` — the figures the deck embeds. It reads only artefacts the
other demos wrote, so no number in a slide originates in the plotting code.

`Demo_ConvergenceEqualChannels` produces the convergence curves on the same 20
channels and with the same MetaDE variant as `Demo_FullPipeline`, which is what
slides 19 and 20 need in order to put both panels on one footing (PROGRESS §16; the
checklist `docs/RUN_FOR_SLIDES.md` was deleted on 26/11/2026).

### Commands added 12-14/10/2026

```
python3 run_all.py figs                           # now also fig_cost, fig_blind_loss,
                                                  # fig_race_regret, fig_guard_budget
python3 -m metade.demo.Demo_GuardEqualBudget      # guard k=5 on the equal-budget call axis (~20 s)
python3 run_all.py rate_guard                     # convergence sum-rate, MetaDE -> guard k=5 (~50 s)
python3 -m metade.demo.Demo_ComputeCost 5         # CPU time: objective vs algorithm overhead (~2 min)
python3 -m metade.demo.Demo_Convergence_Rate_Tuned # tuned GA/HGA vs fresh MetaDE, sum-rate (~8 min)
```

Sum-rate results (details: PROGRESS §17-20):

| | channels | GA | HGA | MetaDE | **Guard k=5** |
|---|---|---|---|---|---|
| Equal budget, final value (Mbps) | 100-109 | 325.100 @365,040 | 325.100 @365,040 | 325.100 @365,040 (paper) | **325.099 @8,500** |
| Median calls to 99.9 % | 100-109 | 1,531 | 1,647 | 3,202 | **1,297** |
| Convergence, final at gen 300 (Mbps) | 100-119 | 312.93 | 309.75 | 316.34 (thesis) | **316.40** |
| CPU per channel | 100-104 | 0.33 s | 0.32 s | 21.29 s (paper) | **0.50 s** |

Algorithm overhead is 23 us per call for both guard and fresh MetaDE, so the
call saving becomes an equal CPU saving (42x per channel). The theta library
costs about 106 s once; on CPU time it pays for itself from the 6th channel
(R = 5.1), the same break-even as on calls.
Over all 384 discrete theta settings, operator cost per call lies between 9.1 and
62.7 us, so the guard is at least 19.5x cheaper in CPU for any theta. The derivation
is in `docs/CONG_THUC_SLIDE.md` §2.5.

---

### Commands added 03/11/2026 — user/AP scenarios (PROGRESS §27)

```
python3 -m metade.scenario.Scenario_Grid <M> <K>        # fresh + library + GA/HGA/guard at 8,500 calls
python3 -m metade.scenario.Scenario_GridScaled <M> <K>  # same channels, generations = 300*K(S+M)/110
python3 -m metade.scenario.Scenario_Grid plot           # redraw tables and figures
python3 -m metade.scenario.Scenario_GridScaled plot
```

One folder per scenario under `python/results/10_scenario_users/`; its README has the
results and the lessons learned. Headline: at a fixed 8,500 calls the guard falls behind
fresh MetaDE once K >= 50 because the run is cut off while still climbing. With the
generations scaled to the gene length it matches fresh again (M10 K25: 0.001 % loss,
5.5x fewer calls to 99.9 %; M10 K50: 24.5x).

### Commands added 04/11/2026 — why MetaDE is weak at large K (PROGRESS §28)

```
metade/scenario/run_diagnose.sh                           # all 36 jobs, 8 at a time (~2 h 40 min)
python3 -m metade.scenario.Scenario_Diagnose exp1 10 200 D1   # one job (see the module docstring)
python3 -m metade.scenario.Scenario_Diagnose report       # tables + figures
python3 -m metade.scenario.progress --diag                # live progress
```

Results in `python/results/11_diagnose_metade/`. Headline: the guard lost to GA/HGA at
large K because its theta were scored after 60 generations but deployed for thousands
(the rank at generation 60 is negatively correlated with the final rank), and because
GA/HGA seed an all-ones individual. With a library learned at the deployment horizon the
guard beats both GA and HGA at K = 200 (+1.9 % / +1.1 %, p < 0.01).

### Commands added 08/11/2026 — paper-scale networks, two AP path-loss models (PROGRESS §31)

```
metade/scenario/run_paper_scale.sh                        # sum-rate, 8 cells, 8 at a time (~1 h 40 min)
metade/scenario/run_paper_scale.sh floor45                # same with R_k >= 4.5 Mbps (~1 h 50 min)
python3 -m metade.scenario.Scenario_PaperScale 50 70 umi [floor45]   # one cell
python3 -m metade.scenario.Scenario_PaperScale plot [floor45]        # tables + OVERVIEW.md
```

Cells: M/K = 10/10, 30/24, 30/60, 50/70 x AP path loss `uma` (inherited, default) and `umi`
(`generate_channel(..., ap_pathloss="umi_2ghz")`, the GECCO '26 model). Results in
`python/results/13_paper_scale/<objective>/`. Conclusions are pending review; raw numbers
are in PROGRESS §31.

### Commands added 20/11/2026 — papers' coverage area 15 km² (PROGRESS §32)

```
metade/scenario/run_paper_area.sh floor45                  # 6 cells, 6 at a time
python3 -m metade.scenario.Scenario_PaperArea 50 70 floor45   # one cell
python3 -m metade.scenario.Scenario_PaperArea plot floor45    # tables + OVERVIEW.md
metade/scenario/run_paper_area_sweep.sh floor45            # N = K = 10…100, 8,500 calls (21/11/2026)
metade/scenario/run_paper_area_right.sh floor45            # right arm of the U, M ≈ 3.3·K^0.6 (22/11/2026)
python3 -m metade.scenario.Plot_PaperAreaCompare floor45   # per-(M,K) figures → floor45/figs_compare/
```

Same comparison as `Scenario_PaperScale`, but APs and users are dropped in a square of
15 km² (side √15 km, as TAES '25 / TCOM '26) instead of the inherited 20 km × 20 km.
Results in `python/results/14_paper_area/`.

### Commands added 23–26/11/2026 — guard variants V0–V6, focus V1 (PROGRESS §33)

```
metade/scenario/run_guard_variants.sh                     # guard variants V0–V6 (PROGRESS §33, 23/11/2026)
metade/scenario/run_guard_holdout.sh                      # kiểm tra V1/V2/V4: kênh mới + θ ô lân cận (§33)
metade/scenario/run_guard_users400.sh                     # V0–V6 + kênh mới trên lưới §27 (400 km², sum-rate)
python3 -m metade.scenario.Plot_GuardVariants all       # hình hội tụ: đủ 6 đường + bản 3 thuật toán (GA, HGA, V1/V2/V4) (§33)
python3 -m metade.scenario.Report_GuardVariants         # bảng số → results/15_guard_variants/NUMERICAL_RESULTS.md (§33); V2/V4 lưu trữ: results/15_guard_variants/V2_V4_ARCHIVE.md (26/11, tập trung V1)
python3 -m metade.scenario.Plot_GuardDiagrams          # sơ đồ GA/HGA, V1, V2, V4 → results/15_guard_variants/figs_algorithms/ (§33)
python3 -m metade.scenario.Diagnose_FloorFeasibility    # sàn 4,5 Mbps quá khắt khe hay thuật toán khó qua? → floor45/FLOOR_FEASIBILITY.md (§33)
python3 -m metade.scenario.Diagnose_UserRates all       # rate từng user của V1 (user đói nhất) → <kịch bản>/USER_RATES_V1.md (§33)
```

Results in `python/results/15_guard_variants/` (algorithms: `ALGORITHMS.md`, tables: `NUMERICAL_RESULTS.md`).

### Commands added Thứ Bảy 28/11/2026 — numbers and figures for the paper (main5.tex)

```
python3 -m metade.scenario.Report_Paper                 # Wilcoxon theo cỡ (+ bảng Holm tham khảo) + A12, hình → results/16_paper/ và figures/*.pdf
./metade/scenario/run_area20.sh                         # 30/11: 4 cỡ GECCO '26 ở 20 km², chuỗi đầy đủ (~1 giờ)
python3 -m metade.scenario.run_pending_30_11 7          # 30/11: 20 km², GA/HGA tinh chỉnh + 10 lần lặp, nhiễu đầy đủ (~42 giờ CPU, 7 luồng)
METADE_INTERFERENCE=all python3 -m metade.scenario.Report_Paper   # thống kê cho mô hình nhiễu đầy đủ → results/17_full_interference/16_paper/
python3 -m metade.examples.hmt_minimal 10 10 [--quick]  # HMT (= guard V1) gọn trong một file, một cỡ mạng; bản đầy đủ tự kiểm tái lập θ*, θ̂
metade/scenario/run_small_sizes.sh                      # cỡ nhỏ của bài trước (3/5, 4/5, 5/5, 15/15), 15 km², sàn 4,5 Mbps → 15_guard_variants/floor45_small (29/11/2026)
```

Paper draft: `main6.tex` (sections 1–6, Introduction postponed, figures in `figures/`); rules in `PAPER_ONLY.md`. `main2–5.tex` were deleted on 28/11/2026 (moved to Trash).

---

## Performance note — and what it unblocks

Every matrix term in the rate expression is multiplied by a binary `x`, so it
is only ever needed at `x = 1` and therefore depends on the **channel alone**,
not on the candidate solution. `RateModel` / `build_rate_model` precompute all
of them once per realization, which turns one objective evaluation into
`O(K² S + K M)` arithmetic.

Measured: **0.09 ms per call instead of 170 ms — 780× faster**, with agreement
to machine precision against the literal loop implementation
(`closed_form_rate_reference`). The 170 ms figure matches the ~0.18 s/call the
old Octave code was recorded at, so this is a real speed-up, not a different
machine.

Consequence: the whole deferred experiment queue is now cheap. A full Evolver
run is ~30 s rather than ~16 h, so the production-budget landscape study costs
minutes.

---

## The landscape measurement, corrected

The earlier diagnostic figures (sum-rate 10.6 %, backhaul 56.6 %, …) stopped
the Executor at **10 generations, population 8 = 80 calls**, while the 0 %
quoted for sum-rate came from **300 generations, population 20 = 6,000 calls**
— 75× more. Those two numbers were never comparable.

θ\* controls the *rate of convergence*, not the location of the optimum, so an
early cutoff measures a speed penalty and calls it a quality loss.

Re-measured here at matched production budget, sum-rate cross-transfer loss is
**−0.01 %**, consistent with the 0 % reported in `PROJECT_SUMMARY` § IV.1 and
not with the 10.6 % diagnostic figure.

**Still open:** whether backhaul-capacity also collapses toward 0 % at matched
budget. Run `run_all.py landscape`. If it does, Landscape Learning's
justification needs rethinking; if it does not, the contribution stands on
evidence measured the same way as the sum-rate number. Either way it is worth
knowing before a defence, and it now costs about twenty minutes.

---

## Parameters

| | |
|---|---|
| Satellite | S = 1, N = 100 antennas, 400 km |
| Access points | M = 10, P = 2 antennas each, 35 m height |
| Users | K = 10, single antenna, uplink |
| Coverage | 20 × 20 km² |
| Radio | Ka-band 20 GHz, B = 100 MHz |
| Channel | Rayleigh (AP, 3GPP UMa), Rician κ = 6.8 (satellite) |
| Power | `power_fmax = 10^(5/10)` = 3.1623 W |
| Gene | 120 elements in [0,1], threshold 0.5 |
| Calibrated | R_min = 3 Mbps (λ = 10), C_backhaul = 50 Mbps/AP (λ = 1) |

`power_fmax` comes from the GECCO demo, not from the lost repo — worth
re-checking against the thesis if an exact match to old figures matters.
