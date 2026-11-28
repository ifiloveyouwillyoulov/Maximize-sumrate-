# Paper draft — the proposed method (guard V1, published directly)

> **Ghi chú cho người viết (tiếng Việt). Viết Thứ Năm 26/11/2026.**
>
> **Quyết định của user (26/11/2026):** không công bố guard cũ (đua 30 thế hệ, 8.500 calls). Công bố thẳng **V1**.
>
> **Phần thân bằng tiếng Anh**, viết sẵn để dán vào bài (GECCO). Ký hiệu thống nhất với `docs/CONG_THUC_SLIDE.md`. Mọi bước đã đối chiếu với code:
> - Evolver: `python/metade/alg/Alg_MetaDE_Paper.py`
> - executor PDE: `python/metade/alg/Alg_PDE.py`
> - chọn θ: `python/metade/scenario/Scenario_GuardVariants.py`, khoá `"V1 lib5-src"`
> - chạy trên kênh: `Scenario_Grid.executor`
>
> **Tên phương pháp chưa chốt.** File dùng tạm **HMT** (Horizon-Matched Transfer). Phương án khác: *SRT* (Source-Ranked Transfer), *MetaDE-HMT*. Trong LaTeX nên đặt `\newcommand{\method}{HMT}` để đổi một chỗ.
>
> **Mục 1–7 là mô tả thuật toán**, viết được ngay. **Mục 8–9 là kết quả số**: đã đo xong nhưng *kết luận còn chờ user duyệt* (PROGRESS §33). Duyệt xong mới chuyển thành câu khẳng định trong bài.
>
> **Guard cũ (V0)** chỉ được xuất hiện như một ablation "online short race", không phải đóng góp. V2/V4 là ablation tuỳ chọn (`python/results/15_guard_variants/V2_V4_ARCHIVE.md`).
>
> **Những câu không được viết:** xem mục 11.

---

## 1. One-paragraph summary (abstract / introduction ready)

MetaDE tunes the configuration θ of a parameterised DE by running an outer DE (the Evolver) whose fitness is the result of short inner DE runs (the executors). Re-running MetaDE for every new channel realisation is costly: 365,040 objective calls per channel in our setting. Reusing a configuration learned on earlier channels is the obvious remedy, but we find that it fails for a specific, measurable reason: **horizon mismatch**. The Evolver selects configurations with 60-generation executor runs on a single channel; its final power-up iteration compares one 300-generation run against 60-generation parent values, on that same channel and initial population. The deployed DE, by contrast, runs for 300 generations on channels it has never seen. Rankings at the short horizon do not predict rankings at the deployment horizon: mean Spearman correlations per size range from −0.67 to +0.48 (negative in 10 of 17 sizes), and an online 30-generation race picks the best configuration in 3.1 of 20 channels, below chance (4 of 20). We propose **HMT**, a transfer rule that fixes the mismatch offline:
- the configurations found by MetaDE on a few source channels are re-scored at the deployment horizon on every source channel;
- they are ranked by mean rank across sources;
- the top one is deployed on every new channel as a single plain DE run.

HMT keeps MetaDE unchanged (Evolver, executor, configuration space and ranges). It adds no online overhead: one DE run of 6,020 calls per channel, about 60× fewer than fresh MetaDE. On uplink user association and power control in space-ground cell-free massive MIMO, with a 4.5 Mbps per-user floor (ITU-R M.2410) at the coverage area of recent papers (15 km², up to 100 APs and 300 users), HMT never loses significantly to GA or HGA. On 20 unseen channels it wins in 8/17 network sizes against GA and 10/17 against HGA. *(Numbers pending approval; see §8.)*

---

## 2. Problem recap (one paragraph; full model in the system-model section)

- **System:** one LEO satellite with N = 100 antennas, M ground APs with 2 antennas each, K single-antenna users.
- **Decision vector:** x ∈ [0,1]^D with D = K(M + 2), laid out as x = [x_sat | x_ap | p].
  - The association entries are thresholded at 0.5.
  - p is scaled by P_max = 3.16 W.
- **Rate:** closed-form uplink rate R_k(x) (UatF bound, MRC).
- **Objective, feasibility-first:**

  f(x) = Σ_k R_k(x) if R_k(x) ≥ r_min for every k, and f(x) = −Σ_k max(0, r_min − R_k(x)) otherwise.

  - r_min = 4.5 Mbps, which is 0.045 bit/s/Hz (the IMT-2020 Rural-eMBB uplink 5th-percentile requirement, Report ITU-R M.2410) × 100 MHz.
  - Every feasible solution beats every infeasible one, and infeasible solutions are ordered by total shortfall.
  - A second scenario uses the plain sum-rate (no floor) on 400 km².
- **Instance:** a channel realisation h (large-scale and small-scale fading for user, AP and satellite positions drawn from a seed). Instances of the same (M, K) share structure but differ in h.

---

## 3. Background: MetaDE (unchanged)

**Configuration space** (Chen et al., MetaDE, Sec. III-A):

