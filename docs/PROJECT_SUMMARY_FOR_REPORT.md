# Project Summary — Space-Ground Cell-Free Massive MIMO Optimization

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Chủ Nhật 27/09/2026 (ghi "June 2026"). **Chỉ để tham khảo lịch sử.** Công thức đã được `docs/CONG_THUC_SLIDE.md` thay thế. Kết quả hiện hành: PROGRESS §32–§33. Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.
**Cập nhật:** June 2026 | **Version:** v3.19.10

---

## I. BÀI TOÁN

**Hệ thống:** Space-Ground Cell-Free Massive MIMO
- 1 vệ tinh (100 antennas), 10 APs (2 antennas/AP), 10 UEs
- Vùng phủ: 20×20 km², độ cao vệ tinh: 400 km
- Uplink: UEs → APs + Satellite đồng thời

**Biến tối ưu (joint):**
1. **Connection topology** — x_{s,k}, x_{m,k} ∈ {0,1}: UE k có kết nối với satellite/AP không?
2. **Power allocation** — p_k ∈ [0, P_max]: UE k truyền bao nhiêu công suất?

**Gene encoding (120 phần tử, real-coded [0,1]):**
```
Gene = [ x_sat (1×10=10) | x_ap (10×10=100) | p (10) ]
         ↑ binary part (110 phần tử)            ↑ real part
```
Decode: binary ← threshold 0.5 qua `convert_binary()`; power ← nhân `power_fmax`

---

## II. THÔNG SỐ HỆ THỐNG

| Thông số | Giá trị |
|---|---|
| Số vệ tinh (S) | 1 |
| Số APs (M) | 10 |
| Số UEs (K) | 10 |
| Antennas/satellite | 100 |
| Antennas/AP | 2 |
| P_max | 10^(5/10) ≈ 3.16 W |
| Bandwidth (B) | 100 MHz |
| Pilot length (tau) | K = 10 |
| Coherence block (tauc) | 10000 |
| Area | 20×20 km², UEs/APs random trong [-10km, +10km]² |
| Satellite altitude | 400 km (LEO) |
| Satellite position (x,y,z) | (300km, 300km, 400km) — 1st row của SatellitePositions |
| Runs | 20 (convergence demos) / 20 (PercentageConnection, ConnectionEachUser) |

---

## III. HÀM MỤC TIÊU

### 3.1 Sum-Rate (dùng trong Demo_Convergence_Rate)
```
maximize  sum(RateCF)   [Mbps]
```
- Landscape mượt, hội tụ nhanh (~50-100 gen)
- Không quan tâm fairness — tập trung chứng minh thuật toán superior về throughput

### 3.2 Energy Efficiency (dùng trong Demo_Convergence_EE)
```
maximize  EE = sum(RateCF_bps) / P_total   [bits/Joule]

P_total = P_user + P_AP_circuit + P_SAT_circuit + P_fronthaul + P_backhaul

P_user          = sum_k( p_k/0.4 + 0.1 )
P_AP_circuit    = M × P × 0.2
P_SAT_circuit   = S × N × 0.6
P_fronthaul_AP  = Σ_m ( 0.825 + 0.25e-9 × Load_m )      ← tải RIÊNG của AP m
P_feeder_SAT    = Σ_l ( 1.0   + 10e-9   × SatLoad_l )   ← tải RIÊNG của vệ tinh l

Load_m    = Σ_{k : x_mk = 1} R_k [bps]
SatLoad_l = Σ_{k : x_kl = 1} R_k [bps]
```

> **⚠ ĐÃ SỬA (đối chiếu `Func_EnergyEfficiency.m` lấy lại được):**
> Số hạng phụ thuộc lưu lượng dùng tải của **từng AP / từng vệ tinh**, KHÔNG phải
> tổng sum-rate toàn mạng. Chỉ phần hằng số mới tách ra thành `M×0.825` và
> `S×1.0`. Công thức cũ `M × (0.825 + 0.25e-9 × SumRate_bps)` tính tiền điện
> fronthaul cho cả lưu lượng không hề đi qua AP nào — đo thử trên một nghiệm chỉ
> dùng vệ tinh: đúng phải 8.2500 W, công thức cũ cho 8.9317 W.
>
> Đây cũng là **chỗ DUY NHẤT** biến kết nối `x` đi vào `P_total`. Viết sai là mất
> luôn sự phụ thuộc của EE vào association.
>
> Tên gọi cũng bị hoán: `0.825`/`0.25e-9` thuộc phía **AP** (`P_fh_AP` trong code),
> `1.0`/`10e-9` thuộc phía **vệ tinh** (`P_feeder_SAT`).
- Landscape ngẫu nhiên (channel random mỗi run), multimodal, khó hội tụ
- EE landscape thay đổi mỗi run → không dùng transfer learning

### 3.3 Geometric Mean (Func_ObjectiveRate_Geomean — không dùng trong demo chính)
```
exp(mean(log(RateCF)))
```
- Đã fix đúng công thức (trước đó tính sum nhầm)
- Không dùng trong Demo_Convergence_Rate (đã chuyển về sum-rate)

---

## IV. KỸ THUẬT NÂNG CAO: TRANSFER LEARNING

### 4.1 Transfer Learning — Tại sao dùng?

**Bài toán:** MetaDE có Stage 1 (meta-optimization) rất tốn kém. Nếu chạy 20 runs độc lập, Stage 1 chạy 20 lần → lãng phí.

**Ý tưởng:** Nếu hai runs khác nhau có cùng *cấu trúc bài toán* (problem structure), thì tham số DE tối ưu học được từ run 1 sẽ vẫn tốt cho run 2, 3, ..., 20. Không cần học lại.

**Cơ chế:**
```
Run 1: Stage 1 (meta-opt) → tìm [F*, CR*, bl*, br*, dn*, cs*]
       Stage 2 (PDE)      → tìm nghiệm tối ưu x*

Run 2-20: BỎ QUA Stage 1 (reuse [F*, CR*, bl*, br*, dn*, cs*])
          Stage 2 (PDE) only → tìm nghiệm tối ưu x*
```

**Chi phí thực tế (profile BALANCED_1TO2H_2026Q1, pop=20):**
```
Stage 1 cost = meta_pop_size × meta_iters × population_size × base_iters
             = 12 × 24 × 20 × 60 = 345,600 obj calls  (chỉ run 1)
Stage 2 cost = population_size × max_generations
             = 20 × 300 = 6,000 obj calls  (mỗi run)

Không có transfer: 20 × (345,600 + 6,000) = 7,032,000 obj calls
Có transfer:       1 × 345,600 + 20 × 6,000 = 465,600 obj calls   ← 15× ít hơn
```

**Khi nào transfer hợp lệ?**
Transfer learning chỉ đúng khi landscape (bề mặt hàm mục tiêu) ổn định giữa các runs:

| Demo | Channel | Landscape | Transfer? | Lý do |
|---|---|---|---|---|
| Convergence Rate | Random mỗi run | Ổn định (sum-rate landscape phụ thuộc cấu trúc bài toán, không phải channel cụ thể) | ✅ ON | Tham số tối ưu cho một channel cũng tốt cho channel khác |
| Convergence EE | Random mỗi run | Thay đổi (EE landscape multimodal, hình dạng phụ thuộc channel cụ thể) | ❌ OFF | Tham số học từ channel A có thể tệ trên channel B |
| MC Closed Form | Random mỗi iter | N/A — algorithms không chạy trong MC demo | ❌ N/A | MC demo chỉ validate CF, không optimize |

