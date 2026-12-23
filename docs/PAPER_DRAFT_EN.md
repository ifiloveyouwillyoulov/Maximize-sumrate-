# Joint User Association and Power Optimization in Space-Ground Cell-Free Massive MIMO Systems

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Chủ Nhật 27/09/2026 (bản nháp tháng 7/2026). **Chỉ để tham khảo lịch sử:** viết trước khi dựng lại code, theo mạch Landscape Learning, K = 10, chưa có guard; 4 lỗi công thức đã được sửa tại chỗ (PROGRESS §6). Không lấy số từ đây. Hiện hành: PROGRESS §32–§33. Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

**Draft Version:** July 2026

---

## Abstract

This paper investigates joint user association and uplink power optimization in a Space-Ground Cell-Free Massive MIMO system, where a low-earth-orbit (LEO) satellite equipped with 100 antennas and multiple terrestrial access points (APs) cooperatively serve a set of user equipments (UEs). The optimization problem is formulated as a Mixed-Integer Nonlinear Program (MINLP) with binary association variables and continuous power allocation, targeting two objectives: sum-rate maximization and energy efficiency (EE) maximization. A closed-form achievable rate expression is derived under the use-and-then-forget bound with MRC combining, accounting for Rician fading with spatial correlation at the satellite and Rayleigh fading at the APs. Three metaheuristic algorithms — Genetic Algorithm (GA), Hybrid GA (HGA), and Meta-Differential Evolution (MetaDE) with transfer learning — are employed and compared. Numerical results demonstrate that MetaDE achieves the fastest convergence (~10 generations for sum-rate vs. ~250 for GA), validates the closed-form rate against Monte Carlo simulation, and reveals key physical insights: satellite connections mitigate terrestrial coverage holes, EE-optimal solutions adopt sparse connectivity, and unconstrained EE maximization leads to power concentration on the strongest user.

---

## I. Introduction

Cell-Free Massive MIMO eliminates cell boundaries by deploying a large number of distributed APs that jointly serve all UEs in a coverage area [1]. The integration of satellite infrastructure into this framework — forming a *Space-Ground Cell-Free Massive MIMO* system — offers additional coverage resilience, particularly for users in terrestrial dead zones [2].

In such systems, the joint design of **user association** (which AP/satellite serves which UE) and **power allocation** is a challenging combinatorial problem. The association variables are binary, and the rate function is nonlinear and non-convex, making the problem NP-hard. Classical convex or integer-programming methods are computationally prohibitive at scale. Evolutionary metaheuristics offer a practical alternative, especially when a fast closed-form rate evaluation is available in place of expensive Monte Carlo simulation.

This work makes the following contributions:

1. **System model and closed-form rate**: A Space-Ground Cell-Free system with a multi-antenna LEO satellite (Rician + spatial correlation) and single-user detection at multi-antenna APs (Rayleigh). A closed-form achievable rate is derived under the use-and-then-forget bound and validated against Monte Carlo simulation.

2. **Joint MINLP formulation**: Binary user-satellite and user-AP association combined with continuous per-user power optimization. This extends the binary-only problem of [2], which assumed fixed uniform power, to a joint optimization framework.

3. **MetaDE with transfer learning**: Application of Meta-Differential Evolution [3] to this mixed-integer domain via a unified real-valued gene encoding. A transfer learning mechanism exploits structural similarity across channel realizations to reduce Stage-1 (meta-optimization) cost by 15× without loss in final fitness.

4. **Physical insights**: Connection topology analysis across multiple scenarios reveals the complementary roles of satellite and terrestrial infrastructure in sum-rate, EE, and fairness objectives.

---

## II. System Model

### II-A. Network Topology

Consider an uplink Space-Ground Cell-Free Massive MIMO system operating in a square area of 20×20 km². The system consists of:

- **S = 1** LEO satellite with **N = 100** receive antennas, altitude h₀ = 400 km, position (300 km, 300 km, 400 km).
- **M = 10** terrestrial APs, each with **P = 2** receive antennas, randomly deployed.
- **K = 10** single-antenna UEs, randomly deployed.