θ = (F, CR, b_l, b_r, d_n, c_s), with
- F, CR ∈ [0, 1];
- b_l, b_r ∈ {rand, best, pbest, current};
- d_n ∈ {1, 2, 3, 4};
- c_s ∈ {bin, exp, arith}.

The Evolver searches u ∈ [0,1]² × [1,5)³ × [1,4) and decodes the categorical entries with ⌊·⌋, so each category gets an equal share.

**Executor (parameterised DE, PDE).** Population size NP = 20. For every individual i:

v_i = x_{b_l} + F · ( x_{b_r} − x_{b_l} + Σ_{j=1}^{d_n} (x_{r1,j} − x_{r2,j}) ),

clipped to [0,1]^D. Operator details (needed for reproduction; `Alg_PDE.py`):

- **Base vectors** b_l, b_r:
  - *rand*: a uniformly random member, possibly i itself;
  - *best*: the current best member;
  - *pbest*: a random member of the top ⌈0.1·NP⌉ = 2;
  - *current*: x_i.
- **Difference pairs:** d_n pairs (r1, r2), each drawn uniformly with r1 ≠ r2 (pairs drawn independently).
- **Crossover** c_s with rate CR, followed by clipping to [0,1]^D:
  - *bin*: each coordinate is taken from v_i with probability CR, and one random coordinate always;
  - *exp*: a contiguous cyclic block from a random start, extended while U < CR, plus one forced coordinate;
  - *arith*: u_i = κ v_i + (1 − κ) x_i with κ ~ U(0,1), one κ per trial.
- **Selection:** greedy one-to-one, accept if f(u_i) ≥ f(x_i). It is asynchronous: the population is updated in place, so later individuals in the same generation already see the accepted trials.
- **Output:** the best member after G generations, which equals the best-so-far value because selection is elitist per slot.
- **Cost:** NP initial evaluations plus NP per generation, i.e. NP·(G + 1) calls.

We write **E(θ, h, G, ω)** for one executor run of G generations on instance h from the initial population drawn with seed ω. It returns the best-so-far value and the best solution, at a cost of NP·(G + 1) calls.

**Evolver** (MetaDE Alg. 3), DE/rand/1/bin over u:
- 12 configurations, 20 iterations, F_m = 0.5, CR_m = 0.9;
- each fitness evaluation is one executor run of G' = 60 generations;
- one-shot evaluation: all executors of a run share the same initial population;
- power-up: in the last iteration executors run 5G' = 300 generations;
- output: θ\* (the best configuration) and the best solution found by any executor.

  How θ\* is actually chosen (`Alg_MetaDE_Paper.py`):
  - θ\* = argmax of the final population's fitness.
  - In the last (power-up) iteration, each trial is evaluated by one 300-generation executor run and replaces its parent if its value is at least the parent's.
  - The parent's value comes from a 60-generation run in an earlier iteration.
  - So θ\* is in effect the best of a single 300-generation run per configuration, on **one** channel and **one** shared initial population. The candidates were bred by 19 iterations of 60-generation selection.
  - HMT uses only θ\* from each MetaDE run; the solutions found on the source channels are discarded.

Cost per MetaDE run:

C_MD = 12·20·61 + 19·12·20·61 + 12·20·301 = **365,040** calls.

"Fresh MetaDE" means running this from scratch on each instance.

---

## 4. Motivation: horizon mismatch in configuration transfer

Transfer means reusing θ learned on *source* instances h_1, …, h_S for a *target* instance h. Two horizons are involved:

| Where θ is judged | Horizon |
|---|---|
| inside the Evolver, iterations 1–19 | G' = 60 generations, one channel, one shared initial population |
| Evolver's final power-up iteration | 300 generations, the same single channel and initial population, compared against 60-generation parent values |
| at deployment on the target | G = 300 generations, an unseen channel, its own initial population |

MetaDE implicitly assumes that a configuration good at G' is good at G. We measured this on the 5 library configurations over 17 network sizes, using 20 target channels per size (PROGRESS §28, §32):

- Ranking at generation 30 versus ranking at generation 300 on the same target: mean Spearman per size from −0.67 to +0.48, negative in 10/17 sizes. *(Corrected Thursday 26/11/2026: the earlier "−0.67 to +0.20" and "3.5 of 20" were computed on 8 of the 17 sizes only.)*
- An online race (all 5 configurations for 30 generations, keep the leader) picks the configuration that is best at generation 300 in 3.1 of 20 channels on average (0–7; all 17 sizes); uniform random choice gets 4 of 20.
- Ranking at generation 300 on the **source** channels versus ranking at generation 300 on the **target** channels: Spearman from +0.70 to +1.00 in 15 of 17 sizes (exceptions 10/10 +0.10, 60/125 +0.50).

- θ\* does not even transfer reliably to its *own* source channel once the initial population changes. At 80/200 (§5.5), four of the five library configurations fail the floor on their own source when re-run from a different initial population. For example, θ\*_2 scores −1.3 (infeasible) on h_2. Only θ\*_4 meets the floor on all five sources. The Evolver's choice is tied to one channel *and* one initial population.