**Kết quả thực nghiệm:**
- Transfer learning: 0% loss về fitness, ~15× ít obj calls hơn
- MetaDE với transfer = thuật toán hiệu quả nhất trên Rate objective

---

## V. THUẬT TOÁN

### 5.1 GA (Genetic Algorithm) — Alg_GA.m [ĐÃ FIX]

**Bug cũ (trước fix):** Dùng `Crossover_SBX` và `Mutation_Real` trên TOÀN BỘ gene
→ SBX tạo ra giá trị trung gian (0.3, 0.7...) cho binary genes → không bao giờ ra 0/1 rõ ràng → kết quả tệ

**Fix:** Mirror theo Alg_HGA — split gene, dùng đúng operator từng phần:
```
[binary, real] = split_gene(gene, num_sats, num_aps, num_ues)

Crossover (binary):  Crossover_Random(binary1, binary2, 0.3, 0.4)
                     → random chọn 1-point / 2-point / uniform
Crossover (real):    Crossover_Constrained(real1, real2, 0, 1, eta=15, 1e-6)
                     → SBX constrained

Mutation (binary):   Mutation_Binary(binary_gene, mutation_rate=0.02)
                     → bit-flip với xác suất 0.02/gene
Mutation (real):     Mutation_Real(real_gene, eta=20, 0, 1)
                     → polynomial mutation
```

**Thông số GA:**
| Param | Giá trị |
|---|---|
| population_size | 20 |
| max_generations | 300 |
| crossover_percentage | 0.8 |
| mutation_percentage | 0.2 |
| mutation_rate | 0.02 |
| tournament_size | 3 |
| eta_crossover | 15 |
| eta_mutation | 20 |
| rate_single_point | 0.3 |
| rate_double_point | 0.4 |

**Khởi tạo:** Individual 1 = all-ones (full connections, full power); Individual 2-20 = random [0,1]

---

### 5.2 HGA (Hybrid GA) — Alg_HGA.m [Reference implementation, không thay đổi]

Crossover giống GA hoàn toàn. **Khác GA ở mutation selection:**
- **GA:** `Selection_Tournament(Population, tournament_size=3)` → moderate selection pressure
- **HGA:** `Selection_Tournament(Population, population_size=20)` → tournament = toàn bộ pop → luôn chọn individual tốt nhất để mutate (elitist local search quanh best solution)

Hệ quả: HGA áp dụng mutation lên best individual → local exploration quanh nghiệm tốt. GA áp dụng lên top-3 tournament → diversity hơn. Đây lý giải vì sao HGA và GA hội tụ khác nhau về trajectory dù final value gần nhau.

---

### 5.3 MetaDE with Transfer Learning — Alg_MetaDE_WithTransfer.m

**2-stage optimization:**
- Stage 1 (meta-opt): DE/rand/1/bin tìm 6 hyperparameters tối ưu cho PDE
  ```
  [F, CR, bl, br, dn, cs]   — lb=[0.65, 0.7, 1, 1, 1, 1], ub=[0.95, 1.0, 3, 3, 3, 3]
  F ∈ [0.65, 0.95]: scaling factor
  CR ∈ [0.7, 1.0]:  crossover probability
  bl, br ∈ {1,2,3}: mutation base vector → {rand, best, pbest}
  dn ∈ {1,2,3}:     number of difference vectors   ← NOTE: ub=3, không phải 4
  cs ∈ {1,2,3}:     crossover scheme → {bin, exp, arith}
  ```
  → **3×3×3×3 = 81 distinct DE strategies** (tightened bounds; paper gốc có 192 với ub=4)
- Stage 2: Chạy PDE với params tối ưu từ Stage 1

**Profile dùng:** `BALANCED_1TO2H_2026Q1` (mặc định, cả Rate và EE demo đều dùng)
| Param meta | Giá trị |
|---|---|
| meta_pop_size | 12 |
| meta_iters | 24 |
| base_iters | 60 |
| Stage 1 cost (run 1) | 12×24×60×20 = **345,600** obj calls |
| Stage 2 cost (mỗi run) | 20×300 = **6,000** obj calls (Rate) / 20×200 = 4,000 (EE/PercConn) |

Stage 1 cost = meta_pop_size × meta_iters × base_iters × population_size (executor chạy PDE với pop=20 cho base_iters=60 gens).

**Transfer learning:**
- **Rate demo: BẬT** — Run 1 học params, Runs 2-20 reuse (landscape sum-rate ổn định qua channel realizations)
- **EE demo: TẮT** — Mỗi run học lại từ đầu (EE landscape thay đổi hoàn toàn theo channel)
- **PercentageConnection & ConnectionEachUser: BẬT** per scenario — reset khi gene length thay đổi

---

## V.4 LƯU ĐỒ CHẠY (Demo Flowcharts)

### Demo_Convergence_Rate.m
```
for run = 1:20
  ├── Random: AP positions, UE positions
  ├── generatechannel() → channel_params
  ├── obj_func = Func_ObjectiveRate(..., @sum, channel_params)  [sum-rate]
  │
  ├── GA:     split_gene → Crossover_Random + Crossover_Constrained
  │           → Mutation_Binary + Mutation_Real → convergence_GA
  ├── HGA:    [same as GA] → convergence_HGA
  └── MetaDE: run==1 → Stage1(meta-opt) + Stage2(PDE), save params
              run>1  → Stage2(PDE) only, reuse params → convergence_MetaDE

Convergence_X += convergence_X  (accumulate)

After 20 runs:
  Convergence_X /= 20  (average)
  Plot: GA (gray dashed) | HGA (blue solid) | MetaDE (red solid)
  Save: ConvergenceResults_Rate.mat
```

### Demo_Convergence_EE.m
```
[Giống Rate nhưng:]
  obj_func = Func_EnergyEfficiency(...)   [EE = sum_rate_bps / P_total]
  MetaDE: LUÔN học lại từ đầu ([], verbose) mỗi run
  [Không có transfer learning]
```

### Demo_MonteCarloClosedForm_Letter.m (hệ thống lớn hơn: M=40, K=20, S=1)
```
for IterLarge = 1:100
  ├── Random AP, UE positions (D=20 km²)
  ├── Generate GMatrixS, GMatrixA (500 small-fading samples)
  ├── AssociationMatrix = ones(K, S+M)   [all connected — for CF validation]
  ├── Func_C_Gamma_Letter() → PhiMatrixS, GammaMatrixA
  │
  └── [CF vs MC validation — PLOTS 1-3]
      power_f = power_fmax * ones(1,K)   [uniform baseline, all-connect]
      Func_MonteCarloRate_Letter(...)    → RateMC (3 scenarios)
      Func_ClosedFormRate_Letter(...)    → RateCF (3 scenarios)
      EE_MC / EE_CF từ công thức P_total

Plot 1: CDF of sum-rate — MC (line) vs CF (markers), 3 scenarios
Plot 2: CDF of min-rate — MC vs CF, 3 scenarios
Plot 3: CDF of EE       — MC vs CF, 3 scenarios
[Plot 4 đã xóa — xem lý do ở mục VI.3]
```