All UEs transmit simultaneously in the uplink. Both the satellite and all APs attempt to decode each UE's signal according to the association matrix. System parameters are summarized in Table I.

**Table I — System Parameters**

| Parameter | Value |
|---|---|
| Carrier frequency | 20 GHz (Ka-band) |
| Bandwidth B | 100 MHz |
| Satellite antennas N | 100 |
| APs M / Antennas per AP P | 10 / 2 |
| UEs K | 10 |
| Max UE transmit power P_max | 10^(5/10) ≈ 3.16 W |
| Pilot length τ | K = 10 |
| Coherence block length τ_c | 10,000 |
| Coverage area | 20×20 km² |
| Satellite altitude | 400 km (LEO) |
| Rician K-factor (satellite) | 6.8 |
| AP noise figure | 7 dB |
| Satellite noise figure | 1.2 dB |
| AP antenna gain | 5 dBi |
| Satellite receive gain | 26.9 dBi |

### II-B. Channel Model — AP-UE (Rayleigh)

The channel between AP m and UE k follows an uncorrelated Rayleigh fading model:

**g**_mk ~ CN(**0**, β_mk · **I**_P)

The large-scale fading coefficient β_mk is modeled using the 3GPP Urban Macro path loss formula:

β_mk [dB] = −L₁ − 20 log₁₀(f_c [GHz]) − (43.42 − 3.1 log₁₀(h_bs)) log₁₀(d_mk [km])

where L₁ incorporates building geometry, street width, and antenna heights (W = 20 m, h = 5 m, h_bs = 35 m, h_ut = 1.5 m), and shadow fading is log-normal with σ = 8 dB.

### II-C. Channel Model — Satellite-UE (Rician with Spatial Correlation)

The channel between the satellite and UE k is modeled as Rician:

**g**_k = √(κ/(κ+1) · β_k) · **h̄**_k + √(1/(κ+1)) · **h**_k^NLoS

where κ = 6.8 is the Rician K-factor, **h̄**_k is the line-of-sight (LoS) component determined by the array steering vector at elevation/azimuth angles, and **h**_k^NLoS ~ CN(**0**, **R**_k) captures the non-LoS component with spatial correlation matrix **R**_k.

The LoS steering vector is:

h̄_k(n) = exp(j **k**_sv · **u**_n),   **k**_sv = (2π/λ)[cos(Az)cos(El); sin(Az)cos(El); sin(El)]

The spatial correlation matrix **R**_k is modeled via a Gaussian local scattering model with azimuth and elevation components using angular spread σ_v = ξ = 15°.

Large-scale fading follows free-space path loss:

β_k [dB] = −32.45 − 20 log₁₀(f_c [GHz]) − 20 log₁₀(d_k [m]) + N(0, 2.7²)

where d_k is the slant range (in meters) from the satellite to UE k.

### II-D. MMSE Channel Estimation

**AP (scalar MMSE):** Given pilot length τ and uplink pilot power p_us:

γ_mk = (p_us · τ · β²_mk · x_mk) / (p_us · τ · β_mk · x_mk + σ²_a)

where x_mk ∈ {0,1} is the association indicator and σ²_a is the noise variance at the AP.

**Satellite (matrix MMSE):** For UE k connected to the satellite (x_k = 1):

**Φ**_k = (x_k · p_us · τ · **R**_k + σ²_s · **I**_N)⁻¹,     **Θ**_k = **R**_k **Φ**_k **R**_k

---

## III. Problem Formulation

### III-A. Achievable Rate (Closed-Form)

Under MRC combining with the use-and-then-forget (UatF) bounding technique [2], the achievable uplink rate of UE k is:

R_k = B · (1 − τ/τ_c) · log₂(1 + SINR_k)   [bps]

The SINR is given by:

```
          p_k · |DS_k|²
SINR_k = ──────────────────────────────────
          Σ_{k'} p_{k'} · IUI_{k',k} + Noise_k
```