The third observation is the key. Configuration quality transfers across channels of the same network size, but only when it is measured at the horizon where the configuration is used. So the selection should happen **offline, on the sources, at the deployment horizon**, and not online at a short horizon.

---

## 5. Proposed method: HMT

HMT has an offline phase, run once per network size (M, K), and an online phase, run once per new channel. Figure: `python/results/15_guard_variants/figs_algorithms/5_V1_flowchart.png` (flowchart, with an arrow from the offline output θ̂ to the online input) and `2_V1.png` (block diagram).

### 5.1 Offline phase (once per (M, K))

1. **Library.** Draw S source channels h_1, …, h_S (S = 5). Run MetaDE, unchanged, on each, giving L = {θ\*_1, …, θ\*_S}.
2. **Horizon-matched scoring.** For every θ ∈ L and every source s, run one executor at the deployment horizon:

   v(θ, s) = E(θ, h_s, G, ω_s), with G = 300.

   All configurations share the same initial population ω_s on source s (common random numbers), so the comparison on a source depends only on θ.
3. **Cross-source rank aggregation.** On each source, rank the configurations: r_s(θ) ∈ {1, …, S}, where 1 is the best v(θ, s). Then

   r̄(θ) = (1/S) Σ_s r_s(θ),  θ̂ = argmin_{θ ∈ L} r̄(θ),

   with ties broken by the larger mean score (1/S) Σ_s v(θ, s).
4. **Store θ̂.** It is reused unchanged for every future channel of this (M, K).

Mean rank rather than mean value is used because the objective's scale varies strongly across channels. Under the floor, infeasible channels score negative shortfalls while feasible ones score thousands of Mbps, so a mean of raw values would be dominated by one channel.

### 5.2 Online phase (every new channel h)

x̂ = argbest E(θ̂, h, G, ω),  G = 300, NP = 20,

that is, one plain PDE run with the stored configuration. There is no racing, no restart and no per-instance tuning. Cost: NP·(G + 1) = **6,020** calls.

### 5.3 Pseudo-code

```
Algorithm 1  HMT — offline (once per network size)
Input : source channels h_1..h_S; deployment horizon G; population NP
Output: configuration θ̂
 1: for s = 1..S do
 2:     θ*_s ← MetaDE(h_s)                                  ▷ unchanged MetaDE, 365,040 calls
 3: L ← {θ*_1, …, θ*_S}
 4: for s = 1..S do
 5:     for θ ∈ L do
 6:         v(θ, s) ← E(θ, h_s, G, ω_s)                      ▷ same initial population for all θ
 7:     r_s(·) ← rank of v(·, s) over L                      ▷ 1 = best
 8: r̄(θ) ← mean_s r_s(θ)   for θ ∈ L
 9: θ̂ ← argmin_θ r̄(θ), ties → larger mean_s v(θ, s)
10: return θ̂

Algorithm 2  HMT — online (every new channel)
Input : channel h; stored θ̂
Output: solution x̂
 1: x̂ ← best solution of E(θ̂, h, G, ω)                      ▷ 6,020 calls
 2: return x̂
```

LaTeX (algorithm2e), ready to paste:

```latex
\begin{algorithm}[t]
\caption{\method{} offline phase (once per network size $(M,K)$)}
\KwIn{source channels $h_1,\dots,h_S$; horizon $G$; population $N_P$}
\KwOut{configuration $\hat\theta$}
\For{$s \gets 1$ \KwTo $S$}{ $\theta^*_s \gets \textsc{MetaDE}(h_s)$ \tcp*{unchanged}}
$\mathcal{L} \gets \{\theta^*_1,\dots,\theta^*_S\}$\;
\For{$s \gets 1$ \KwTo $S$}{
  \ForEach{$\theta \in \mathcal{L}$}{ $v(\theta,s) \gets \mathcal{E}(\theta, h_s, G, \omega_s)$\;}
  $r_s(\cdot) \gets$ rank of $v(\cdot,s)$ over $\mathcal{L}$ \tcp*{1 = best}
}
$\hat\theta \gets \arg\min_{\theta\in\mathcal{L}} \frac{1}{S}\sum_s r_s(\theta)$ \tcp*{ties: larger mean $v$}
\Return{$\hat\theta$}\;
\end{algorithm}
```

### 5.4 Implementation details and HMT's own settings