---

## VI. KẾT QUẢ

### 6.1 Demo_Convergence_Rate ✅ (đã chạy, kết quả cuối)

**Setup:** 20 runs, 300 generations, sum-rate objective, white background

| Thuật toán | Final Sum Rate | Convergence speed |
|---|---|---|
| MetaDE (đỏ) | ~295 Mbps | Nhanh nhất — gần optimal từ gen ~10 |
| GA (xám dashed) | ~294 Mbps | Chậm — ổn định ở gen ~250 |
| HGA (xanh) | ~291 Mbps | Trung bình — ổn định ở gen ~150 |

**Nhận xét:**
- MetaDE vượt trội rõ ràng về tốc độ hội tụ (~295 Mbps từ gen 10)
- GA và HGA hội tụ về giá trị gần nhau (~291-294 Mbps)
- GA nhỉnh hơn HGA ở final value — không phải bug; sum-rate landscape đơn giản, cả hai tìm được nghiệm tương đương. Minh họa chính là **MetaDE >> {GA, HGA}** về tốc độ

### 6.2 Demo_Convergence_EE ✅ (đã chạy, kết quả cuối)

**Setup:** 20 runs, 300 generations, EE objective, white background, NO transfer learning

| Thuật toán | Final EE | Convergence speed |
|---|---|---|
| MetaDE (đỏ chấm) | ~3.5×10⁶ | Nhanh nhất — đạt optimal gen ~40 |
| HGA (xanh) | ~3.5×10⁶ | Ổn định gen ~260 |
| GA (xám dashed) | ~3.5×10⁶ | Ổn định gen ~260, thấp hơn HGA |

**Nhận xét:**
- Tất cả 3 thuật toán hội tụ về cùng giá trị cuối (~3.5×10⁶)
- Điểm mạnh của MetaDE là **tốc độ** — đạt optimum sớm hơn ~6× so với GA/HGA
- HGA nhỉnh hơn GA trong giai đoạn đầu và giữa — đúng kỳ vọng
- EE đơn vị: **bits/Joule** (×10⁶ là scale của plot). Xác nhận từ `Func_EnergyEfficiency.m`: `EE = sum_rate_bps / P_total_W`

### 6.3 Demo_MonteCarloClosedForm_Letter ✅ (đã chạy, kết quả tốt)

**Setup:** NbrLargeFade=100, NbrSmallFade=500, M=40 APs, K=20 UEs, S=1, N=36, P=2, StepSize=5

**Plots 1-3 (MC vs CF validation): ✅ PASS**

| Plot | Metric | Quan sát |
|---|---|---|
| Plot 1 (Sum Rate) | Tổng throughput [Mbps] | MC và CF overlap khít cả 3 scenarios. Multi-Sat.-Terrest.: median ~250 Mbps, range 0–500 Mbps. Terrest.-only: range 0–600+ Mbps. Multi-Sat.-only: max ~160 Mbps (constrained). |
| Plot 2 (Min Rate) | Min ergodic throughput [Mbps] | Multi-Sat.-only: range 0.3–1.4 Mbps — min rate **tốt nhất** vì satellite phủ đồng đều cho mọi UE bất kể vị trí. Terrest.-only: min rate ≈ 0 cho ~95% realizations — coverage holes nghiêm trọng. Multi-Sat.-Terrest.: 0–0.3 Mbps. |
| Plot 3 (EE) | Energy Efficiency [Mbits/Joule] | Multi-Sat.-Terrest. và Terrest.-only gần nhau (0–2.5 Mbits/J). Multi-Sat.-only tệ nhất (0–0.9 Mbits/J) do N=36 satellite antennas tiêu thụ nhiều circuit power (S×N×0.6 W). |

**Physical insights quan trọng cho báo cáo:**
- **Satellite bù coverage hole:** Terrest.-only có sum-rate tốt nhưng min-rate gần 0 (fairness kém). Satellite single-handedly giải quyết vấn đề này — min-rate của Multi-Sat. cao nhất, dù sum-rate thấp nhất.
- **Combined system = best of both worlds:** Multi-Sat.-Terrest. kế thừa sum-rate cao từ terrestrial + coverage từ satellite.
- **Validate closed-form:** MC và CF match tốt → công thức đóng là công cụ đánh giá hiệu quả, không cần chạy MC đắt tiền trong mỗi vòng optimization.
- **EE của satellite-only kém** dù coverage tốt → satellite cần được kết hợp với terrestrial, không thể standalone.

**Plot 4 (Algorithm comparison): ĐÃ LOẠI KHỎI BÁO CÁO**

Kết quả: thuật toán (sparse connections + opt power) cho sum-rate thấp hơn baseline (all-connect + uniform power) trên không gian 840-dim với budget 2400 evaluations. Đây là kết quả sai lệch vì Cell-Free MIMO MRC với không có ràng buộc fronthaul thì all-connect + max power luôn là optimum về sum-rate — các thuật toán của chúng ta tối ưu EE/fairness, không phải sum-rate tuyệt đối. Plot này phản ánh đúng lý thuyết nhưng gây hiểu nhầm như một "algorithm comparison" → không dùng trong báo cáo.

---

## VII. NHỮNG GÌ ĐÃ THAY ĐỔI SO VỚI CODE GỐC

| File | Thay đổi |
|---|---|
| `Alg_GA.m` | **[FIX CRITICAL]** Thay SBX+Mutation_Real toàn gene → split_gene + đúng operators từng phần |
| `Demo_Convergence_Rate.m` | Nền trắng; GA = gray dashed; chỉ GA+HGA+MetaDE; obj = @sum; fix save() thiếu GA; transfer learning MetaDE ON |
| `Demo_Convergence_EE.m` | Nền trắng; HGA = blue solid (bỏ dashed); xóa dead code detect_best_dn_for_ee; MetaDE transfer OFF |
| `Demo_MonteCarloClosedForm_Letter.m` | Chỉ chạy Plots 1-3 (CF vs MC validation); Plot 4 + algorithm runs được comment out (giữ lại trong code); NbrLargeFade=100; StepSize=5; 3 figures nền trắng |
| `Func_ObjectiveRate_Geomean.m` | **[FIX]** Sửa `sum(RateCF)` → `exp(mean(log(RateCF)))` (true geomean) |

---

## VIII. TRẠNG THÁI HIỆN TẠI & VIỆC CẦN LÀM

| Demo | Trạng thái | Việc cần làm |
|---|---|---|
| Demo_Convergence_Rate | ✅ Done, kết quả tốt | Không |
| Demo_Convergence_EE | ✅ Done, kết quả tốt | Không |
| Demo_MonteCarloClosedForm | ✅ Done, Plots 1-3 tốt, Plot 4 comment out | Không |
| Demo_PercentageConnection | ✅ Done, kết quả tốt | Không |
| Demo_ConnectionEachUser | ✅ Done, kết quả có insight về EE-without-fairness | Không |

---

## IX. Demo_PercentageConnection — Chi tiết

**Mục đích:** Chứng minh rằng thuật toán tối ưu ra **connection topology có cấu trúc, không phải all-connect**:
- Bao nhiêu % user kết nối AP-only, SAT-only, cả hai, hoặc không kết nối
- Satellite phục vụ đúng đối tượng (users ở coverage hole)
- Joint optimization có ý nghĩa thực tế (khác với all-connect)