**Range of the interference sum.** Only the *coherent line-of-sight* term is
restricted to k' ≠ k. The other three terms — the Θ quadratic form, the R
quadratic form and tr(ΘR) — together with the terrestrial term accumulate over
**all** k', the self index included; that self contribution is the incoherent
residual of the use-and-then-forget bound. Writing Σ_{k'≠k} over the whole
expression is wrong.

**Desired signal power:**

DS_k = Σ_l x_kl(‖**h̄**_kl‖² + p_us·τ·tr(**Θ**_kl)) + P · Σ_m x_mk · γ_mk

**Inter-user interference (IUI):**

IUI_{k',k} = |Σ_l x_kl x_{k'l} **h̄**_kl^H **h̄**_{k'l}|²
           + Σ_l x_kl x_{k'l}(p_us·τ·|**h̄**_{k'l}^H **Θ**_kl **h̄**_{k'l}|
                               + |**h̄**_kl^H **R**_{k'l} **h̄**_kl|
                               + p_us·τ·tr(**Θ**_kl **R**_{k'l}))
           + P · Σ_m x_km x_{k'm} · γ_mk · β_{mk'}

**Noise term** (corrected against the recovered `Func_ClosedFormRate_Letter.m`):

Noise_k = σ²_s · [ Σ_l x_kl(‖**h̄**_kl‖² + p_us·τ·tr(**Θ**_kl)) ]   +   σ²_a · [ P · Σ_m x_mk · γ_mk ]

i.e. the satellite part of DS_k carries the satellite noise variance and the AP
part carries the AP noise variance — two different variances, and **no division
by p_k**. The earlier expression `DS_k · σ²_s / p_k` was wrong.

This closed-form expression requires only large-scale channel statistics (no instantaneous CSI), making it efficient for use inside an optimization loop. Its accuracy is validated against Monte Carlo simulation in Section V-A.

### III-B. Optimization Problems

**Problem 1 — Sum-Rate Maximization:**

```
maximize    Σ_{k=1}^K R_k
subject to: x_sk ∈ {0,1},         ∀k=1,...,K, ∀s=1,...,S
            x_mk ∈ {0,1},         ∀k=1,...,K, ∀m=1,...,M
            0 ≤ p_k ≤ P_max,      ∀k=1,...,K
```

**Problem 2 — Energy Efficiency Maximization:**

```
maximize    EE = (Σ_k R_k [bps]) / P_total
subject to: same constraints
```

where the total power consumption is:

```
P_total = Σ_k (p_k/η + P_0)                                   [UE transmit + static]
        + M · P · P_AP                                       [AP circuit power]
        + S · N · P_SAT                                      [satellite circuit power]
        + Σ_m ( P_0,AP  + P_bt,AP  · Load_m )                [AP fronthaul]
        + Σ_l ( P_0,SAT + P_bt,SAT · SatLoad_l )             [satellite feeder]

        Load_m    = Σ_{k : x_mk = 1} R_k [bps]     (traffic routed through AP m)
        SatLoad_l = Σ_{k : x_kl = 1} R_k [bps]     (traffic routed through satellite l)
```

with η = 0.4, P_0 = 0.1 W, P_AP = 0.2 W/antenna, P_SAT = 0.6 W/antenna,
P_0,AP = 0.825 W, P_bt,AP = 0.25e-9 W per bit/s, P_0,SAT = 1.0 W,
P_bt,SAT = 10e-9 W per bit/s.

**Two corrections against the recovered `Func_EnergyEfficiency.m`:**

1. The traffic-dependent terms use the load of **each individual AP / satellite**,
   not the network-wide sum-rate. Only the constant parts factor out as
   M·P_0,AP and S·P_0,SAT. Writing `M·(P_0,AP + P_bt,AP · SumRate)` charges AP
   traffic power for traffic that never passes through an AP.

2. **S·N·P_SAT = 60 W is a CONSTANT** — it does not depend on the association
   at all, so it cannot make EE-optimal solutions prefer or avoid the
   satellite; it only scales EE down uniformly. The satellite penalty that does
   depend on x is the per-bit feeder term: P_bt,SAT = 10e-9 against
   P_bt,AP = 0.25e-9, i.e. **40× more expensive per bit/s routed via satellite**.
   That is what discourages satellite use.

**Problem nature:** Both problems are Mixed-Integer Nonlinear Programs (MINLP) — NP-hard due to the combination of binary association variables and a nonlinear, non-convex rate function. Exact solvers are computationally intractable; metaheuristic algorithms are used instead.

### III-C. Gene Encoding

All three binary and continuous variables are unified into a single real-valued vector:

```
Gene ∈ [0,1]^{K·(S+M)+K}:
  [ x_sat (K×S) | x_ap (K×M) | p (K) ]
     binary part                real part
```

For K=10, S=1, M=10: gene length = 10×(1+10)+10 = **120**. Binary variables are decoded by thresholding at 0.5; power is decoded by scaling by P_max.

---

## IV. Proposed Algorithms

### IV-A. Genetic Algorithm (GA)

The gene is split into binary and real parts, each processed by appropriate operators:

- **Binary crossover:** Random selection among single-point, two-point, and uniform crossover (rates 0.3, 0.4, 0.3 respectively).
- **Real crossover:** Simulated Binary Crossover (SBX) with η_c = 15, constrained to [0,1].
- **Binary mutation:** Bit-flip with probability μ_b = 0.02 per gene.
- **Real mutation:** Polynomial mutation with η_m = 20.
- **Parent selection:** Tournament selection with tournament size = 3.

**Initialization:** Individual 1 = all-ones (full connection, full power); Individuals 2–20 = uniform random on [0,1].

Key parameters: population size = 20, max generations = 300, crossover percentage = 0.8, mutation percentage = 0.2.

### IV-B. Hybrid Genetic Algorithm (HGA)

HGA uses identical crossover operators to GA. The critical difference lies in **mutation parent selection**:

- **GA:** Tournament selection with tournament size = 3 → moderate selection pressure, diverse mutation.
- **HGA:** Tournament selection with tournament size = population size = 20 → always selects the current best individual for mutation → *elitist local search* around the best known solution.

This makes HGA perform focused exploitation (local search) rather than broad exploration. In practice, HGA tends to converge faster in the early phase but may be trapped in local optima compared to GA on complex landscapes.

### IV-C. MetaDE with Transfer Learning

MetaDE [3] is a two-stage bilevel optimizer that automatically learns optimal DE hyperparameters for a given problem class.

**Stage 1 (Meta-optimization — DE/rand/1/bin evolver):**

An outer DE evolves a population of N_meta = 12 individuals, each representing a hyperparameter set:

θ = [F, CR, bl, br, dn, cs]

where F ∈ [0.65, 0.95] is the scaling factor, CR ∈ [0.7, 1.0] is the crossover probability, bl, br ∈ {1,2,3} select the mutation base vectors ({rand, best, pbest}), dn ∈ {1,2,3} is the number of difference vectors, and cs ∈ {1,2,3} selects the crossover scheme ({bin, exp, arith}). This spans **81 distinct DE strategies** (3×3×3×3).

For each evolver generation, every θ-individual spawns a PDE executor that runs on the actual optimization problem for base_iters = 60 generations. The executor's final fitness feeds back as the evolver's objective. The evolver runs for meta_iters = 24 generations.

**Stage 2 (Execution — PDE with optimal hyperparameters):**

The best θ* from Stage 1 parameterizes a full PDE run for max_generations (300 for sum-rate, 200 for EE).

**Computational cost (profile BALANCED_1TO2H_2026Q1):**

| Stage | Formula | Evaluations |
|---|---|---|
| Stage 1 (run 1 only) | N_meta × meta_iters × pop × base_iters = 12×24×20×60 | **345,600** |
| Stage 2 (per run) | pop × max_generations = 20×300 | **6,000** |

**Transfer learning (sum-rate objective only):**

Since the sum-rate landscape is structurally stable across random channel realizations, the optimal hyperparameters θ* learned in run 1 generalize to subsequent runs:

```
Run 1:    Stage 1 (345,600 evals) + Stage 2 (6,000 evals) → θ*, x*
Runs 2–20: Stage 2 only (6,000 evals each), reuse θ*
```

| Mode | Total evaluations (20 runs) | Savings |
|---|---|---|
| Without transfer | 20 × (345,600 + 6,000) = 7,032,000 | — |
| With transfer | 345,600 + 20 × 6,000 = 465,600 | **15× reduction** |

Transfer learning is **disabled** for EE optimization: the EE landscape is highly channel-dependent (multimodal structure changes with each channel realization), so hyperparameters from one run do not generalize to another.

---

## V. Numerical Results

### V-A. Validation: Closed-Form Rate vs. Monte Carlo Simulation

**Setup:** NbrLargeFade = 100 large-scale fading realizations, NbrSmallFade = 500 small-scale fading samples per realization. System: M = 40 APs (single-antenna), K = 20 UEs, S = 1, N = 36 satellite antennas. All users connected (validation of closed-form; no optimization). Three scenarios compared:

- **Terrestrial-Only**: All K UEs connected to all M APs; no satellite.
- **Satellite-Only**: All K UEs connected to satellite; no APs.
- **Combined (Space-Ground)**: All K UEs connected to both satellite and all APs.

**Results — Figures 1–3:**

| Metric | Terrestrial-Only | Satellite-Only | Combined |
|---|---|---|---|
| Sum-Rate (median) | ~300 Mbps | ~80 Mbps | ~250 Mbps |
| Min-Rate (median) | ≈ 0 Mbps (coverage holes) | **0.8–1.0 Mbps (best)** | 0.1–0.3 Mbps |
| EE (median) | ~1.5 Mbits/J | ~0.4 Mbits/J (worst) | ~1.5 Mbits/J |

**Key observations:**

- **Closed-form matches Monte Carlo:** MC and CF CDFs overlap for all three metrics across all scenarios, confirming the validity of the closed-form expression for use inside the optimization loop.

- **Coverage hole problem in terrestrial-only:** Min-rate ≈ 0 for ~95% of channel realizations in the terrestrial-only case. Users in locations with poor AP geometry receive near-zero rate despite high aggregate sum-rate.

- **Satellite resolves coverage holes:** The satellite-only scenario achieves the highest minimum rate (0.8–1.0 Mbps median), as the LEO satellite covers all UEs regardless of terrestrial geometry. However, it yields the lowest sum-rate and worst energy efficiency due to the high circuit power (S×N×P_SAT = 60 W for N=36 antennas).

- **Combined system is preferred:** The space-ground combination inherits the high aggregate sum-rate of the terrestrial network while the satellite contribution improves coverage for edge users.

**Remark:** The satellite is most valuable not for throughput, but for *coverage insurance*. This motivates joint association optimization: the algorithm should assign satellite connections selectively to coverage-limited users, not uniformly to all.

---

### V-B. Convergence: Sum-Rate Objective

**Setup:** K=10, M=10, S=1, 20 independent runs, 300 generations, sum-rate objective (Σ R_k), transfer learning ON for MetaDE.

**Table II — Sum-Rate Convergence Results**

| Algorithm | Final Sum-Rate | Convergence (gens to plateau) | Line style |
|---|---|---|---|
| MetaDE | ~295 Mbps | **~10 generations** | Red solid |
| GA | ~294 Mbps | ~250 generations | Gray dashed |
| HGA | ~291 Mbps | ~150 generations | Blue solid |

**Key observations:**

- MetaDE achieves near-optimal sum-rate within the first 10 generations, demonstrating the effectiveness of meta-learned DE hyperparameters on this problem.
- GA and HGA converge to comparable final values (~291–294 Mbps), but require 15–25× more generations.
- GA slightly outperforms HGA at final convergence on the sum-rate objective — consistent with the observation that sum-rate has a relatively smooth landscape where broad exploration (GA's diverse tournament) finds a slightly better solution than HGA's local elitist search.
- The main conclusion is **MetaDE >> {GA, HGA}** in terms of convergence speed, with no sacrifice in final solution quality.

**Remark on transfer learning:** The MetaDE cost for runs 2–20 is equivalent to GA/HGA (Stage 2 only: 6,000 evaluations). The overhead of Stage 1 (345,600 evaluations) is amortized over all 20 runs, yielding a 15× reduction in total evaluations compared to independent MetaDE runs without transfer.

---

### V-C. Convergence: Energy Efficiency Objective

**Setup:** K=10, M=10, S=1, 20 independent runs, 300 generations, EE objective (Σ R_k / P_total [bits/Joule]), transfer learning OFF for MetaDE.

**Table III — Energy Efficiency Convergence Results**

| Algorithm | Final EE | Convergence (gens to plateau) | Line style |
|---|---|---|---|
| MetaDE | ~3.5×10⁶ bits/J | **~40 generations** | Red dotted |
| HGA | ~3.5×10⁶ bits/J | ~260 generations | Blue solid |
| GA | ~3.5×10⁶ bits/J | ~260 generations | Gray dashed |

**Key observations:**

- All three algorithms converge to the same final EE (~3.5×10⁶ bits/J), confirming that this is the global optimum region.
- MetaDE reaches this optimum ~6× faster (40 vs. 260 generations), despite learning DE hyperparameters fresh for every run (no transfer).
- HGA outperforms GA in the early and mid phases due to its elitist local search, which is advantageous on the multimodal EE landscape.
- The EE objective is significantly harder than sum-rate: the landscape is channel-dependent and multimodal, which explains why the gap in final value between algorithms (present in sum-rate) disappears here — all algorithms eventually find the same optimum, but MetaDE does so most efficiently.

---

### V-D. Connection Topology Analysis (Percentage Connection)

**Setup:** EE objective, 20 runs per scenario, three network configurations.

**Table IV — Scenarios**

| Scenario | K | M | S | Gene Length |
|---|---|---|---|---|
| Paper System | 10 | 10 | 1 | 120 |
| More APs | 10 | 20 | 1 | 220 |
| Denser Network | 20 | 20 | 1 | 440 |

Transfer learning ON per scenario (reset between scenarios due to different gene length and landscape).

**Table V — Connection Distribution (% of users, averaged over 20 runs)**

| Scenario | Algorithm | AP-Only | SAT-Only | Both | None |
|---|---|---|---|---|---|
| K=10,M=10,S=1 | GA | 84.5% | 7.0% | 8.5% | 0% |
| K=10,M=10,S=1 | HGA | 86.5% | 5.5% | 8.0% | 0% |
| K=10,M=10,S=1 | MetaDE | 52.0% | 4.0% | **44.0%** | 0% |
| K=10,M=20,S=1 | GA | 81.0% | 3.0% | 16.0% | 0% |
| K=10,M=20,S=1 | HGA | 85.5% | 2.0% | 12.5% | 0% |
| K=10,M=20,S=1 | MetaDE | 51.5% | 5.5% | **43.0%** | 0% |
| K=20,M=20,S=1 | GA | 89.5% | 0.5% | 10.5% | 0% |
| K=20,M=20,S=1 | HGA | 89.5% | 0.5% | 10.5% | 0% |
| K=20,M=20,S=1 | MetaDE | 62.0% | ~0% | **38.0%** | 0% |

**Physical insights:**

1. **SAT-only fraction decreases as network densifies:** GA SAT-only drops from 7% → 3% → 0.5% across the three scenarios. As the number of UEs increases (K=20), co-channel interference on the satellite grows, making exclusive satellite connectivity suboptimal. Satellite is best utilized as a diversity supplement to AP connectivity.

2. **MetaDE consistently discovers a "satellite reuse strategy":** MetaDE maintains ~38–44% "Both" connections across all scenarios, while GA and HGA achieve only 8–16%. Crucially, the final average EE values are comparable across all three algorithms (~3.5×10⁶), implying that the EE landscape has **multiple high-quality optima** with different connection topologies. MetaDE's superior exploration navigates to the region where satellite is jointly leveraged with APs.

3. **MetaDE adapts correctly as network densifies:** When K increases from 10 to 20, MetaDE reduces "Both" from 44% to 38%, correctly identifying that satellite sharing across more users yields diminishing returns. This behavior is consistent with signal theory.

4. **EE decreases when more APs are added (Scenario 1 → 2):** Average EE drops by ~9% (3.52×10⁶ → 3.21×10⁶) when M increases from 10 to 20. The additional AP circuit power (M·P·P_AP doubles) is not offset by the rate improvement, demonstrating a practical EE-infrastructure trade-off.

5. **None = 0% across all scenarios:** Every user receives at least one connection in every run, confirming that the algorithm reliably finds feasible association solutions.

---

### V-E. Per-User Connection and Power Analysis

**Setup:** K=10, M=10, S=1, EE objective, 20 runs. Best MetaDE run (EE = 4.56×10⁶ bits/J) analyzed in detail.

**Figure A — Per-user connections (best MetaDE run):**

Users 3, 7, 8, 9, 10 receive satellite connections; users 1, 2, 4, 5, 6 are AP-only. AP connection count ranges from 2 to 8 per user, reflecting selective association by the optimizer.

**Figure B — Power allocation (best MetaDE run):**

Only user 3 transmits at full power (≈ P_max = 3.16 W); the remaining 9 users transmit at effectively 0 W.

**Interpretation — Degenerate local optimum under unconstrained EE:**

This behavior is a known consequence of maximizing EE = sum(Rate) / P_total without per-user minimum rate constraints. The optimizer finds that:

- Concentrating all power on user 3 (who has both strong AP and satellite channels) maximizes the numerator.
- The 9 idle users do not interfere, further boosting user 3's SINR.
- P_total is dominated by fixed circuit power (60 W from satellite), so reducing UE transmission power has minimal impact on the denominator.

The result is a **mathematically valid local optimum** of the unconstrained EE problem, but practically unacceptable as 9 of 10 users are unserved.

> **Remark:** This finding motivates the inclusion of per-user minimum rate constraints in the EE formulation. Without such constraints, EE maximization is susceptible to power concentration — sacrificing K−1 weak users to maximize the rate of the single strongest user. This is consistent with theoretical results on EE optimization in heterogeneous networks [1].

**Figure C — EE comparison over 20 runs (mean ± std):**

GA ≈ HGA ≈ MetaDE ≈ 3.5×10⁶ bits/J (mean), with standard deviation ~±0.6×10⁶ bits/J due to channel randomness per run. The large variance confirms that the EE objective is highly channel-dependent, reinforcing the design choice to disable transfer learning for EE.

---

## VI. Conclusion

### VI-A. Summary of Contributions

This paper presented a joint user association and power optimization framework for Space-Ground Cell-Free Massive MIMO systems. A closed-form achievable rate expression, derived under the use-and-then-forget bound with MRC combining, was validated against Monte Carlo simulation and shown to accurately capture the system behavior with negligible computational overhead compared to simulation-based evaluation.

The optimization problem was formulated as a MINLP over binary association and continuous power variables, and solved using three metaheuristic algorithms: GA, HGA, and MetaDE with transfer learning. A unified real-valued gene encoding bridges the mixed-integer search space for all algorithms.

### VI-B. Key Findings

1. **MetaDE achieves superior convergence:** On the sum-rate objective, MetaDE reaches near-optimal solutions in ~10 generations, vs. ~250 for GA and ~150 for HGA. On the EE objective, MetaDE converges in ~40 generations vs. ~260. In both cases, final solution quality is comparable.

2. **Transfer learning reduces MetaDE cost by 15×:** For sum-rate optimization, the meta-learned hyperparameters from run 1 transfer effectively to all subsequent runs, reducing total objective evaluations from 7,032,000 to 465,600. Transfer learning is not applicable to EE optimization due to the channel-dependent landscape.

3. **Satellite resolves terrestrial coverage holes:** Without satellite access, terrestrial-only networks exhibit near-zero minimum rate for the majority of channel realizations. The satellite provides uniform coverage regardless of user geometry, making it indispensable for fairness guarantees.

4. **EE-optimal topology is sparse, not all-connect:** The high satellite circuit power (60 W for 100 antennas) makes all-connect solutions EE-suboptimal. MetaDE discovers a "satellite reuse strategy" (~44% users connected to both) that GA/HGA miss, demonstrating the value of sophisticated exploration in multimodal EE landscapes.

5. **Unconstrained EE maximization leads to power concentration:** Without per-user minimum rate constraints, the EE optimizer sacrifices weak users in favor of the single strongest user. This is mathematically valid but practically unacceptable — a key limitation that motivates constrained EE formulations.

6. **Joint power optimization extends the baseline:** Compared to the fixed-power binary-only formulation of [2], joint optimization of power and association consistently yields higher EE and sum-rate, validating the utility of the extended MINLP formulation.

### VI-C. Limitations and Future Work

- **Fairness constraint:** Adding per-user minimum rate constraints to the EE problem would prevent power concentration and better align with the fairness-oriented geometric mean objective of [2].

- **Power-up strategy in MetaDE:** The original MetaDE paper [3] employs a 5× function evaluation budget in the final evolver iteration to improve hyperparameter quality assessment. This was not implemented in the current work and may further improve Stage 1 convergence.

- **Multi-satellite extension:** The system model supports multiple satellites (S > 1). Cross-satellite interference and the scaling behavior of MetaDE on larger gene spaces (e.g., K=20, M=20, S=3: gene length = 980) remain open questions.

- **Downlink and multi-cell extension:** The current model focuses on the uplink. Downlink beamforming design and multi-cell interference coordination represent natural extensions.

- **Geometric mean objective:** The fairness-oriented geometric mean objective of [2] (Π_k R_k) ensures all users are served. Combining it with EE in a Pareto multi-objective framework would be a meaningful direction for practical system design.

---

## References

[1] T. L. Marzetta, E. G. Larsson, H. Yang, and H. Q. Ngo, *Fundamentals of Massive MIMO*. Cambridge University Press, 2016.

[2] T. V. Chien, T. T. Thu, L. T. Lam, H. T. Binh, and T. T. Binh, "On the Performance of User Association in Space-Ground Communications with Integer-Coded Genetic Algorithms," in *Proc. ACM GECCO*, 2024.

[3] Z. Chen, Y. Feng, and K. Cheng, "MetaDE: Evolving Differential Evolution by Differential Evolution," *arXiv:2502.10470v3*, 2025.

[4] H. Q. Ngo, A. Ashikhmin, H. Yang, E. G. Larsson, and T. L. Marzetta, "Cell-Free Massive MIMO Versus Small Cells," *IEEE Trans. Wireless Commun.*, vol. 16, no. 3, pp. 1834–1850, Mar. 2017.

---

## Appendix A — Notation Mapping (Code vs. Paper)

The GECCO'24 paper [2] uses M for satellite antennas and N for number of APs. The codebase uses `antennas_per_sat` (= paper's M = 100) and `num_aps` (= paper's N = 10). Function calls follow the paper convention internally:

`Func_C_Gamma_Letter(N=num_aps, M=antennas_per_sat, ...)`

This is the opposite of standard Cell-Free Massive MIMO notation where M denotes the number of APs.

**Table VI — Notation Mapping**

| This paper | GECCO'24 [2] | Code variable |
|---|---|---|
| M (APs) | N | `num_aps` |
| N (satellite antennas) | M | `antennas_per_sat` |
| S (satellites) | 1 (fixed) | `num_sats` |
| K (UEs) | K | `num_ues` |
| x_mk (AP association) | α_nk | `AssociationMatrix(k, S+m)` |
| x_sk (SAT association) | α̃_k | `AssociationMatrix(k, s)` |
| γ_mk (AP estimate var.) | ρ_nk | `GammaMatrixA(m,k)` |
| **Φ**_k (satellite MMSE inv.) | **Ψ**_k | `PhiMatrixS(:,:,k,l)` |

## Appendix B — Extensions Beyond Source Papers

**Extensions beyond GECCO'24 [2]:**

| Aspect | GECCO'24 | This work |
|---|---|---|
| Optimization variables | Binary {x_sk, x_mk} only | Binary association + continuous power |
| Objective | Geometric mean Π_k R_k | Sum-rate or EE (selectable) |
| Antennas per AP | 1 | P = 2 |
| Algorithms | F-ICGA, P-ICGA | GA, HGA, MetaDE |

**Extensions beyond MetaDE [3]:**

| Aspect | MetaDE [3] | This work |
|---|---|---|
| Problem domain | Continuous benchmark (CEC2022) | Mixed-integer MIMO (MINLP) |
| Transfer learning | Not present | Run 1 → Runs 2–20 reuse |
| Variable types | Continuous real | Mixed binary+real via gene encoding |
| Power-up strategy (5× FEs) | Implemented | **Not implemented** |