| Setting | Value | Note |
|---|---|---|
| Number of sources S | 5 | seeds 8000–8004 in our experiments |
| Candidate set | the S library configurations θ\*_1..θ\*_S | all distinct (checked) |
| Scoring horizon G | 300 generations | equal to the deployment horizon |
| Executor population NP | 20 | same as deployment |
| Initial population on source s | drawn from seed ω_s (channel seed + 7000), the same for every θ | common random numbers; different from the Evolver's internal one-shot population |
| Executor's internal random stream | seed ω_s + 1 | makes every run deterministic |
| Score v(θ, s) | best objective value after 300 generations | negative when infeasible (total shortfall); ranked like any value |
| Per-source ranking | descending value; equal values receive the average rank | `scipy.stats.rankdata` |
| Aggregation | mean rank over the S sources | |
| Tie-break | larger mean value over the sources | `np.lexsort` |
| Stored artefact | θ̂ only: 6 numbers per (M, K) | source solutions and other θ are not used online |
| Online initial population | drawn from seed ω (target seed + 7000); random stream ω + 1 | deterministic: re-running reproduces the stored result exactly (checked on all 340 target channels) |

HMT has no tunable parameter other than S and the horizon, and the horizon is fixed by deployment. Sensitivity to S was measured by dropping 2 of the 5 sources (§7, property 5).

### 5.5 Worked example (Scenario 1, M = 80 APs, K = 200 users)

Scores v(θ\*_r, s) after 300 generations (Mbps; negative = infeasible, total shortfall). Ranks are in brackets.

| Configuration (learned on) | source 1 | source 2 | source 3 | source 4 | source 5 | mean rank |
|---|---|---|---|---|---|---|
| θ\*_1 (h_1) | −1.4 (5) | −14.0 (5) | −27.7 (5) | −21.0 (5) | −19.6 (5) | 5.0 |
| θ\*_2 (h_2) | 11,376 (3) | −1.3 (2) | −6.8 (3) | −2.0 (2) | −0.7 (2) | 2.4 |
| θ\*_3 (h_3) | 10,960 (4) | −4.0 (3) | −4.4 (2) | −9.8 (3) | −7.7 (4) | 3.2 |
| **θ\*_4 (h_4)** | 11,653 (2) | **11,152 (1)** | **10,563 (1)** | **10,507 (1)** | **11,030 (1)** | **1.2** → θ̂ |
| θ\*_5 (h_5) | 11,670 (1) | −6.5 (4) | −9.2 (4) | −13.4 (4) | −1.5 (3) | 3.2 |

- θ̂ = θ\*_4 = (F 0.59, CR 0.31, b_l pbest, b_r rand, d_n 1, bin).
- On the 20 target channels, the five library configurations average 477, 3,067, 2,608, **8,604** and 3,234 Mbps. HMT picks the best of them.
- A uniformly random library choice would average 3,598 Mbps. GA reaches 2,569 Mbps and HGA 2,046 Mbps.
- Without rank aggregation, source 1 alone would have picked θ\*_5. θ\*_5 is the best on h_1 but fails the floor on the other four sources and averages 3,234 Mbps on the targets.

A second example, 30 APs / 30 users: source 5 is infeasible for every configuration (shortfalls −2.4 to −3.1). Ranking by shortfall still orders the configurations there, and mean rank picks θ\*_3 (mean rank 1.6), again the best library configuration on the targets (1,678.5 Mbps vs 1,502.3 for a random choice).

### 5.6 Configurations selected by HMT

θ̂ = (F, CR, b_l, b_r, d_n, c_s). Mean rank is over 5 sources (1 = best on every source).

| Scenario 1, M / K | θ̂ | from source | mean rank |
|---|---|---|---|
| 10 / 10 | (0.72, 0.31, rand, best, 1, bin) | 5 | 2.4 |
| 20 / 20 | (0.51, 0.45, rand, pbest, 3, bin) | 3 | 1.4 |
| 30 / 24 | (0.38, 0.12, best, rand, 2, bin) | 3 | 1.6 |
| 30 / 30 | (0.41, 0.21, rand, best, 3, bin) | 3 | 1.6 |
| 30 / 60 | (0.37, 0.69, rand, pbest, 3, bin) | 2 | 1.6 |
| 40 / 40 | (0.32, 0.33, pbest, best, 4, bin) | 1 | 1.6 |
| 50 / 50 | (0.00, 0.14, rand, current, 4, bin) | 1 | 1.2 |
| 50 / 70 | (0.04, 0.15, rand, pbest, 2, bin) | 3 | 1.6 |
| 50 / 100 | (0.15, 0.20, rand, rand, 1, bin) | 2 | 2.2 |
| 60 / 125 | (0.11, 0.16, rand, current, 2, bin) | 5 | 2.2 |
| 70 / 50 | (0.26, 0.21, rand, pbest, 3, bin) | 1 | 1.2 |
| 70 / 70 | (0.38, 0.55, rand, pbest, 3, bin) | 2 | 1.2 |
| 70 / 150 | (0.30, 0.45, rand, pbest, 3, bin) | 5 | 1.4 |
| 80 / 200 | (0.59, 0.31, pbest, rand, 1, bin) | 4 | 1.2 |
| 90 / 250 | (0.00, 0.20, rand, current, 4, bin) | 1 | 1.2 |
| 100 / 100 | (0.05, 0.29, rand, pbest, 3, bin) | 5 | 1.2 |
| 100 / 300 | (0.35, 0.36, pbest, rand, 3, bin) | 4 | 1.6 |