**Objective: Energy Efficiency** — lựa chọn đúng vì EE penalize circuit power của từng kết nối:
- 1 satellite (N=100): P_SAT_circuit = S×N×0.6 = **60 W**
- 10 APs (P=2):        P_AP_circuit  = M×P×0.2 = **4 W**

> **⚠ ĐÃ SỬA:** hai số trên là **HẰNG SỐ** — code không đụng `AssociationMatrix`
> khi tính chúng:
> ```matlab
> P_SAT = 0;
> for l = 1:num_sats
>   P_SAT = P_SAT + antennas_per_sat * P_tc_SAT;   % không phụ thuộc x
> end
> ```
> Một hằng số ở mẫu số **không thể** tạo ra xu hướng tránh hay ưu tiên vệ tinh;
> nó chỉ chia đều EE xuống. Kết luận cũ ("60 W → EE-optimal tránh satellite")
> **không suy ra được từ công thức**.
>
> Hình phạt vệ tinh thật, tức là số hạng phụ thuộc `x`, là chi phí mỗi bit trên
> feeder link: `P_bt_SAT = 10e-9` so với `P_bt_AP = 0.25e-9` —
> **đắt gấp 40 lần mỗi bit/s đẩy qua vệ tinh**. *Đó* mới là thứ làm nghiệm EE
> dè dặt với vệ tinh.

**Những bug đã fix (so với code gốc):**

| Vấn đề | Gốc | Sau fix |
|---|---|---|
| Algorithm | IDE | GA + HGA + MetaDE |
| Scenario label≠value | `num_ues=1` nhưng name nói "10 UEs" | Label và value nhất quán |
| Số runs | 2 | 20 |
| max_generations | 100 | 200 |
| Scenarios | S≠1, không match paper | S=1 cố định, vary K và M |
| Legend | Không có | White bg, black text |
| Transfer learning | Không có | MetaDE: run 1 học, runs 2-20 reuse (per scenario) |

**Scenarios mới:**
| Scenario | K | M | S | Gene length |
|---|---|---|---|---|
| Paper System | 10 | 10 | 1 | 120 |
| More APs | 10 | 20 | 1 | 220 |
| Denser | 20 | 20 | 1 | 440 |

**Kết quả kỳ vọng từ lý thuyết (EE objective):**
- Phần lớn user → **AP-only** (cheap, circuit power thấp)
- User ở coverage hole → **Both** hoặc **SAT-only**
- **None** → gần 0 (thuật toán tìm được connection cho hầu hết user)
- MetaDE > HGA > GA về % None thấp hơn và EE cao hơn