| Scenario 2, M / K | θ̂ | from source | mean rank |
|---|---|---|---|
| 10 / 50 | (0.91, 0.23, rand, best, 2, bin) | 3 | 2.0 |
| 10 / 100 | (0.39, 0.20, best, best, 4, bin) | 5 | 1.4 |
| 10 / 150 | (1.00, 0.39, best, pbest, 1, bin) | 5 | 2.0 |
| 10 / 200 | (0.94, 0.33, pbest, best, 1, bin) | 1 | 1.8 |
| 15 / 50 | (1.00, 0.33, rand, pbest, 1, bin) | 2 | 1.2 |
| 15 / 100 | (0.60, 0.45, best, best, 2, bin) | 5 | 2.4 |
| 15 / 150 | (0.98, 0.36, rand, best, 1, bin) | 2 | 2.4 |
| 15 / 200 | (0.39, 0.28, rand, pbest, 3, bin) | 3 | 1.2 |

Observations, worth a sentence in the paper:
- Every selected configuration uses **binomial crossover** with a low CR (0.12–0.69).
- θ̂ comes from different sources in different sizes; no source is systematically favoured.
- With the floor (Scenario 1), large feasible sizes select very small F. At 50/50 and 90/250, F = 0 exactly: the mutant is then a random member, v_i = x_rand, and the trial copies about CR = 14–20 % of its coordinates. DE then acts as a recombination operator. This is a legitimate point of MetaDE's space (F ∈ [0, 1]).
- Without the floor (Scenario 2), F is large (0.39–1.00) and b_r is always best or pbest.

### 5.7 How often the offline choice is right

Measured against the best library configuration on the target channels (mean over 20 targets; the best configuration is unknown at deployment):

| | Picks the best of 5 | Picks the 2nd best | Picks the 3rd best |
|---|---|---|---|
| Scenario 1 (17 sizes) | 12 | 4 (50/50, 30/60, 50/100, 100/300) | 1 (10/10, where the 5 configurations differ by only 306–344 Mbps) |
| Scenario 2 (8 sizes) | 6 | 2 (10/150, 10/200) | 0 |

In every size except 10/10, the selected configuration beats the mean of the library (a uniformly random choice); at 10/10 it is slightly below (316 vs 322 Mbps, where the library is nearly flat). In most sizes the margin is large. Examples: 80/200, 8,604 vs 3,598; 90/250, 10,382 vs 5,686; 50/70, 5,208 vs 3,222 Mbps.

### 5.8 Why each design choice (ablations, same channels and seeds)