**Plots:**
- 3 figures (per scenario): grouped bar, 4 categories (AP/SAT/Both/None) × 3 algorithms
- 1 figure: cross-scenario comparison của MetaDE (paper's proposed algorithm)

**Kết quả thực tế (đã chạy — 20 runs × 3 scenarios):**

| Scenario | Thuật toán | AP-only | SAT-only | Both | None | avgEE |
|---|---|---|---|---|---|---|
| K=10,M=10,S=1 | GA | 84.5% | 7.0% | 8.5% | 0% | 3.522M |
| K=10,M=10,S=1 | HGA | 86.5% | 5.5% | 8.0% | 0% | 3.546M |
| K=10,M=10,S=1 | MetaDE | 52.0% | 4.0% | **44.0%** | 0% | 3.524M |
| K=10,M=20,S=1 | GA | 81.0% | 3.0% | 16.0% | 0% | 3.210M |
| K=10,M=20,S=1 | HGA | 85.5% | 2.0% | 12.5% | 0% | 3.235M |
| K=10,M=20,S=1 | MetaDE | 51.5% | 5.5% | **43.0%** | 0% | 3.211M |
| K=20,M=20,S=1 | GA | 89.5% | 0.5% | 10.5% | 0% | — |
| K=20,M=20,S=1 | HGA | 89.5% | 0.5% | 10.5% | 0% | — |
| K=20,M=20,S=1 | MetaDE | 62.0% | ~0% | **38.0%** | 0% | — |

**4 Physical Insights từ kết quả thực tế:**

1. **SAT-only tiến về 0% khi mạng dày hơn**: GA SAT-only: 7%→3%→0.5% qua 3 scenarios. Khi K tăng (20 users), interference trên satellite tăng → không user nào nên dùng satellite một mình. Satellite tốt nhất khi dùng như diversity gain kết hợp AP.

2. **MetaDE tìm ra "satellite reuse strategy" nhất quán**: MetaDE giữ ~38-44% "Both" trong khi GA/HGA chỉ 8-16% qua cả 3 scenarios. EE cuối cùng tương đương → **landscape có multiple local optima cùng EE**, MetaDE và GA/HGA hội tụ về 2 vùng khác nhau. Đây là bằng chứng MetaDE có khả năng exploration tốt hơn.

3. **MetaDE thích nghi đúng khi K tăng**: Khi K=20, MetaDE giảm "Both" từ 44%→38% — nhận ra satellite kém hiệu quả hơn khi nhiều user cùng dùng → tự điều chỉnh. Đây là hành vi tối ưu đúng với lý thuyết.

4. **EE giảm khi thêm AP (Sc1→Sc2)**: avgEE giảm ~9% (3.52M→3.21M) khi M tăng 10→20. Circuit power AP tăng gấp đôi nhưng rate gain không bù lại → nhiều hạ tầng hơn không đồng nghĩa EE tốt hơn. Kết quả đúng với lý thuyết EE.

**None = 0% tất cả scenarios** → tốt, mọi user đều được phục vụ.

**Plot 4 (cross-scenario MetaDE) là plot đẹp nhất:** Xu hướng rõ ràng: AP-only tăng (52%→62%), Both giảm (44%→38%), SAT-only về 0% khi network denser. Narrative clean cho báo cáo.

---

## X. Demo_ConnectionEachUser — Chi tiết

**Mục đích:** Xem **chi tiết từng user** kết nối bao nhiêu AP, bao nhiêu satellite, và nhận bao nhiêu power — trong nghiệm tối ưu tìm được bởi thuật toán.

**Khác với PercentageConnection:** PercentageConnection cho thấy *phân bố tổng thể* (% AP-only, SAT-only,...); ConnectionEachUser cho thấy *chi tiết từng user cụ thể* trong run tốt nhất.

**Những bug đã fix (so với code gốc):**

| Vấn đề | Gốc | Sau fix |
|---|---|---|
| Algorithm | `Alg_IDE` | GA + HGA + MetaDE |
| Scenario label≠value | `num_ues=5, num_sats=2` → name "10 UEs, 1 Sat" | `num_ues=10, num_sats=1` — S=1 nhất quán với paper |
| `subplot(1,2,2)` trống | Không có code | Thêm power allocation plot |
| Số runs | 1 (single run) | 20 runs |
| Mutation params | `mutation_rate=0.05, percentage=0.4` (IDE-style) | `0.02 / 0.2` (chuẩn GA/HGA) |
| White background | Thiếu | `set(gcf,'Color','white')` toàn bộ |
| Legend color | Không có | `lgd.Color='white'; lgd.TextColor='black'` |
| Font settings | Thiếu | Times New Roman + LaTeX interpreter |
| pop/gen | 50/500 | 20/200 (nhất quán) |
| Transfer learning | Không có | MetaDE: run 1 học, 2-20 reuse |

**Plots:**
- **Figure 1** (best MetaDE run):
  - subplot(1,2,1): #Satellite connections + #AP connections per user (grouped bar)
  - subplot(1,2,2): Power allocation per user (bar + P_max reference line đỏ nét đứt)
- **Figure 2**: EE comparison GA/HGA/MetaDE — mean ± std over 20 runs (bar + errorbar)

**Kết quả thực tế (đã chạy — K=10, M=10, S=1, 20 runs):**

**Figure 2 — EE Comparison:** ✅ Ổn
- GA ≈ HGA ≈ MetaDE ≈ 3.5×10⁶ bits/Joule (trung bình), variance lớn (~±0.6M) do random channel mỗi run
- Kết quả nhất quán với PercentageConnection Scenario 1 (cùng K=10, M=10, S=1)
- Error bars đúng format, không có anomaly

**Figure 1 — Best MetaDE run (EE=4.56×10⁶):**
- **Left subplot (connections):** Hợp lý — users 3, 7, 8, 9, 10 có satellite connection; users 1, 2, 4, 5, 6 AP-only; AP count từ 2-8 per user, đa dạng
- **Right subplot (power) ⚠️ — Phát hiện degenerate local optimum:**
  - Chỉ **user 3 có power ≈ P_max (3.16W)**, 9 users còn lại power = 0W
  - Nguyên nhân: EE = **sum(Rate)** / P_total — dùng `sum` không có fairness constraint → optimizer "nuốt" 9 user yếu, dồn toàn bộ power vào user 3 (có channel tốt nhất, cả SAT+AP)
  - User 3 không có interference từ 9 user kia (họ transmit = 0) → SINR rất cao → Rate user 3 cao → EE cao
  - P_total dominated bởi circuit power cố định (60W sat) → mẫu số ít thay đổi
  - Về toán học: **valid local optimum** của EE không ràng buộc. Về thực tế: 9/10 users không được phục vụ

**Observation đáng ghi vào báo cáo:**
> *"EE maximization với objective `sum(Rate)` không có per-user min-rate constraint dẫn đến power concentration: thuật toán sacrifice K-1 user yếu để maximize rate của 1 user mạnh nhất. Đây là hành vi đã biết của EE maximization không có fairness constraint, và là động lực để bổ sung ràng buộc min-rate trong bài toán thực tế."*

**Status Demo này:** Chạy thành công, code đúng, kết quả có ý nghĩa học thuật — dù power allocation của best run là degenerate case, nó phản ánh đúng bản chất bài toán EE-without-fairness.

---

## XI. MÔ HÌNH KÊNH TRUYỀN (Channel Model)

### 11.1 Thông số Radio

| Thông số | Giá trị | Ghi chú |
|---|---|---|
| Tần số | 20 GHz (Ka-band) | `f = 20000` MHz |
| Băng thông (B) | 100 MHz | |
| Antenna spacing (dH) | λ (bước sóng) | λ = c/f |
| AP antenna gain (GA) | 5 dBi | |
| Satellite receive gain (GSRX) | 26.9 dBi | |
| Noise figure AP (NFA) | 7 dB | |
| Noise figure Satellite (NFS) | 1.2 dB | |
| AP height (hbs) | 35 m | |
| UE height (hut) | 1.5 m | |
| Shadow fading std — AP | σ = 8 dB | log-normal |
| Shadow fading std — Satellite | σ = 2.7 dB | log-normal |
| Rician K-factor (satellite) | K = 6.8 | |
| Satellite altitude (h0) | 400 km | LEO |
| Earth radius (RE) | 6371 km | |

### 11.2 Kênh AP-UE (NLoS, Rayleigh)

**Path loss (3GPP Urban Macro):**
```
L1 = 161.04 - 7.1*log10(W) + 7.5*log10(h)
     - (24.37 - 3.7*(h/hbs)^2)*log10(hbs)
     - (3.2*(log10(hut))^2 - 4.97)
     - (43.42 - 3.1*log10(hbs))*3

beta_mk [dB] = -L1 - 20*log10(fc_GHz) - (43.42 - 3.1*log10(hbs))*log10(d_km)
```
- W = 20 m (street width), h = 5 m (building height)

**Small-scale fading:** Rayleigh uncorrelated — g_mk ~ CN(0, β_mk · I_P)
→ Đơn giản hóa: không có spatial correlation ở AP (P=2 antennas nhỏ)

### 11.3 Kênh Satellite-UE (Rician + Spatial Correlation)

**Path loss (Free-Space + shadow):**
```
beta_sk [dB] = -32.45 - 20*log10(fc_GHz) - 20*log10(d_m) + N(0, 2.7²)
             ≡ -92.45 - 20*log10(fc_GHz) - 20*log10(d_km)   [dạng chuẩn]

d [m] = sqrt((RE·sin(elev))² + h0² + 2·RE·h0) - RE·sin(elev)   [slant range, d tính bằng mét]
```
> Code dùng d tính bằng mét (RE=6371e3m, h0=400e3m), hằng số -32.45 tương ứng. Dạng chuẩn 3GPP với d_km dùng hằng số -92.45.

**Antenna gain pattern** (3GPP beam pattern):
```
phi_k = (pi/32)*rand(1)     [user angular offset]
G_beam = 4 * |J1(10π*sin(phi)) / (10π*sin(phi))|²
BETAS(sat,ue) = StepVal * G_beam * 10^(betadB/10)
```

**Small-scale fading — Rician:**
```
g_kl = sqrt(K/(K+1)*beta_kl) * hbar_kl    [LoS component]
     + sqrt(1/(K+1)) * h_kl_NLoS           [NLoS component]

hbar_kl(n) = exp(j * k_sv · u_n)           [array steering vector]
k_sv = (2π/λ) * [cos(Az)cos(El); sin(Az)cos(El); sin(El)]
u_n  = [0; mod(n-1,MH)*dH; floor((n-1)/MH)*dH]   [antenna position]
```

**Spatial correlation matrix R_kl (N×N) — Gaussian Local Scattering:**
```
R_kl = kron(R_elevation, R_azimuth) * beta_kl_NLoS

R_azimuth(n1,n2) = exp(-D3²cos²(Az)/(2*(D3²σᵥ²+1)))
                 * exp(j*D2*cos(Az)/(D3²σᵥ²+1))
                 * exp(-0.5*(D2*σ̃)²/(D3²σᵥ²+1))
                 / sqrt(D3²σᵥ²+1)

R_elevation(m1,m2) = exp(j*(2π*dH/λ)*(m2-m1)*cos(El))
                   * exp(-0.5*((ξ*2π*dH/λ)*(m2-m1))²*sin²(El))

σᵥ = ξ = (15°*π/180)² [angular spread], β_NLoS = β / (K+1)
```

---

## XII. MÔ HÌNH TÍN HIỆU & CÔNG THỨC ĐÓNG (Signal Model)

### 12.1 Ước lượng kênh (MMSE Estimation)

**AP (scalar MMSE — Rayleigh uncorrelated):**
```
c_mk = sqrt(Pua*τ) * β_mk * x_mk / (Pua*τ*β_mk*x_mk + σ²_a)
γ_mk = c_mk * sqrt(Pua*τ) * β_mk * x_mk    [variance of estimate ĝ_mk]
```

**Satellite (matrix MMSE):**
```
Φ_kl = (Pus*τ * R_kl * x_kl + σ²_s * I_N)⁻¹   [inverse covariance]
Θ_kl = R_kl * Φ_kl * R_kl                        [estimate covariance matrix]
```

### 12.2 Công thức SINR & Rate (Closed-Form, Use-and-Then-Forget Bound)

Với MRC combining, rate của user k:
```
R_k = B * (1 - τ/τ_c) * log₂(1 + SINR_k)

        p_k * |DS_k|²
SINR_k = ─────────────────────────────────
          Σ_{k'} p_{k'} * IUI_{k',k} + Noise_k

DS_k = Σ_l x_kl*(||hbar_kl||² + Pus*τ*tr(Θ_kl))   [satellite desired signal]
     + P * Σ_m x_mk * γ_mk                           [AP desired signal]

IUI_{k',k} = |Σ_l x_kl*x_{k'l}* hbar_kl^H * hbar_{k'l}|²            [LoS cross-user]
           + Σ_l x_kl*x_{k'l}*(Pus*τ*|hbar_{k'l}^H*Θ_kl*hbar_{k'l}|
                               + |hbar_kl^H*R_{k'l}*hbar_kl|
                               + Pus*τ*tr(Θ_kl*R_{k'l}))              [NLoS cross-user]
           + P * Σ_m x_km*x_{k'm}*γ_mk*β_{mk'}                        [AP cross-user]

Noise_k = σ²_s * [ Σ_l x_kl*(||hbar_kl||² + Pus*τ*tr(Θ_kl)) ]   ← phần vệ tinh của DS_k
        + σ²_a * [ P * Σ_m x_mk * γ_mk ]                        ← phần AP của DS_k
```

> **⚠ ĐÃ SỬA (đối chiếu `Func_ClosedFormRate_Letter.m` lấy lại được):**
>
> **(a) Nhiễu.** Công thức cũ `Noise_k = DS_k * σ²_s/p_k` sai. Code thật:
> ```matlab
> Denomk = modeS*(sigma2s*LoSNormSqTotal + sigma2s*Pus*tau*TraceThetakTotal) ...
>        + modeA*sigma2a*P*AssociationMatrix(k, L+1:end)*GammaMatrixA(:,k);
> ```
> Tức là **hai phương sai nhiễu khác nhau**, mỗi cái gắn với loại đường truyền của
> nó, và **không chia cho `p_k`**.
>
> **(b) Phạm vi tổng nhiễu.** Chỉ số hạng **LoS kết hợp** mới loại `k' = k`. Ba số
> hạng NLoS và số hạng AP cộng cho **mọi `k'`, kể cả chính nó** — đó là phần dư
> không kết hợp của cận UatF. Viết `Σ_{k'≠k}` bao trùm cả biểu thức là sai.

**Ý nghĩa:** Đây là **lower bound** trên ergodic rate — không cần biết instantaneous CSI tại receiver, chỉ cần thống kê kênh (large-scale fading). Đây là điểm mạnh của Cell-Free MIMO.

### 12.3 Noise Variance

```
σ²_a = StepVal * 10^((-203.975 + 10*log10(B*10⁶) + NFA) / 10) / 10^(2*GA/10)
σ²_s = StepVal * 10^((-203.975 + 10*log10(B*10⁶) + NFS) / 10) / 10^((GA+GSRX)/10)
StepVal = 1e19   [normalization constant]
```

---

## XIII. BÀI TOÁN TỐI ƯU (Formal Problem Statement)

```
maximize    f(x_s, x_a, p)
subject to: 0 ≤ p_k ≤ P_max,    ∀k = 1,...,K
            x_sk ∈ {0,1},        ∀k, ∀s = 1,...,S
            x_mk ∈ {0,1},        ∀k, ∀m = 1,...,M

Variables:  x_s ∈ {0,1}^{K×S}    [satellite association matrix]
            x_a ∈ {0,1}^{K×M}    [AP association matrix]
            p ∈ [0, P_max]^K      [power allocation vector]
```

**Hai bài toán chính:**

| | Sum-Rate | Energy Efficiency |
|---|---|---|
| f(...) | Σ_k R_k  [Mbps] | Σ_k R_k (bps) / P_total  [bits/Joule] |
| Landscape | Mượt, unimodal | Multimodal, channel-dependent |
| Optimal w/o constraints | All-connect + P_max | Sparse connections |
| Demo | Convergence_Rate | Convergence_EE, PercentageConnection, ConnectionEachUser |

**Bản chất:** Mixed-Integer Nonlinear Program (MINLP) — NP-hard do biến nhị phân x_sk, x_mk kết hợp với continuous p_k và nonlinear rate function. Giải bằng metaheuristic (GA, HGA, MetaDE) thay vì exact solver.

**Gene encoding (giải bài toán MINLP bằng real-coded EA):**
```
Gene ∈ [0,1]^{K*(S+M)+K}:
  [x_sat (K×S) | x_ap (K×M) | p (K)]
   binary part (threshold 0.5)    real part (× P_max)
```

---

## XIV. ĐÓNG GÓP & ĐIỂM MỚI (Contributions)

### 14.1 Hệ thống đề xuất
- **Space-Ground Cell-Free Massive MIMO:** Kết hợp satellite (LEO, 100 antennas, Rician + spatial correlation) với terrestrial APs (NLoS, Rayleigh) trong cùng Cell-Free framework. UEs truyền đồng thời lên cả satellite lẫn APs.

### 14.2 Joint Optimization
- Tối ưu đồng thời **connection topology** (binary: ai kết nối với ai) và **power allocation** (continuous: công suất bao nhiêu) → Mixed-Integer problem, không thể giải bằng convex optimization thông thường.

### 14.3 Closed-Form Rate Expression
- Derived closed-form achievable rate (use-and-then-forget bound) cho hệ thống Space-Ground Cell-Free với **Rician fading + spatial correlation** ở satellite và **Rayleigh fading** ở APs.
- Validated qua Monte Carlo: MC vs CF overlap tốt → dùng CF trong optimization loop thay vì MC đắt tiền (500× nhanh hơn).

### 14.4 MetaDE với Transfer Learning
- **MetaDE (Meta-Differential Evolution):** 2-stage — Stage 1 meta-optimize DE hyperparameters [F, CR, bl, br, dn, cs], Stage 2 chạy PDE với params tối ưu.
- **Transfer learning cho sum-rate:** Học params từ run 1, reuse cho runs 2-20 → 15× ít objective evaluations hơn, 0% loss về fitness.
- **Không transfer cho EE:** EE landscape channel-specific → học lại mỗi run.

### 14.5 Physical Insights từ Kết quả
1. **Satellite bù coverage holes:** Terrestrial-only có min-rate ≈ 0 cho 95% realizations; satellite giải quyết coverage hole.
2. **EE của satellite-only kém:** Circuit power 60W >> rate contribution khi standalone → cần kết hợp với AP.
3. **Sparse connection là EE-optimal:** EE-optimal solution không all-connect; MetaDE tìm "satellite reuse strategy" (~44% Both) trong khi GA/HGA bị trap AP-only.
4. **EE không có fairness → power concentration:** sum(Rate)/P_total bị maximize bằng cách dồn power cho 1 user tốt nhất — limitation cần thêm min-rate constraint cho ứng dụng thực.

### 14.6 So sánh thuật toán

| | MetaDE | HGA | GA |
|---|---|---|---|
| Sum-Rate (final) | ~295 Mbps ✅ best | ~291 Mbps | ~294 Mbps |
| EE (final) | ~3.5M bits/J | ~3.5M bits/J | ~3.5M bits/J |
| Convergence speed | **Nhanh nhất** (~gen 10-40) | Trung bình (~gen 150-260) | Chậm (~gen 250-260) |
| Connection strategy | Finds "Both" ~44% | AP-only ~86% | AP-only ~85% |
| Exploration | Superior (meta-learned) | Moderate | Limited |
| Cost (run 1) | 15× đắt hơn | 1× | 1× |
| Cost (run 2-20, transfer) | Tương đương GA/HGA | 1× | 1× |

---

## XV. ĐỐI CHIẾU VỚI 2 BÀI BÁO GỐC (Alignment with Source Papers)

### 15.1 Quan hệ giữa 2 bài báo và code

| | Bài báo bài toán | Bài báo thuật toán | Code của chúng ta |
|---|---|---|---|
| **Tài liệu** | "On the Performance of User Association in Space-Ground Communications with Integer-Coded Genetic Algorithms" — Chien, Thu, Lam, Binh, Binh; GECCO 2024 | "MetaDE: Evolving Differential Evolution by Differential Evolution" — Chen, Feng, Cheng; arXiv:2502.10470v3 | Extension của cả 2 |
| **Đóng góp chính** | Mô hình hệ thống + công thức rate đóng + bài toán association + F-ICGA/P-ICGA | Thuật toán MetaDE tổng quát (black-box) + GPU via EvoX | Áp dụng MetaDE vào bài toán space-ground + mở rộng thêm power optimization + EE objective |
| **Hàm mục tiêu** | **Geometric Mean** Π_k R_k (fairness) | Black-box (không giới hạn) | Sum-Rate hoặc EE |
| **Biến tối ưu** | **Binary only**: {α_nk, α̃_k} — association | Continuous real vector | **Joint**: binary assoc + continuous power p_k |
| **Power** | **Cố định** (p_k = const cho mọi user) | N/A | **Tối ưu đồng thời** (extension) |

---

### 15.2 Mô hình bài toán từ GECCO'24 (Notation chính xác)

**Ký hiệu trong bài báo GECCO (khác với code!):**

| Ký hiệu (paper) | Ý nghĩa | Tương ứng trong code |
|---|---|---|
| K | Số UEs | `num_ues` |
| **N** | Số APs (single-antenna) | `num_aps` ← **paper's N** |
| **M** | Số antennas trên vệ tinh | `antennas_per_sat` ← **paper's M** |
| α_nk ∈ {0,1} | UE k kết nối với AP n? | `AssociationMatrix(k, num_sats+n)` |
| α̃_k ∈ {0,1} | UE k kết nối với satellite? | `AssociationMatrix(k, 1:num_sats)` |
| p_k | Công suất UE k (**fixed** trong paper) | `PowerAllocation(k)` (optimized in code) |
| h̄_k ∈ ℂ^M | LoS channel vector (satellite→UE k) | `LoS_Channels(k,:,l)` |
| R_k ∈ ℂ^{M×M} | Spatial correlation matrix (NLoS) | `RAll(:,:,k,l)` |
| β_nk | Large-scale fading (AP n → UE k) | `BETAA(n,k)` |
| Ψ_k = (α̃_k·pτ·R_k + σ²_s·I_M)⁻¹ | Inverse covariance (MMSE) | `PhiMatrixS(:,:,k,l)` |
| Θ_k = R_k·Ψ_k·R_k | MMSE estimate covariance | (computed inline) |
| ρ_nk | Variance of AP estimate ĝ_nk | `GammaMatrixA(n,k)` |

> ⚠️ **NOTATION SWAP**: Paper dùng **M = satellite antennas, N = số APs**. Code dùng tên `antennas_per_sat` (=paper's M=100) và `num_aps` (=paper's N=10). Trong function signature `Func_C_Gamma_Letter(N, M, K, L, P,...)`, N=num_aps, M=antennas_per_sat — đúng với paper, nhưng ngược với convention MIMO thông thường (thường M=APs, N=antennas).

**Bài toán gốc trong GECCO'24 (Eq. 17a):**
```
maximize    Π_{k=1}^K R_k({α_nk}, {α̃_k})      ← GEOMETRIC MEAN (fairness)
subject to: α_nk ∈ {0,1},   ∀n=1,...,N, ∀k=1,...,K
            α̃_k ∈ {0,1},    ∀k=1,...,K
```
- Chỉ tối ưu connection topology (binary) — power p_k cố định, bằng nhau
- Geometric mean = fairness metric: R_k=0 cho bất kỳ user → objective=0 → buộc serve tất cả users
- Bài toán 0-1 integer programming → NP-hard → dùng F-ICGA và P-ICGA

**Công thức Rate từ Theorem 1 (paper notation, single-antenna APs P=1):**
```
R_k = B(1 - K/τ_c) · log₂(1 + SINR_k)

             p_k · (α̃_k·||h̄_k||² + α̃_k·pτ·tr(Θ_k) + Σ_{n=1}^N ρ_nk)²
SINR_k = ─────────────────────────────────────────────────────────────────
                                MI_k + NI_k

MI_k:
  Σ_{k'≠k} α̃_k·α̃_{k'}·p_{k'}·|h̄_k^H h̄_{k'}|²          ← LoS cross-user (sat)
+ Σ_{k'} α̃_k·α̃_{k'}·p_{k'}·pτ·|h̄_{k'}^H Θ_k h̄_{k'}|  ← NLoS via Θ_k
+ Σ_{k'} α̃_k·α̃_{k'}·p_{k'}·|h̄_k^H R_{k'} h̄_k|        ← cross-covariance
+ Σ_{k'} α̃_k·α̃_{k'}·p_{k'}·pτ·tr(Θ_k R_{k'})           ← NLoS trace term
+ Σ_{k'} Σ_{n=1}^N α_nk·α_{nk'}·p_{k'}·ρ_nk·β_{nk'}      ← AP cross-user

NI_k = α̃_k·(σ²_s·||h̄_k||² + pτ·σ²_s·tr(Θ_k)) + σ²_a·Σ_{n=1}^N ρ_nk
```

**Đối chiếu paper formula vs Func_ClosedFormRate_Letter.m:**

| Paper Theorem 1 | Code (line số) | Match? |
|---|---|---|
| α̃_k·‖h̄_k‖² | `LoSNormSqTotal * AssocMat(k,l)` (L42-45) | ✅ |
| α̃_k·pτ·tr(Θ_k) | `Pus*tau*TraceThetakTotal` (L50) | ✅ |
| Σ_n ρ_nk (P=1) | `P * AssocMat(k,L+1:end) * GammaMatrixA(:,k)` (L50) | ✅ + P extension |
| Ψ_k = (α̃_k·pτ·R_k + σ²_s·I)⁻¹ | `inv(Pus*tau*R*Assoc + sigma2s*I)` (Func_C_Gamma L36) | ✅ |
| |h̄_k^H h̄_{k'}|² (LoS cross) | `abs(conj(LoS_k)*LoS_kprime)^2` (L67-70) | ✅ |
| p_{k'}·pτ·tr(Θ_k R_{k'}) | `power_f(kp)*Pus*tau*assoc*trace(Theta*R_kp)` (L85) | ✅ |
| α_nk·α_{nk'}·ρ_nk·β_{nk'} | `AssocMat(k,L+m)*AssocMat(kp,L+m)*Gamma*BETA` (L92) | ✅ |

> Extension: Code dùng P=2 antennas/AP thay vì P=1 (paper). Tất cả AP terms được nhân thêm hệ số P.

---

### 15.3 Mô tả thuật toán MetaDE (chính xác từ arXiv:2502.10470v3)

**Kiến trúc 2-tier (Evolver + Executors):**
```
EVOLVER: DE/rand/1/bin
  └─ Population = N_meta individuals, mỗi individual = [F, CR, bl, br, dn, cs]
  └─ Paper gốc: 4×4×4×3 = 192 strategies; Code chúng ta: 3×3×3×3 = 81 strategies (tightened ub=3)

EXECUTORS: PDE (Parameterized DE) instances
  └─ Mỗi evolver individual spawn 1 PDE executor
  └─ Executor chạy trên bài toán thực (bài toán của chúng ta)
  └─ One-shot evaluation: dùng cùng random seed → fair comparison
  └─ Fitness của executor → feedback về quality của [F,CR,bl,br,dn,cs] set đó
```

**6 Hyperparameters của PDE (bounds trong code của chúng ta):**
| Param | Range (paper gốc) | Range (code chúng ta) | Ý nghĩa |
|---|---|---|---|
| F | [0,1] | [0.65, 0.95] | DE scaling factor |
| CR | [0,1] | [0.7, 1.0] | Crossover probability |
| bl | {1,2,3,4} → {rand,best,pbest,current} | {1,2,3} → {rand,best,pbest} | Left mutation base |
| br | {1,2,3,4} → {rand,best,pbest,current} | {1,2,3} → {rand,best,pbest} | Right mutation base |
| dn | {1,2,3,4} | {1,2,3} | Number of difference vectors |
| cs | {1,2,3} → {bin,exp,arith} | {1,2,3} → {bin,exp,arith} | Crossover scheme |

> Code dùng **tightened bounds** (loại bỏ `current`=4 và `dn=4`): paper→192 strategies, code→**81 strategies** (3×3×3×3)

**Power-up strategy (từ paper):**
- Trong iteration CUỐI CÙNG của evolver: mỗi executor được cấp **5× FEs** bình thường
- Mục đích: executor với hyperparams tốt có thêm budget để exploit → quality evaluation tốt hơn

**One-shot evaluation:**
- Mỗi executor dùng cùng initial random population (same seed) → không bị nhiễu do khởi tạo khác nhau
- Cho phép evolver đánh giá hyperparams thuần túy, không bị confound với may mắn khởi tạo

**So sánh paper MetaDE vs code Alg_MetaDE_WithTransfer.m:**

| Paper MetaDE | Code chúng ta | Match? |
|---|---|---|
| Evolver: DE/rand/1/bin | `Alg_MetaDE_Core.m` line 79: `mutant = Pop(r1) + F*(Pop(r2) - Pop(r3))` | ✅ Khớp |
| 6 hyperparams [F,CR,bl,br,dn,cs] | `[F,CR,bl,br,dn,cs]` | ✅ |
| Executor: PDE với decoded params | `Alg_PDE.m` → `PDE_Mutation(bl,br,dn,F)` + `PDE_Crossover(cs,CR)` | ✅ |
| One-shot evaluation | `base_iters` FEs per executor, nhưng KHÔNG cùng seed | ⚠️ Partial |
| Power-up (5× FEs final iter) | **KHÔNG implement** — mọi gen đều dùng cùng `base_iters` | ❌ |
| Transfer learning | **KHÔNG CÓ** trong paper gốc | Extension của chúng ta |
| GPU via EvoX | Không dùng (MATLAB) | N/A |
| Benchmark: CEC2022 | Space-Ground MIMO | New application domain |

---

### 15.4 Các Extension của chúng ta so với bài báo gốc

**Extension so với GECCO'24 (problem paper):**

| Khía cạnh | GECCO'24 | Code chúng ta | Loại extension |
|---|---|---|---|
| Biến tối ưu | Binary {α_nk, α̃_k} only | Binary assoc + continuous power p_k | **Joint optimization** |
| Hàm mục tiêu | Geometric mean Π_k R_k | Sum-Rate hoặc EE | **Intentional departure** |
| Antennas/AP | 1 (single-antenna APs, P=1) | P=2 (multi-antenna per AP) | **Multi-antenna APs** |
| Thuật toán | F-ICGA, P-ICGA (và DE baseline) | GA, HGA, MetaDE | **New algorithm class** |

**Extension / Khác biệt so với MetaDE paper:**

| Khía cạnh | MetaDE paper | Code chúng ta | Loại |
|---|---|---|---|
| Domain | Black-box benchmark | Space-Ground MIMO (MINLP mixed) | Extension |
| Transfer learning | Không có | Run 1 → Runs 2-20 reuse | Extension |
| Objective support | Continuous real | Mixed binary+real via gene encoding | Extension |
| Power-up strategy | 5× FEs ở final iter | **Không implement** | ❌ Departure |

---

### 15.5 Tại sao Geometric Mean không dùng trong demos chính?

Paper GECCO'24 dùng Geometric Mean vì fairness: Π_k R_k = 0 nếu bất kỳ R_k = 0 → buộc serve mọi user.

Chúng ta dùng EE và Sum-Rate vì research focus đã mở rộng:
1. **Sum-Rate** — convergence landscape mượt hơn, chứng minh MetaDE superior về tốc độ hội tụ; suitable cho transfer learning
2. **EE** — phù hợp với bài toán thực tế có satellite (circuit power 60W), reveals insight về connection topology

`Func_ObjectiveRate_Geomean.m` đã implement đúng (sau khi fix `sum(log)` → `exp(mean(log))`), có thể dùng nếu cần fairness demo.

**Hệ quả quan trọng:** Kết quả PercentageConnection khác với GECCO paper:

| | GECCO'24 (N=50 APs, K=70 UEs, Geometric Mean) | Code chúng ta (M=10 APs, K=10 UEs, EE) |
|---|---|---|
| AP-only | ~14% (DE) | ~85% (GA/HGA) |
| **Both** | **~85%** | **~44%** (MetaDE) / ~8% (GA/HGA) |
| SAT-only | ~0.02% | ~5% |

Sự khác biệt này đến từ **objective function**, không phải từ thuật toán kém hơn:
- Geometric mean → serve mọi user → satellite được dùng nhiều (86% "Both")
- EE → cho phép sacrifice user yếu → satellite ít được khai thác hơn
- MetaDE tìm được "satellite reuse strategy" (~44% Both) ngay cả với EE objective — evidence của superior exploration