| Alternative | What changes | Outcome | Decision |
|---|---|---|---|
| Online short race (V0) | run all 5 θ for 30 generations on the target, keep the leader (8,500 calls) | loses to GA in 6/17 sizes and to fresh in 8/17; the leader at generation 30 is rarely the best at 300 | rejected: horizon mismatch |
| Larger candidate pool (V2) | rank about 60 configurations (library plus final Evolver populations) | more wins in some sizes, but the choice changes at 6/17 sizes when 2 sources are dropped; +1.8 M offline calls | rejected: unstable with 5 sources |
| F-Race aggregation (V3) | Friedman test with elimination instead of mean rank | no better than V2 (vs GA 10/7/0 vs V2's 11/6/0); saves only 0–4 % of offline calls | rejected: no gain |
| Keep two configurations online (V4) | top-2 run to generation 150, keep the better (9,040 calls) | wins more on unseen channels, but costs 50 % more online and is worse at 90/250 and 100/300 | not used: cost; optional extension |
| Three configurations, halving at 60 / 150 (V5, V6) | | loses good configurations at the generation-60 cut | rejected |

Details: `python/results/15_guard_variants/ALGORITHMS.md`, `V2_V4_ARCHIVE.md`.

---

## 6. Computational cost

| | Calls | When |
|---|---|---|
| Library: S MetaDE runs | S·C_MD = 5 × 365,040 = 1,825,200 | once per (M, K) |
| Horizon-matched scoring | S²·NP(G + 1) = 25 × 6,020 = 150,500 (+8.2 %) | once per (M, K) |
| **Offline total** | **1,975,700** | once per (M, K) |
| **Online, per channel** | **6,020** | every channel |
| Fresh MetaDE, per channel | 365,040 | every channel |
| GA / HGA (baselines), per channel | 8,500 | every channel |

- **Versus fresh MetaDE.** Over R channels, HMT costs 1,975,700 + 6,020R and fresh MetaDE costs 365,040R.
  - Break-even: R\* = ⌈1,975,700 / (365,040 − 6,020)⌉ = **6 channels**.
  - Amortised saving: 3.5× at R = 20, 14× at R = 100, and 60.6× in the limit.
- **Versus GA/HGA.**
  - Online, HMT uses 29 % fewer calls than GA/HGA (6,020 vs 8,500).
  - GA/HGA need no offline phase, so counting the offline phase, HMT is cheaper only after about 800 channels.
  - The fair comparison with GA/HGA is therefore **solution quality at an equal or smaller deployment-time budget**, not total cost. The paper must say this explicitly.
- **Control overhead.** HMT adds no computation online beyond the DE run itself; the offline ranking is an argmin over S values. Wall-clock overhead follows the call ratio (cf. PROGRESS §20: 23 µs per call for the same executor).

---

## 7. Design properties (for the method section's discussion)

1. **Faithful to MetaDE.** HMT changes only *which* of MetaDE's outputs is deployed, and *how that choice is made*.
   - The Evolver (DE/rand/1/bin, 12 × 20, one-shot evaluation, power-up), the PDE executor, the configuration space and its ranges are all untouched.
   - No GA operators, no hand-crafted seeding (such as an all-ones individual), no narrowing of the ranges.
2. **Horizon-matched.** Every selection decision is made at G = 300, the horizon of deployment. This removes the mismatch of §4.
3. **Offline, so noise-robust.** Ranking uses S complete 300-generation runs rather than one truncated online run. The online phase is deterministic given (θ̂, h, ω).
4. **Zero online overhead.** No race and no portfolio; the per-channel cost is that of one DE run.
5. **Stable choice.** When 2 of the 5 sources are dropped (10 subsets), θ̂ stays the same in all 10 subsets at 8/17 network sizes. It is less stable at 10/10, 50/100 and 60/125 (3–4 of 10). Choosing from a larger pool of about 60 configurations (V2) is much less stable: the choice changes at 6/17 sizes. This is why HMT selects from the S library configurations only.
6. **Specified a priori.** The rule was written in the research plan (PROGRESS §33, 22/11/2026) before any target-channel result was seen. The new-channel test (§8.2) is fully out-of-sample.

---

## 8. Experimental protocol (HMT)

- **Scenario 1 (main):** 15 km² (the area of TAES '25 / TCOM '26), AP path loss UMa, 4.5 Mbps floor. 17 network sizes:
  - the N = K sweep: 10, 20, 30, 40, 50, 70, 100;
  - the paper cells: 30/24, 30/60, 50/70, 70/50, 50/100, 70/150;
  - the feasibility frontier M ≈ 3.3·K^0.6: 60/125, 80/200, 90/250, 100/300.
- **Scenario 2:** 400 km², plain sum-rate, M ∈ {10, 15} × K ∈ {50, 100, 150, 200}.
- **Channels:**
  - sources: seeds 8000–8004;
  - targets: seeds 8100–8119;
  - unseen holdout: seeds 8200–8219, never used for any choice.
- **Seeds:** executor seed = channel seed + 7000; GA/HGA seeds = channel seed + 9000 / + 9001. One algorithm run per channel and arm.
- **Baselines:**
  - GA and HGA as in GECCO '24 / TAES '25, default configuration (not tuned): population 20, 424 generations = 8,500 calls;
  - fresh MetaDE (365,040 calls per channel) as a quality reference.
- **Statistics:**
  - paired Wilcoxon signed-rank test over the 20 channels;
  - a win or loss requires p < 0.05 and a majority of channels in the same direction;
  - Holm correction across the network sizes of a scenario (17 or 8 tests).
- **Additional checks:**
  - (a) unseen channels with θ̂ frozen;
  - (b) θ̂ borrowed from one of the two nearest network sizes in (log M, log K), to test reuse across sizes.

---

## 9. Results to report (measured; conclusions pending approval)

Source files:
- `python/results/15_guard_variants/NUMERICAL_RESULTS.md`
- `floor45/USER_RATES_V1.md`
- `floor45/FLOOR_FEASIBILITY.md`

### 9.1 Scenario 1 — mean sum-rate (Mbps) over 20 channels, (channels meeting the floor)

W / = / L = significant win / no difference / significant loss of HMT against the baseline named in the column.

| M / K | Fresh | GA | HGA | **HMT** | HMT vs GA / HGA / fresh | Unseen: GA | Unseen: HGA | Unseen: **HMT** | HMT vs GA / HGA |
|---|---|---|---|---|---|---|---|---|---|
| 10 / 10 | 484.3 (19) | 192.6 (9) | 159.9 (7) | 316.3 (14) | W / W / L | 230.8 (9) | 263.0 (10) | 325.5 (11) | = / = |
| 20 / 20 | 717.4 (12) | 484.0 (8) | 377.5 (6) | 552.6 (9) | = / = / = | 572.6 (9) | 549.9 (9) | 811.4 (14) | = / W |
| 30 / 24 | 1,443.4 (16) | 1,411.9 (15) | 1,354.1 (14) | 1,405.1 (15) | = / = / = | 1,599.4 (17) | 1,438.2 (16) | 1,681.4 (18) | W / W |
| 30 / 30 | 1,699.9 (16) | 1,467.1 (13) | 1,547.4 (14) | 1,678.5 (15) | W / W / = | 1,570.7 (15) | 1,487.8 (14) | 1,920.0 (18) | W / W |
| 30 / 60 | 2,107.2 (14) | 1,566.6 (10) | 1,520.4 (9) | 1,412.5 (9) | = / = / = | 1,002.1 (7) | 1,126.0 (8) | 1,498.0 (11) | = / = |
| 40 / 40 | 2,960.2 (19) | 3,149.3 (19) | 3,156.4 (19) | 3,209.4 (19) | = / = / W | 2,437.7 (15) | 2,473.9 (15) | 3,020.2 (18) | = / W |
| 50 / 50 | 4,329.5 (20) | 4,502.7 (20) | 4,438.9 (20) | 4,299.1 (19) | = / = / = | 3,847.5 (17) | 4,183.2 (19) | 4,315.3 (19) | W / = |
| 50 / 70 | 4,484.0 (18) | 3,968.8 (15) | 4,589.6 (18) | 5,208.3 (20) | = / = / W | 4,739.3 (18) | 4,495.7 (17) | 5,115.4 (19) | = / = |
| 50 / 100 | 4,334.0 (15) | 4,193.8 (14) | 3,223.5 (11) | 4,642.8 (16) | = / = / = | 3,434.0 (11) | 3,551.8 (12) | 4,501.9 (15) | = / = |
| 60 / 125 | 6,691.6 (18) | 5,193.9 (14) | 3,991.6 (11) | 6,640.5 (18) | = / W / = | 5,352.6 (14) | 4,948.6 (13) | 6,824.9 (18) | = / = |
| 70 / 50 | 5,441.4 (20) | 5,665.5 (20) | 5,627.4 (20) | 5,793.2 (20) | W / W / W | 5,596.2 (20) | 5,594.6 (20) | 5,770.5 (20) | W / W |
| 70 / 70 | 6,403.5 (20) | 6,625.1 (20) | 6,790.5 (20) | 6,877.6 (20) | W / = / W | 6,837.4 (20) | 6,397.3 (19) | 6,936.4 (20) | = / W |
| 70 / 150 | 7,553.2 (17) | 4,984.8 (12) | 3,943.9 (9) | 8,305.3 (18) | W / W / W | 6,326.3 (14) | 4,711.7 (11) | 8,873.9 (19) | W / W |
| 80 / 200 | 9,141.8 (17) | 2,569.2 (5) | 2,046.3 (4) | 8,604.1 (16) | W / W / = | 2,697.1 (5) | 4,203.7 (8) | 9,680.2 (18) | W / W |
| 90 / 250 | 6,997.2 (11) | −10.8 (0) | 1,147.3 (2) | 10,382.1 (16) | W / W / W | 660.3 (1) | −11.2 (0) | 9,789.2 (15) | W / W |
| 100 / 100 | 9,733.9 (20) | 10,000.9 (20) | 9,714.5 (19) | 10,240.9 (20) | = / = / W | 10,200.5 (20) | 10,293.9 (20) | 10,439.0 (20) | = / = |
| 100 / 300 | 1,431.2 (2) | −16.3 (0) | −18.3 (0) | 6,498.8 (9) | W / W / W | −16.5 (0) | −19.6 (0) | 6,516.2 (9) | W / W |

**Tally over 17 sizes (win / tie / loss):**

| | vs GA | vs HGA | vs fresh |
|---|---|---|---|
| Target channels | 8/9/0 | 8/9/0 | 8/8/1 |
| Unseen channels | 8/9/0 | 10/7/0 | not run |
| Holm-surviving wins, target | 4 | 5 | — |
| Holm-surviving wins, unseen | 3 | 4 | — |
| θ̂ borrowed from a neighbouring size (34 pairs) | 17/17/0 | 17/17/0 | vs own θ̂: 4/26/4 |

**Floor compliance:**
- **Channels missing the floor, out of 340:** fresh 66, GA 126, HGA 137, HMT 67.
- **Unseen channels:** GA 128, HGA 129, HMT 58.
- **Feasibility check:** 31 of the 340 target channels were never made feasible by any of the 11 stored runs per channel, but none is provably infeasible (`FLOOR_FEASIBILITY.md`). Excluding them, feasible channels missed: fresh 35, GA 95, HGA 106, **HMT 36**.

**Fairness (worst-served user, median over channels):**
- On the target channels, no user ever falls below 0.01 Mbps under HMT.
- On the frontier sizes:

  | M / K | HMT | GA | HGA |
  |---|---|---|---|
  | 80/200 | 4.65 | 2.39 | 0.88 |
  | 90/250 | 4.59 | 0.71 | 0.59 |
  | 100/300 | 3.98 | 0.21 | 0.29 |

- On channels where HMT misses the floor, usually one user is short, with a median of 1.5–4.2 Mbps.
- Without the floor (Scenario 2), 37–130 users per channel receive about 0 Mbps under every algorithm. This motivates the floor.

### 9.2 Scenario 2 — 400 km², sum-rate (8 sizes)

| | vs GA | vs HGA | vs fresh |
|---|---|---|---|
| Target channels | 3/5/0 | 1/7/0 | 0/3/5 |
| Unseen channels | 4/4/0 | 3/5/0 | not run |
| θ̂ from a neighbouring size (16 pairs) | 7/9/0 | 5/7/**4** | vs own θ̂: 0/13/3 |

Mean gain over GA is +0.8 to +7.9 % (largest at 10/150). The gap to fresh MetaDE is −0.3 to −7.4 %: largest at 10/150 (−7.4 %) and 15/100 (−6.0 %), and at most 1.0 % at K = 50 and K = 200.

### 9.3 Figures

| Figure | File |
|---|---|
| Method (flowchart, offline → online) | `python/results/15_guard_variants/figs_algorithms/5_V1_flowchart.png` |
| Method (block diagram) | `.../figs_algorithms/2_V1.png`; GA/HGA for comparison `1_GA_HGA.png` |
| Convergence, GA vs HGA vs HMT, per size | `.../floor45/figs_convergence_3arms/V1/M###_K###_GA_HGA_V1.png` (17) and `.../users400_sumrate/figs_convergence_3arms/V1/` (8) |
| Style | `docs/FIGURE_STYLE.md` (HMT = dark red ■) |

To do for the paper:
- Redraw the flowchart in TikZ, or keep the PNG.
- Relabel "Guard V1" → `\method` in the legends: the `BW["V1"]["label"]` entry in `Demo_SlideFigures.py`.
- Add a figure for §4 (rank at generation 30 vs 300; the data is in `variants.npz` and the §32 race arrays).

---

## 10. Limitations and threats to validity (write these in the paper)

1. **One algorithm run per channel** (no repeated algorithm seeds per channel; risk R7). Channels act as independent replicates, but the algorithm's own variance is not separated.
2. **GA/HGA use their published default configurations, not tuned.** An earlier study at 400 km² and K = 10 found tuned GA matching MetaDE on plain sum-rate (PROGRESS §23–§24). HMT vs *tuned* GA at 15 km² has not been run.
3. **The library is per network size.** It costs 1.98 M calls per (M, K). Borrowing θ̂ from a neighbouring size never lost to GA/HGA at 15 km², but lost to HGA in 4/16 pairs at 400 km².
4. **Small or no gains where every algorithm is feasible.**
   - At 40/40, 50/50 and 100/100 the difference to GA is not significant.
   - At 50/50, HMT is 4.5 % below GA on the target channels; this is not significant, and HMT wins on the unseen channels.
   - The large gains come from the feasibility frontier and the overloaded sizes.
5. **Loses to fresh MetaDE at 10/10** (target channels) and at 5/8 sizes of Scenario 2 (up to −7.4 % in mean). HMT trades some quality for a 60× smaller online budget.
6. **Selection among only S = 5 candidates.** The library configuration of source s is also scored on h_s itself (in-sample on one of the five sources). Rank aggregation over five sources limits but does not remove this effect. In practice the home advantage is weak, because the Evolver's choice is tied to its own initial population. At 80/200, four of the five library configurations (all except θ\*_4) fail the floor on their own sources when re-run (§5.5).
7. **Channel-model dependence.** The ranking between MetaDE-based methods and GA changes with the AP path-loss model (UMa vs UMi, PROGRESS §31, conclusion approved). HMT has been run with UMa only.
8. **Infeasible-looking channels.** 31 channels are unresolved (not shown feasible by any run, not proven infeasible).

---

## 11. What NOT to write (old guard claims, now invalid or unsupported)

- ❌ "Guard k = 5", "online race", "8,500 calls", "43× fewer calls". The method is HMT: 6,020 calls online.
- ❌ "HMT ≡ fresh MetaDE" or "same answer as fresh". Only true in some sizes; HMT loses at 10/10 and in most of Scenario 2.
- ❌ "Better than tuned GA". Not tested at 15 km².
- ❌ "Cheaper than GA". Only per channel online; with the offline phase, only after about 800 channels.
- ❌ "Conclusions do not depend on the channel model". Wrong (PROGRESS §31, conclusion 4).
- ❌ "First to transfer DE hyper-parameters". Not checked against GECCO '26 multitask work (risk R4).
- ❌ "Landscape learning". That framing was dropped.

---

## 12. Pointers

- Algorithms of all variants, incl. the V0 race used only as an ablation: `python/results/15_guard_variants/ALGORITHMS.md`
- V2/V4 (optional ablations): `python/results/15_guard_variants/V2_V4_ARCHIVE.md`
- Measurements and chronology: `PROGRESS.md` §28 (horizon), §32 (15 km²), §33 (HMT = V1)
- Paper structure: `docs/CAU_TRUC_BAI_GECCO.md`. Section 6 still describes the race and should be replaced by §3–§7 of this file.
- Reproduce: `python3 -m metade.scenario.Scenario_GuardVariants --family floor45 M K`, then `Scenario_GuardHoldout`, then `Report_GuardVariants` (in `python/`).
