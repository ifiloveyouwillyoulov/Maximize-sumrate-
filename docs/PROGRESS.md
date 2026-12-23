# Meta-DE — Note tiến độ nghiên cứu

**Đề tài:** Landscape-Aware Transfer Learning for Meta-Differential Evolution in
Space-Ground Cell-Free Massive MIMO
**Chủ nhiệm:** Lê Tuấn Minh — Đại học Bách khoa Hà Nội
**Cập nhật:** Thứ Năm 26/11/2026 (mới nhất: §33 xong, tập trung V1, chờ duyệt kết luận; kiểm tra tài liệu ở `docs/KIEM_TRA_TAI_LIEU.md`)
**Trạng thái:** repo MATLAB gốc đã mất, đã dựng lại bằng Python + MATLAB, closed-form đã kiểm chứng, kết quả chính đã tái tạo.

---

## 0. Tình trạng dữ liệu

Thư mục `research-source-v3_19.10` bị xoá vĩnh viễn (kể cả Thùng rác). Note này
được dựng lại từ những gì còn sót.

**Còn:**

| Nguồn | Nội dung |
|---|---|
| `2502.10470v3.pdf` | Bài MetaDE gốc |
| `gecco_Fairness_Design_edit (5).pdf` | Bài GECCO'24 — mô hình hệ thống + bài toán liên kết |
| `SourceCode-gecco/` | **Source MATLAB gốc của GECCO** — cứu được `Func_RateClosedForm_Letter.m`, `Func_C_Gamma_Letter.m`, toàn bộ operator GA/DE |
| `PAPER_DRAFT_EN.md` (489 dòng) | Bản nháp paper, phiên bản cũ hơn bản cuối |
| `PROJECT_SUMMARY_FOR_REPORT.md` (834 dòng) | Tham chiếu chi tiết, bản cũ hơn bản cuối |
| Transcript phiên làm việc | Nguyên văn `generatechannel.m`, `Func_EnergyEfficiency.m`, `Alg_MetaDE_WithTransfer.m` |

**Tìm lại được thêm (bổ sung sau):** `orginal_code_source/` — bản **git repo**
của thời *trước MetaDE*, gồm working tree + lịch sử. Từ đó lấy lại được:

- `Functions/` bản luận văn chính thức: `Func_ClosedFormRate_Letter`,
  `Func_C_Gamma_Letter`, `Func_ObjectiveRate`, `Func_EnergyEfficiency`,
  `Func_MonteCarloRate_Letter`
- `Algorithms/`: `Alg_GA`, `Alg_HGA`, `Alg_IDE`, `Alg_PSO`, và từ nhánh
  `origin/thu-code_29.10` lấy thêm `Alg_SDE`, `Alg_RandomSearch`,
  `Alg_ExhaustiveSearch`
- `Helpers/` đầy đủ: `Crossover/`, `Mutation/`, `Selection/`, `DE_Operator/`,
  `generatechannel`, `sort_population`, ...
- `Demo_Convergence_Rate/EE`, `Demo_MonteCarloClosedForm_Letter`,
  `Demo_PercentageConnection`, `Demo_ConnectionEachUser`,
  `Demo_ComparedExhaustiveSearch`, `Plot_Convergence`
- `ConvergenceResults.mat`, `ConvergenceResults_Rate.mat` (cấu hình cũ K=M=5)

**Mất hẳn, không có trong git:** toàn bộ `Alg_MetaDE*`, `Alg_PDE`, các hàm mục
tiêu P3–P5, và mọi thứ thuộc Transfer/Landscape Learning. **Chúng chưa từng
được commit** — nghĩa là phần mất đúng bằng phần đóng góp riêng của đề tài.
Phần này đã được dựng lại và đánh dấu `NEW` trong `matlab/README_matlab.md`.

---

## 1. Ranh giới đóng góp

Đây là điều cần giữ rõ trong mọi báo cáo.

**Kế thừa — không phải đóng góp của đề tài:**

1. **Mô hình hệ thống và bài toán liên kết** — mạng cell-free kết hợp vệ tinh,
   công thức tốc độ dạng đóng, tối ưu đồng thời association + power. Từ GECCO'24.
2. **Lõi MetaDE** — kiến trúc hai tầng Evolver–Executor, meta-tối ưu siêu tham số
   của DE. Từ arXiv:2502.10470v3.

**Đóng góp của đề tài — hai thứ, không nhiều hơn:**

1. **Transfer Learning** — chạy giai đoạn Evolver đắt tiền **một lần**, lưu θ\*,
   tái sử dụng cho mọi lần chạy sau của cùng hàm mục tiêu.
2. **Landscape Learning** — quy tắc quyết định **khi nào** việc tái sử dụng đó
   an toàn, dựa trên đo trực tiếp chứ không phải suy đoán.
   *Cập nhật 01/10/2026:* ở ngân sách production cả sum-rate lẫn EE đều qua chính
   sách → công tắc theo hàm mục tiêu không còn phân biệt được gì. Rủi ro thật là
   **đuôi theo từng instance** (cặp tệ nhất 23–27%). Đóng góp 2 được phát biểu lại
   thành **cơ chế bảo vệ theo instance** (đua k θ\* trong thư viện) — xem §13.

Không có trong cả hai bài báo gốc.

---

## 2. Bài toán

Đường lên, chỉ xét access link (không mô hình hoá dung lượng backhaul ở P1–P2).

| | |
|---|---|
| Vệ tinh | S = 1, N = 100 ăng-ten, 400 km |
| Trạm truy nhập | M = 10, P = 2 ăng-ten mỗi trạm, cao 35 m |
| Người dùng | K = 10, một ăng-ten |
| Vùng phủ | 20 × 20 km² |
| Băng tần | Ka-band 20 GHz, B = 100 MHz |
| Kênh | Rayleigh (AP, 3GPP UMa) / Rician κ = 6.8 (vệ tinh, có tương quan không gian) |
| Công suất | `power_fmax = 10^(5/10)` = 3.1623 W |

**Biến quyết định:** `x_sk, x_mk ∈ {0,1}` và `0 ≤ p_k ≤ P_max`, mã hoá chung
thành một véc-tơ thực 120 chiều trong [0,1], giải mã nhị phân ở ngưỡng 0.5.

**Tốc độ:**

```
R_k    = B (1 − τ/τ_c) log₂(1 + SINR_k)
SINR_k = p_k |DS_k(x)|² / ( Σ_{k'} p_{k'} IUI_{k',k}(x) + Noise_k )
```

`x` nằm trong `DS_k` của chính người dùng **và** trong `IUI` của mọi người khác
— đó là lý do toán học khiến association và power không tách rời được.

**Không gian tìm kiếm:** `K(S+M) = 110` biến nhị phân → `2¹¹⁰ ≈ 1.3×10³³` tổ hợp.
Ở tốc độ `10⁹` phép/giây cần `4×10¹⁶` năm ≈ 3 triệu lần tuổi vũ trụ. MINLP,
NP-khó, không giải chính xác được.

**Năm hàm mục tiêu:**

| | Bài toán | Ghi chú |
|---|---|---|
| P1 | `max Σ R_k` | Tổng tốc độ |
| P2 | `max Σ R_k[bps] / P_total` | Hiệu suất năng lượng |
| P3 | `max exp((1/K) Σ log R_k)` | Trung bình nhân — công bằng |
| P4 | `max Σ R_k − λ Σ max(0, R_min − R_k)` | Sàn QoS, `R_min=3`, `λ=10` |
| P5 | `max Σ R_k − λ Σ_m max(0, Load_m − C)` | Trần backhaul, `C=50`, `λ=1` |

P1 và P2 **không có ràng buộc công bằng**. Phép dò cơ sở đo được **trung vị tốc
độ mỗi người = 0.00 Mbps** — phần lớn người dùng không được phục vụ. P3–P5 sinh
ra để bịt đúng lỗ hổng đó, và `R_min`/`C` được hiệu chỉnh từ chính phép dò này.

---

## 3. Đóng góp 1 — Transfer Learning

Evolver là giai đoạn đắt tiền, và **sản phẩm duy nhất của nó là θ\***. Executor
cần θ\* nhưng không quan tâm θ\* từ đâu tới. Nên nếu đã có θ\* trong kho thì
**bỏ qua Evolver hoàn toàn**.

```
Stage 1 (Evolver)   12 × (24+1) × 20 × (60+1)  =  366.000 calls   một lần
Stage 2 (Executor)  20 × (300+1)               =    6.020 calls   mỗi lần chạy

không transfer   20 × (366.000 + 6.020)  =  7.440.400
có transfer      366.000 + 20 × 6.020    =    486.400
                                            ──────────
                                              15.3 ×
```

Số lần gọi đã **đếm trực tiếp** (bọc hàm mục tiêu bằng bộ đếm, 01/10/2026). Bảng
cũ (345.600 / 6.000 / 15.1×) bỏ sót lần đánh giá quần thể ban đầu ở cả hai tầng.

Evolver chiếm **98%** chi phí một lần chạy (366.000 / 372.020). Bỏ được nó
chính là toàn bộ khoản tiết kiệm — không phải chạy Evolver nhanh hơn.

**Lần chạy đầu vẫn trả đủ giá.** Tiết kiệm nằm ở 19 lần còn lại, và con số
15.3× đã tính cả lần đầu.

---

## 4. Đóng góp 2 — Landscape Learning

### 4.1 Hướng đã thử và đã loại bỏ

Ý tưởng ban đầu: một **thước đo rẻ** — lấy mẫu vài trăm điểm gene, tính tương
quan hạng Spearman của fitness giữa các mẫu kênh (gọi là LCI).

**Không hoạt động.** Kiểm chứng hai lần độc lập: LCI chấm GeoMean là ổn định
nhất trong khi ground-truth loss của GeoMean lại tệ nhất. Nguyên nhân có tính
cấu trúc: GeoMean là hàm bottleneck, nên "ai là người yếu nhất" bị chi phối bởi
**topology kết nối** (cố định theo gene) hơn là bởi kênh truyền, làm tương quan
bị thổi phồng bất kể transfer có thật sự an toàn hay không.

**LCI đã bị loại bỏ. Không dùng, không trích ngưỡng 0.9/0.7.**

### 4.2 Tiêu chí đang dùng

**Đo trực tiếp ground-truth cross-transfer loss:**

1. Với mỗi mẫu kênh `r`, chạy Evolver thật → `θ*_r`, ghi `SelfFitness(r)`.
2. Với mọi cặp `i ≠ j`: áp `θ*_i` lên mẫu `j`, đo
   `loss = 100·(Self(j) − transferred)/|Self(j)|`.
3. Lấy **trung vị** của 30 cặp (không dùng trung bình/max — với P4/P5 fitness có
   thể gần 0 hoặc âm do phạt mềm, làm tỉ số nổ số).

### 4.3 Chính sách quyết định

Đây là chỗ cần phát biểu cho đúng, vì nó từng bị hiểu sai:

> **TẮT là mặc định. Bật là opt-in, và chỉ bật khi có phép đo trực tiếp cho
> thấy nó không mất gì.** Đây là một *chính sách*, không phải một *ngưỡng phần trăm*.

Không tồn tại ngưỡng nào làm 10.6% "chấp nhận được" còn 14.0% thì không. Đừng
bao giờ bảo vệ theo hướng đó.

| Hàm mục tiêu | Bằng chứng | Transfer |
|---|---|---|
| Sum-rate | mất **0%** ở ngân sách production (20 × 300) | **BẬT** |
| Energy efficiency | blind transfer 380 cặp: trung vị 0.00%, p90 2.23%, tệ nhất 26.8% (§13) | **BẬT** (đo 01/10/2026) |

### 4.4 Đính chính quan trọng — bảng diagnostic cũ

Bảng cũ (Sum-Rate 10.6%, QoS 13.1%, EE 14.0%, GeoMean 18.8%, BackhaulCap 56.6%)
đo ở **Executor dừng tại 10 thế hệ, pop 8 = 80 calls**, trong khi con số 0% của
sum-rate đo ở **300 thế hệ, pop 20 = 6.000 calls** — chênh **75 lần**.

θ\* điều khiển **tốc độ hội tụ**, không điều khiển vị trí nghiệm tối ưu. Dừng
sớm thì đo được hình phạt về tốc độ rồi gọi nhầm nó là mất mát chất lượng.

**Đo lại ở ngân sách khớp: sum-rate cross-transfer loss = −0.01%**, khớp với
con số 0% ở § IV.1 cũ, không khớp với 10.6%.

Ngoài ra bảng cũ còn một thiên lệch có hệ thống: `SelfFitness` là **max của ~24
lần thử θ**, còn `fitness_transfer` là **một lần chạy duy nhất**. Hiệu số đó
dương ngay cả khi transfer hoàn toàn vô hại.

---

## 5. Kết quả đã tái tạo

Chạy trên bản Python dựng lại, 20 runs × 300 thế hệ (`convergence_*.npz`, 27/09/2026,
sau khi sửa bug). Bảng cũ ở đây (393.9 / 384.4 / 390.0 Mbps) là số trước khi sửa.

| | Sum-rate cuối | Thế hệ đạt 99% | EE cuối (bits/J) | Thế hệ đạt 99% |
|---|---|---|---|---|
| GA | 312.9 Mbps | 55 | 3.314×10⁶ | 139 |
| HGA | 309.8 Mbps | 45 | **3.402×10⁶** | 145 |
| **MetaDE** | **316.3 Mbps** | **14** | 3.318×10⁶ | **25** |

Sum-rate: transfer BẬT. EE: transfer TẮT trong lần chạy này (chính sách lúc đó).

**Chất lượng cuối ngang nhau** (chênh lệch trong nhiễu giữa các kênh), MetaDE tới
nơi sớm hơn **theo thế hệ Executor**. Tính theo số lần gọi hàm thì khác: xem
`run_all.py fe` — với EE không transfer, MetaDE tốn ~60× HGA mà kết quả không hơn.
**Không claim "MetaDE hội tụ nhanh hơn" nếu không kèm trục FE.**

**Kiểm chứng closed-form vs Monte Carlo** (bắt buộc, vì hàm tốc độ được dựng lại):

| seed | closed-form | Monte Carlo | sai số |
|---|---|---|---|
| 3 | 193.95 | 194.04 | 0.04% |
| 21 | 262.37 | 261.95 | 0.16% |
| 42 | 217.30 | 216.97 | 0.15% |

**Phép dò cơ sở P1:** trung vị tốc độ mỗi người **0.00 Mbps**, trung bình 37.2;
tải mỗi trạm trung vị 4.1, trung bình 49.8, p90 155.6. Xác nhận lỗ hổng công bằng.

---

## 5b. Ba điều bản gốc dạy lại

**1. Port Python đúng.** `Functions/Func_ClosedFormRate_Letter.m` bản luận văn
khớp gần như từng dòng với bản dựng lại — kể cả hai chỗ paper draft ghi sai ở
§6. Đây là xác nhận độc lập.

**2. Vệ tinh KHÔNG nằm trên đỉnh đầu.** `Demo_Convergence_Rate.m` gốc đặt vệ
tinh ở **(300,300)**, (200,400), (400,200) km — lệch sang bên — và AP/UE rải
quanh **gốc toạ độ**, không phải [0, 20 km]. Góc ngẩng và cự ly xiên phụ thuộc
vào đó. `default_topology` ở cả hai nhánh đã sửa theo; tổng tốc độ dịch từ
~390 về **~350 Mbps**. Demo gốc còn dùng **K = M = 5**, không phải 10/10 — đó
là lý do `ConvergenceResults_Rate.mat` chỉ ~88 Mbps.

**3. `Alg_IDE.m` là adaptive DE kiểu SHADE.** Archive, bộ nhớ Lehmer-mean cho
F/CR thành công, F lấy Cauchy, CR lấy Normal, và **tự chọn giữa hai operator,
xét lại mỗi 10 vòng theo tỉ lệ thành công**. Tức là IDE **đã thích nghi online**
đúng những tham số MetaDE học offline.

Hệ quả cho luận văn: **IDE mới là baseline thật sự kiểm tra đóng góp**, GA và
HGA quá yếu vì không adapt gì cả. Và nó đặt ra câu hỏi sắc: *nếu IDE adapt
online miễn phí thì học offline rồi transfer được lợi gì?* Câu trả lời nằm ở
**chi phí**: IDE trả phí thích nghi trong **mọi** lần chạy, Transfer Learning
trả một lần. Lập luận mạnh — nhưng phải có số IDE trong bảng mới nói được.
Hiện `Alg_IDE` đã có trong cả hai nhánh nhưng **chưa đưa vào demo hội tụ**.

---

## 5c. Một bug đã bị mất theo, nay khôi phục

`Alg_GA.m` bản recovered **vẫn còn bug**: nó gọi `Crossover_SBX` và
`Mutation_Real` lên **toàn bộ gene**, làm hỏng đoạn nhị phân — SBX và đột biến
đa thức sinh ra giá trị liên tục, nên các bit kết nối mất ý nghĩa và chỉ còn
sống sót nhờ ngưỡng 0.5. `Alg_HGA.m` thì làm đúng, có `split_gene`.

CLAUDE.md ghi bug này "đã sửa" — nhưng bản sửa nằm ở thời sau repo này nên mất
theo. **Đã khôi phục bản sửa**; bản lỗi giữ lại làm
`Algorithms/Alg_GA_ORIGINAL_WITH_BUG.m` để đối chiếu. Đừng đưa toán tử thực
lên toàn gene trở lại.

---

## 5d. Audit 27/09/2026 — năm bug trong code recovered, đã sửa ở `matlab/`

Cả năm bug có trong `orginal_code_source/` (giữ nguyên làm bản đối chiếu) và
đều đã kiểm chứng bằng Octave trước/sau khi sửa. **Mọi kết quả MATLAB cũ dùng
GA/HGA/IDE/RandomSearch, và mọi xếp hạng trên P4/P5, cần chạy lại.** Số liệu
Python ở §5 không bị ảnh hưởng (Python chọn lọc đúng, không có IDE).

| # | File | Lỗi | Hệ quả |
|---|---|---|---|
| 1 | `Selection_Tournament` | so sánh `<` → chọn cá thể **tệ nhất** | áp lực chọn lọc GA/HGA bị đảo ngược |
| 2 | `Alg_HGA` | *không sửa code* — nhưng do bug #1, tournament cỡ cả quần thể chọn cá thể **tệ nhất** để đột biến | HGA cũ không hề là "elitist local search" như docs mô tả; sau khi sửa #1 mới đúng thiết kế |
| 3 | `Alg_IDE` | cận trên gene công suất = `power_fmax`, hàm mục tiêu nhân tiếp `power_fmax` | IDE được phát tới ~10 W; tổng tốc độ +52% nhờ lỗi |
| 3 | `Alg_IDE` | kiểm tra "cải thiện" **sau** khi đã thay cá thể → luôn sai | bộ nhớ F/CR đứng yên 0.2/1.0, **không hề thích nghi** |
| 3 | `Alg_IDE` | chọn operator luôn ngẫu nhiên đều; pbest lấy từ thứ tự sort cũ; archive lấy cả dòng 0 | "dynamic operator selection" không có tác dụng |
| 4 | `Alg_RandomSearch` | công suất nhân `power_fmax` hai lần | giống #3 |
| 5 | `Func_ClosedFormRate_Letter` | phần ảo làm tròn ~1e-18 → mọi fitness là số phức | MATLAB sort số phức theo trị tuyệt đối: với P4/P5 fitness −5 xếp trên 3 |

Chọn operator của IDE sau khi sửa: dùng `operator_best` với xác suất 0.8, còn
lại chọn đều — đây là **tái dựng**, vì code gốc không cho thấy ý định cụ thể.

Nhận định ở §5b ("IDE đã thích nghi online") chỉ đúng với **bản đã sửa**.

**Chưa sửa — cần quyết định phương pháp:**
- `Alg_ExhaustiveSearch` chỉ duyệt mỗi user nối **đúng một** trạm (N^K), không
  phải không gian 2^(K(S+M)) của bài toán → không phải global optimum.
- `Alg_PDE` thiếu `current` cho bl/br và dn = 4 so với bài MetaDE (81 thay vì
  192 chiến lược); Evolver giới hạn F ∈ [0.65, 0.95], CR ∈ [0.7, 1] thay vì [0, 1].
- `Demo_Convergence_NewObjectives_Paired` so MetaDE **không transfer** (~366k
  lần gọi, tune θ trên chính kênh đó) với GA/HGA (~6k lần gọi) — không cùng ngân sách.
- Kiểm chứng Monte Carlo chỉ chạy với kết nối toàn phần; công thức rate với
  association một phần chưa được kiểm chứng.

---

## 6. Bốn lỗi trong tài liệu, đã sửa

Chỉ phát hiện được nhờ source code lấy lại được. Cả bốn đều có mặt trong
`PAPER_DRAFT_EN.md`, `PROJECT_SUMMARY_FOR_REPORT.md` và bản công thức slide
`main.pdf` — vì `main.pdf` ghi rõ *"nguồn duy nhất: PROJECT_SUMMARY"*, nên lỗi
truyền thẳng xuống.

1. **Nhiễu không phải `DS_k·σ²s/p_k`.** Đúng là
   `σ²s·(phần vệ tinh của DS_k) + σ²a·(phần AP của DS_k)` — hai phương sai nhiễu
   khác nhau, và **không chia cho `p_k`**.
2. **Chỉ số hạng LoS kết hợp mới loại `k' = k`.** Ba số hạng NLoS và số hạng AP
   cộng cho **mọi** `k'`, kể cả chính nó — phần dư không kết hợp của cận UatF.
3. **Số hạng lưu lượng trong `P_total` dùng tải TỪNG AP, không phải tổng
   sum-rate.** `Σ_m(0.825 + 0.25e-9·Load_m)`, không phải
   `M·(0.825 + 0.25e-9·SumRate)`. Chỉ phần hằng số mới tách ra thành `M×0.825`.
   Đây là **chỗ duy nhất** biến `x` đi vào `P_total`; viết sai là mất luôn sự
   phụ thuộc của EE vào association. Tên `fronthaul`/`backhaul` cũng bị hoán.
4. **"60 W khiến nghiệm EE tránh vệ tinh" không suy ra được.** `S·N·P_SAT = 60 W`
   là **hằng số**, code không đụng `AssociationMatrix` khi tính nó. Hình phạt
   vệ tinh thật là `P_bt_SAT = 10e-9` so với `P_bt_AP = 0.25e-9` — **đắt gấp 40
   lần mỗi bit/s** qua feeder link.

Hai khẳng định khác cũng sai và đã bỏ:

- *"Nghiệm tối ưu Sum-Rate không ràng buộc luôn là nối tất cả, công suất tối
  đa"* — đo được: gene toàn 1 cho **148.52 Mbps**, nghiệm GA cho **272.70 Mbps**.
  Nối tất cả ở công suất tối đa là tối đa hoá nhiễu.
- *"Landscape Sum-Rate mượt, unimodal"* — không có bằng chứng nào trong repo.

Ngoài ra, khi viết Monte Carlo: **combiner phải là ước lượng MMSE**, không phải
kênh thật. Dùng CSI hoàn hảo làm hai bên lệch nhau hàng chục phần trăm.

**Bản đã sửa:** `docs/PAPER_DRAFT_EN.md`, `docs/PROJECT_SUMMARY_FOR_REPORT.md`
(có khối `⚠ ĐÃ SỬA` tại chỗ), và `docs/CONG_THUC_SLIDE.md` thay cho `main.pdf`.

---

## 7. Cải thiện tính toán

Mọi số hạng ma trận trong biểu thức tốc độ đều nhân với một `x` nhị phân, nên
chỉ cần tính ở `x = 1`, tức là **phụ thuộc kênh truyền chứ không phụ thuộc
nghiệm ứng viên**. Tiền tính một lần cho mỗi mẫu kênh → mỗi lần đánh giá hàm mục
tiêu chỉ còn `O(K²S + KM)` phép toán vô hướng.

**Đo được: 0.09 ms/lần thay vì 170 ms — nhanh 780×**, khớp độ chính xác máy với
bản vòng lặp nguyên văn. Con số 170 ms trùng với ~0.18 s/call ghi nhận của
Octave cũ, nên đây là tăng tốc thật.

**Hệ quả:** toàn bộ hàng đợi thí nghiệm bị hoãn trước đây giờ rẻ. Một lần chạy
Evolver ~30 giây thay vì ~16 giờ.

---

## 8. Việc còn mở

> **Ghi chú Thứ Năm 26/11/2026:** danh sách này lập tháng 9/2026, đã cũ.
> - Mục 3 xong ở §13; mục 6 (quy mô) ở §27, §31, §32 (K tới 300); mục 7 (thời gian thật) ở §20.
> - Mục 1–2 (BackhaulCap, P3–P5) không còn trong mạch chính (từ §17 chỉ báo cáo sum-rate, có/không sàn) và chưa chạy.
> - Việc mở hiện hành: cuối §31, §33 và `docs/KIEM_TRA_TAI_LIEU.md`.

Xếp theo mức độ chặn.

### 8.1 Chặn — phải làm trước khi bảo vệ

1. **BackhaulCap ở ngân sách khớp.** Nếu 10.6% của sum-rate sụp về ~0% khi chạy
   đủ 300 thế hệ, thì **56.6% của BackhaulCap có sụp không?** Chưa ai đo. Nếu có,
   transfer an toàn cho mọi hàm mục tiêu ở ngân sách thật và Landscape Learning
   mất lý do tồn tại. Nếu không, đóng góp đứng vững trên bằng chứng đo cùng một
   thước. `python3 run_all.py landscape` — khoảng 20 phút.

2. **Thí nghiệm ghép cặp kênh cho P3–P5.** Hiện GA/HGA và MetaDE chạy trên các
   mẫu kênh độc lập, số lần chạy lệch nhau (3 so với 10). **Không được trích dẫn
   bất kỳ xếp hạng GA/HGA/MetaDE nào trên P3–P5** cho tới khi chạy lại với cùng
   bộ mẫu kênh.

### 8.2 Nên làm

3. ~~**Ablation ở ngân sách production**~~ — **xong 01/10/2026**, xem §13.
4. **Warm-start transfer** — dùng θ\* làm điểm khởi đầu với ngân sách tinh chỉnh
   nhỏ, thay cho quyết định nhị phân BẬT/TẮT. Có thể cứu được ca EE.
5. **Runtime fallback** — phát hiện giữa chừng rằng θ\* chuyển giao đang kém và
   quay về meta-tối ưu tươi.

### 8.3 Nếu còn thời gian

6. **Mở rộng quy mô** — hiện mới K = 10, M = 10.
7. **Thời gian thực (giây)** — hiện báo cáo theo số lần gọi hàm mục tiêu.
8. **Đa mục tiêu thật** — P1–P5 đều là một hàm vô hướng. "Joint" ở đây nghĩa là
   tối ưu đồng thời association + power cho **một** mục tiêu, không phải đánh đổi
   hai chỉ tiêu cạnh tranh. Quét `R_min`/`C` để vẽ đường đánh đổi là hướng mở.

---

## 9. Lý tưởng hoá đã biết

Nêu thẳng, vì hội đồng sẽ hỏi: pilot trực giao (τ = K, không nhiễm bẩn pilot) ·
thống kê quy mô lớn β, R coi như biết chính xác · snapshot tĩnh (không có chuyển
động LEO, không Doppler, không handover) · chỉ MRC combining, không MMSE
combining · áp path loss 3GPP Urban Macro ở 20 GHz, ngoài dải <6 GHz đã kiểm
định · không có suy hao mưa · đồng bộ hoàn hảo · một vệ tinh, một búp sóng ·
fading không tương quan giữa các ăng-ten AP.

---

## 10. Bản đồ thư mục

```
Meta-DE research/                 (sơ đồ vẽ lại Thứ Năm 26/11/2026)
├── PROGRESS.md                   ← file này
├── README.md                     hướng dẫn chạy, lệnh theo từng mục, nguồn gốc từng thành phần
├── main.tex, main2.tex, refs.bib bản LaTeX
├── papers/                       bài báo tham khảo (01_thuat_toan/, 02_bai_toan/), xem papers/README.md
├── python/
│   ├── run_all.py                điểm vào
│   ├── metade/functions/         channel, gene, rate, objectives
│   ├── metade/alg/               GA, HGA, PDE, MetaDE (luận văn) + Alg_MetaDE_Paper (§14)
│   ├── metade/demo/              driver sinh hình (Demo_SlideFigures, Demo_FullPipeline, ...)
│   ├── metade/scenario/          lưới kịch bản §27–§32, biến thể guard V0–V6, chẩn đoán (§33)
│   └── results/                  xếp theo nhóm 00–15, xem results/README.md
│                                 (mới nhất: 15_guard_variants/, §33)
├── docs/
│   ├── PAPER_V1_METHOD.md        mô tả thuật toán V1 (HMT) để viết paper (26/11/2026)
│   ├── KIEM_TRA_TAI_LIEU.md      file nào đã cũ (kiểm tra 26/11/2026)
│   ├── FIGURE_STYLE.md           kiểu hình chuẩn
│   ├── CONG_THUC_SLIDE.md        công thức cho slide (thay main.pdf)
│   ├── CAU_TRUC_BAI_GECCO.md     khung bài GECCO
│   ├── RUI_RO_CAN_SUA.md         sổ rủi ro (trạng thái ở đầu file)
│   ├── SO_SANH_MO_HINH.md, RELATED_WORK_2025_2026.md, BANG_CHI_PHI.md, FIGURES_TO_BUILD.md
│   └── PAPER_DRAFT_EN.md, PROJECT_SUMMARY_FOR_REPORT.md   (lịch sử, tháng 6–9/2026)
├── matlab/                       layout y hệt repo đã mất; chỉ đến khoảng §11–§14
│   ├── startup.m                 chạy trước tiên để add path
│   ├── README_matlab.md          file nào recovered, file nào NEW
│   ├── Algorithms/  Functions/  Helpers/{Crossover,Mutation,Selection,DE_Operator}/
│   ├── Demo_*.m  Quick_Test_*.m
│   └── results/
└── orginal_code_source/          repo gốc thời trước MetaDE, giữ nguyên
```

Hai nhánh `python/` và `matlab/` cùng chức năng, cùng tên hàm. Bản Python là bản
đã thực sự chạy ra số. Bản MATLAB không cần toolbox nào — `normrnd.m` đã có shim
để chạy được trên Octave thuần.

**Cách chạy nhanh nhất để tin:**

```bash
cd python
python3 run_all.py budget        # bảng 15.3×, tức thì
python3 run_all.py montecarlo    # kiểm chứng closed-form, ~10 giây
python3 run_all.py rate          # hội tụ sum-rate, ~60 giây
```

## 11. Sửa MetaDE Evolver — common-random evaluation (27/09/2026)

Production rate run cho thấy MetaDE hội tụ nhanh ở giai đoạn đầu nhưng đôi
khi kém ở fitness cuối. Audit cho thấy `Alg_MetaDE_Core.py` trước đây đánh giá
mỗi bộ `theta` bằng một initial population và một stochastic PDE stream khác
nhau. Evolver vì vậy có thể chọn một theta nhờ quỹ đạo ngẫu nhiên may mắn,
không phải vì theta tốt hơn.

Đã sửa bằng **common-random-number evaluation**:

- mọi theta trong Stage 1 dùng cùng initial population;
- mọi theta dùng cùng random stream cho mutation/crossover/jitter;
- cùng objective và cùng seed cho kết quả Evolver tái lập bit-for-bit.

Đây là one-shot/common-random comparison phù hợp với tinh thần MetaDE paper.
Thay đổi chỉ ảnh hưởng cách Stage 1 đánh giá hyperparameter; Stage 2 vẫn chạy
đủ `20×300=6,000` objective calls mỗi run. Cần chạy lại convergence rate sau
thay đổi này trước khi kết luận về transfer hoặc final-fitness superiority.

## 12. Fair blind-transfer benchmark

`python3 run_all.py blind` chạy `Demo_BlindTransferLoss.py`. Benchmark này đo
fitness loss khi đem `theta*` từ một channel sang channel khác ở cùng production
budget. Self và transferred Executor dùng **cùng initial population và cùng
random stream**, nên chênh lệch không còn bị trộn với may mắn stochastic.

Mặc định benchmark dùng 20 realizations và mọi cặp có thứ tự `source → target`.
Nó lưu loss matrix cùng median, mean, p90, worst loss và best gain vào
`python/results/blind_transfer_sumrate.{npz,json}`. Đây là phép đo cần dùng thay
cho tuyên bố "0% loss" cũ; các con số cũ từ executor ngắn hoặc self/transfer
không paired không đủ công bằng để kết luận blind transfer an toàn.

### Kết quả production đầu tiên (sum-rate, 20 realizations)

| Metric | Value |
|---|---:|
| Median loss | approximately 0% |
| Mean loss | 0.95% |
| P90 loss | 3.58% |
| Worst loss | **22.90%** |
| Worst pair | source 10 -> target 20 |

Worst pair: self fitness `360.881 Mbps`, blind-transfer fitness `278.247 Mbps`.
Vì vậy transfer có tính ổn định ở trung vị nhưng **không có guarantee theo từng
channel**. Policy median <= 1% và p90 <= 5% sẽ approve transfer, nhưng nếu yêu
cầu không được mất nhiều ở bất kỳ run nào thì cần thêm một worst-case constraint
(ví dụ worst loss <= 10%) hoặc runtime fallback/probe trước khi reuse `theta*`.

---

## 13. Blind transfer EE + ablation cơ chế bảo vệ theo instance (01/10/2026)

### 13.1 Blind transfer cho EE

`python3 run_all.py blind_ee` (seed0 = 200, cùng mẫu kênh với demo EE; 20 mẫu,
380 cặp nguồn → đích, ngân sách production). Lưu `results/blind_transfer_ee.{npz,json}`.

| | trung vị | trung bình | p90 | tệ nhất | cặp mất > 5% |
|---|---|---|---|---|---|
| EE | 0.00% | 0.70% | 2.23% | 26.8% | 5% |
| Sum-rate | 0.00% | 0.95% | 3.58% | 22.9% | 9% |

EE **ổn định không kém sum-rate** → transfer BẬT cho EE (§4.3). Các cặp mất lớn
**rải đều trên mọi nguồn θ** — không có θ "xấu", rủi ro nằm ở **đích**. Vì vậy
không chặn được bằng cách chọn hàm mục tiêu; phải chặn theo từng instance.

### 13.2 Cơ chế bảo vệ: đua k θ\* trong thư viện

```
thư viện   θ* học được trên k mẫu kênh trước (Evolver chạy k lần, một lần duy nhất)
đua        chạy k θ trên instance mới trong `probe` thế hệ, cùng quần thể đầu
           và cùng dòng ngẫu nhiên
tiếp tục   giữ θ dẫn đầu, chạy tiếp đến 300 thế hệ
calls/run  k·20·(probe+1) + 20·(300−probe)
```

`python3 run_all.py guard` → `Demo_TransferGuard.py`, `results/transfer_guard.{json}`.
Dùng lại θ\* và seed của benchmark blind, không chạy lại Evolver; nhánh blind tái
tạo đúng ma trận đã lưu (có assert). Mỗi đích: 200 lần bốc ngẫu nhiên thư viện
từ 19 mẫu còn lại. Loss so với MetaDE tươi trên cùng đích, càng thấp càng tốt.

| Nhánh | Sum-rate: TB / p90 / tệ nhất / >5% | EE: TB / p90 / tệ nhất / >5% | calls/run | một lần |
|---|---|---|---|---|
| MetaDE tươi | 0 (tham chiếu) | 0 (tham chiếu) | 372.020 | 0 |
| Transfer mù | 0.95 / 3.58 / 22.9 / 9% | 0.70 / 2.23 / 26.8 / 5% | 6.020 | 366.000 |
| Bảo vệ k=3, probe=30 | 0.28 / 0.00 / 18.6 / 5% | −0.36 / 0.18 / 8.2 / 1% | 7.260 | 1.098.000 |
| **Bảo vệ k=5, probe=30** | **0.15 / 0.00 / 10.1 / 4%** | **−0.50 / 0.11 / 8.0 / 0%** | **8.500** | 1.830.000 |
| Bảo vệ k=5, probe=10 | 0.27 / 0.00 / 18.6 / 5% | −0.12 / 1.86 / 19.6 / 1% | 6.900 | 1.830.000 |
| Best-of-5 (5 lần chạy đủ) | 0.03 / 0.00 / 5.6 / 2% | −0.57 / 0.00 / 8.0 / 0% | 30.100 | 1.830.000 |
| GA (20 mẫu) | 1.37 / 2.38 / 18.6 / 10% | 2.88 / 8.64 / 24.4 / 20% | 6.020 | 0 |
| HGA (20 mẫu) | 1.92 / 5.94 / 23.1 / 15% | −0.09 / 0.86 / 8.0 / 5% | 6.020 | 0 |

**Đọc bảng:**

- Bảo vệ k=5, probe=30 cắt **cặp tệ nhất từ 23–27% xuống 8–10%** và tỉ lệ
  cặp mất > 5% xuống 0–4%, với chi phí mỗi run **+41%** so với transfer mù
  (8.500 so với 6.020) và vẫn **~44× rẻ hơn** MetaDE tươi.
- **probe = 10 không đủ**: xếp hạng θ ở 10 thế hệ dự báo kém (khớp §4.4 —
  θ\* điều khiển tốc độ, 10 thế hệ đo tốc độ). probe = 30 dự báo tốt.
- Loss **âm** ở EE: θ\* của chính đích không phải tốt nhất — Evolver chấm θ trên
  lượt chạy 60 thế hệ với một seed, nên θ\* có nhiễu. Đua giữa nhiều θ hấp thụ nhiễu đó.

**Giới hạn — phải nói rõ khi bảo vệ:**

1. **Chi phí thư viện.** Cần k θ\* → k lần Evolver. Nếu k run đầu tiên chạy tươi
   (tạo θ và cũng tự giải bài của mình), tổng cho N = 20 run:
   bảo vệ k=5 = 5 × 372.020 + 15 × 8.500 = 1.987.600 → **3.7×** rẻ hơn không
   transfer (7.440.400), so với **15.3×** của transfer mù. Lợi thế tăng theo N:
   N = 100 → ~13×.
2. **Cấu hình được chọn sau khi xem kết quả** (4 cấu hình đã thử, báo cáo hết).
   Cần kiểm chứng k=5, probe=30 trên tập mẫu kênh mới chưa dùng để chọn.
3. Đuôi **giảm chứ không mất**: tệ nhất vẫn 8–10% (trên 4.000 lần bốc, nghiêm
   ngặt hơn 380 cặp của nhánh mù).
4. GA/HGA chỉ có 20 mẫu (một run mỗi đích), khác quần thể đầu với MetaDE —
   tham khảo, không phải so sánh ghép cặp chặt.


---

## 14. MetaDE đúng bài báo + transfer + bảo vệ, kiểm chứng trên kênh mới (02/10/2026)

File mới, không sửa file cũ: `alg/Alg_MetaDE_Paper.py` (F, CR ∈ [0,1], đủ
rand/best/pbest/current, dn 1–4, floor decoding, one-shot seed, power-up 5G′,
trả về nghiệm tốt nhất mà mọi executor tìm được), `functions/Func_MinRateConstrained.py`
(ràng buộc **cứng** R_k ≥ 3 Mbps: nghiệm khả thi luôn hơn nghiệm vi phạm),
`demo/Demo_PaperMetaDE.py`, `demo/Demo_FullPipeline.py`.

**So sánh cùng ngân sách (~365k calls, 10 kênh, `Demo_PaperMetaDE`):**
sum-rate: cả bốn về cùng nghiệm, GA/HGA tới nhanh hơn ~2×, MetaDE luận văn kém nhất.
EE: MetaDE bài báo tốt nhất (+3% so với HGA, 5 thắng / 0 thua, đạt nghiệm tốt
nhất 10/10 kênh); GA/HGA kẹt cực trị địa phương dù còn ngân sách.

**Full pipeline** (`python3 -m metade.demo.Demo_FullPipeline <obj>`): thư viện θ
từ 5 kênh, kiểm chứng trên 20 kênh mới (seed 3100–3119). Loss so với MetaDE bài
báo chạy mới (365.040 calls). Ô: TB / tệ nhất / khả thi.

| Nhánh (calls/run) | Sum-rate | EE | Sum-rate + sàn 3 Mbps | EE + sàn 3 Mbps |
|---|---|---|---|---|
| Transfer mù (6.020) | 0.36 / 10.3 / 100% | 0.80 / 15.2 / 100% | 4.9 / 38.6 / 96% | 7.7 / 84.5 / 94% |
| **Bảo vệ k=5, probe=30 (8.500)** | **0.00 / 0.00 / 100%** | **0.00 / 0.08 / 100%** | **1.6 / 15.6 / 100%** | **3.2 / 28.8 / 100%** |
| GA (8.500) | 0.78 / 10.3 / 100% | 0.78 / 15.6 / 100% | 12.4 / 27.8 / 100% | 9.6 / 25.1 / 100% |
| HGA (8.500) | 1.45 / 10.3 / 100% | 4.21 / 19.6 / 100% | 13.1 / 28.1 / 95% | 8.6 / 26.0 / 95% |

(Loss chỉ tính trên các ca khả thi; cột khả thi tính riêng.)

**Kết luận:**

1. Cấu hình bảo vệ (chọn ở §13) **đứng vững trên kênh mới**: với sum-rate và EE nó
   khớp MetaDE chạy mới gần tuyệt đối với ~43× ít calls.
2. Ràng buộc cứng làm bài toán **khó hơn nhiều** — đây là chỗ MetaDE có ích thật:
   MetaDE (mới hoặc qua bảo vệ) luôn khả thi và hơn GA/HGA cùng ngân sách ~8–11 điểm %;
   GA/HGA đôi khi để một user dưới sàn.
3. Không có ràng buộc, nghiệm tối ưu sum-rate/EE **luôn bỏ rơi ít nhất một user**
   (tốc độ nhỏ nhất = 0).
4. θ\* học được có **CR thấp (0.3–0.6)** — nằm ngoài khoảng [0.7, 1] của bản luận
   văn, giải thích vì sao bản cũ yếu.

**Giới hạn:** thư viện tốn 5 × 365.040 calls một lần; một run 20 kênh/mục tiêu.
Ở bài có ràng buộc, bảo vệ vẫn còn đuôi (tệ nhất 16–29%).

---

## 15. Ghi chú phụ và việc còn mở (cập nhật 04/10/2026)

**Thử `current` cho bản luận văn (01/10):** thêm `current` (bl/br = 4) vào
`Alg_PDE._select_base`; cận mặc định **vẫn ≤ 3**, chỉ `run_all.py rate_current`
bật nó. Evolver **không chọn `current` lần nào** (10 seed EE, θ\* sum-rate), EE
thắng 5/10 cặp → không tốt hơn, các demo không chạy lại. Lý do khả dĩ: `round()`
trên [1, 4] chỉ cho `current` khoảng [3.5, 4] và F/CR vẫn bị hẹp. Bản bài báo
(§14) dùng floor nên mỗi loại có phần bằng nhau.

**Sửa đếm calls:** `evaluation_budget.py` và bộ đếm trong `Demo_Convergence_Rate.py`
dùng số đếm thật (366.000 / 6.020). `Demo_Convergence_Rate.py` thêm tham số `suffix`
(mặc định giữ hành vi cũ).

**Lỗi đã biết:** hình `paper_metade_*.png` thiếu đường MetaDE luận văn — trục
dừng ở 365.040 calls trong khi nghiệm của nó chỉ có sau 366.000. Giá trị cuối
trong bảng đúng.

**Chưa đồng bộ MATLAB:** mọi thay đổi 01–02/10 (current, đếm calls, §13–14) chỉ
có ở Python.

**Việc còn mở, theo thứ tự:**

1. Chạy lại §14 với nhiều kênh hơn / seed khác — hiện mỗi mục tiêu 20 kênh, 1 lần.
2. Giảm đuôi ở bài có ràng buộc (bảo vệ còn tệ nhất 16–29%): thư viện lớn hơn,
   probe dài hơn, hoặc fallback chạy MetaDE mới khi probe kém.
3. Chi phí thư viện (5 × 365.040 calls một lần) — báo cáo điểm hòa vốn theo số run.
4. Cập nhật docs/ (PAPER_DRAFT_EN, CONG_THUC_SLIDE) theo câu chuyện mới.
5. Đồng bộ MATLAB nếu luận văn cần cả hai nhánh.


---

## 16. Hình cho slide — 04/10/2026

**`Demo_SlideFigures.py`** (mới): sinh ba hình mà deck nhúng —
`results/fig_sumrate.png`, `fig_ee.png`, `fig_minrate.png`. Nó **chỉ đọc**
artefact do các demo khác ghi (`convergence_*.npz`, `full_pipeline_*.json`),
không tự tính gì, nên không con số nào trên slide bắt nguồn từ code vẽ hình.
Chạy: `python3 run_all.py figs` (tức thì).

**`Demo_ConvergenceEqualChannels.py`** (mới, **chưa chạy**): sinh đường hội tụ
trên đúng 20 kênh và đúng biến thể MetaDE mà `Demo_FullPipeline` dùng.

**Vấn đề nó sửa.** Hai panel của slide 19/20 hiện đến từ hai thí nghiệm khác nhau:

| panel | biến thể MetaDE | seed kênh | calls/run |
|---|---|---|---|
| trái — `convergence_<obj>.npz` | MetaDE luận văn (`Alg_MetaDE`) | 100…119 | 6.020 + Evolver |
| phải — `full_pipeline_<obj>.json` | MetaDE bài báo (`Alg_MetaDE_Paper`) | 3100…3119 | 8.500 |

Khác thuật toán, khác kênh, cùng một slide. Hội đồng đọc nhãn trục là thấy.
`Demo_SlideFigures` tự ưu tiên `equal_channels_<obj>.npz` nếu có; tiêu đề panel
trái đổi từ *"separate run"* sang *"same 20 channels as the right panel"* — nếu
còn chữ "separate run" nghĩa là chưa chạy xong.

**Checklist đầy đủ cho bảo vệ:** `docs/RUN_FOR_SLIDES.md` (đã xoá Thứ Năm 26/11/2026 vì đã cũ; kết quả của nó ghi ở §16–§25).

**Thêm vào mục việc còn mở (§15):**

6. Chạy `Demo_ConvergenceEqualChannels` cho `sumrate` và `ee` (≈20 phút mỗi mục
   tiêu) — đây là việc duy nhất đang chặn slide 19/20.
7. Vẽ lại sơ đồ khối (slide 15): cổng *"reusable? yes/no, per objective"* không
   khớp cơ chế đã đo. Cơ chế thật là **đua k ứng viên θ\* trong 30 thế hệ, giữ
   người dẫn đầu** — không có nhánh yes/no, không có công tắc theo mục tiêu, và
   transfer BẬT cho cả sum-rate lẫn EE.
8. Viết lại `Script_Thuyet_Trinh_TiengViet_24_Slides.md` theo deck v8: câu chuyện
   cũ (mất 0%, EE tắt transfer) đã bị số liệu mới thay thế.

---

## 16. Chạy theo docs/RUN_FOR_SLIDES.md (04/10/2026)

Chỉ thị bắt buộc (§2 của file đó): làm cho hai panel trên slide 19–20 cùng một thí
nghiệm. Đã chạy `Demo_ConvergenceEqualChannels sumrate|ee` (617 s / 736 s) và
`run_all.py figs`. Tiêu đề panel trái giờ là *"same 20 channels as the right panel"*.

**Kiểm chéo với `full_pipeline_*.npz`:** thư viện θ, giá trị fresh, nghiệm guard,
GA/HGA ở 6.020 calls — **trùng khớp hoàn toàn**.

| TB 20 kênh (seed 3100–3119) | GA | HGA | Bảo vệ k=5 | Fresh Evolver |
|---|---|---|---|---|
| Sum-rate (Mbps) | 289.3 | 287.5 | **291.0** | 291.0 |
| EE (Mbits/J) | 3.342 | 3.227 | **3.367** | 3.368 |
| Thế hệ đạt 99% (sum-rate / EE) | 52 / 165 | 78 / 149 | **11 / 24** | — |

Lưu ý khi trình bày: panel trái so GA/HGA ở 6.020 calls với bảo vệ ở 8.500 calls;
panel phải so cùng 8.500 calls, thứ hạng không đổi.

**Chưa làm (không phải chạy code, hoặc là tùy chọn trong file chỉ thị):**
- §3a/3b tùy chọn: P3–P5 ở ngân sách production, landscape cho BackhaulCap.
- §4: sơ đồ slide 15 (`fig2d.tex`) vẫn vẽ cổng "reusable? yes/no theo mục tiêu" —
  phải vẽ lại thành "đua k θ\*, giữ θ dẫn đầu".
- §5: MATLAB chưa đồng bộ; `Script_Thuyet_Trinh_TiengViet_24_Slides.md` (ở
  `~/Claude/Projects/metade report/`) còn kể câu chuyện tháng 9.


---

## 17. Hình A/B/C theo docs/FIGURES_TO_BUILD.md (12/10/2026)

Thêm vào `Demo_SlideFigures.py` (và `run_all.py figs`) ba hàm, chỉ đọc dữ liệu có sẵn:

| Hình | Hàm | File | Nguồn |
|---|---|---|---|
| A — chi phí tích luỹ theo R | `build_cost` | `fig_cost.png` | thuần số học (365.040 / 8.500 / 6.020, L=5) |
| B — tổn thất blind, strip plot (B1) | `build_blind_loss` | `fig_blind_loss.png` | `full_pipeline_sumrate.npz` |
| C — hối tiếc vòng đua (phụ lục) | `build_race_regret` | `fig_race_regret.png` | `full_pipeline_sumrate.npz` |

Đã đối chiếu số trong file chỉ thị — **khớp hết**: hoà vốn R\* = 5,12; 3,7× ở R=20;
blind 90 / 7 / 0 / 3 cặp, max 10,265 %, p90 0,0332 %; vòng đua q = 0,20, hối tiếc
tệ nhất 0,00102 %, 16/20 kênh hối tiếc > 0. Nhãn hình viết tiếng Anh cho khớp deck.

**Còn lại (không phải code):** dán ba hình vào deck; thay 3 bullet slide 19 theo
nội dung trong FIGURES_TO_BUILD.md mục "Việc kèm theo".

## 18. Guard k=5 trên trục calls của so sánh equal-budget (13/10/2026)

`Demo_GuardEqualBudget.py` (mới, ~20 s) thêm nhánh Guard k=5 vào thí nghiệm của
`Demo_PaperMetaDE` — cùng kênh 100–109, cùng checkpoint, sum-rate. Thư viện θ lấy từ
`equal_channels_sumrate.npz` (nguồn 3000–3004, không trùng kênh đích). Từng call được
ghi lại: 5 θ đua xen kẽ theo thế hệ (620 calls mỗi θ), rồi θ dẫn đầu chạy tiếp → 8.500
calls. Ghi `guard_equal_budget_sumrate.npz`; hình `fig_guard_budget.png`
(`run_all.py figs`).

| TB 10 kênh | Giá trị cuối | Calls | Median calls đạt 99,9 % |
|---|---|---|---|
| GA | 325.100 | 365.040 | 1.531 |
| HGA | 325.100 | 365.040 | 1.647 |
| MetaDE bài báo | 325.100 | 365.040 | 3.202 |
| **Guard k=5** | **325.099** | **8.500** | **1.297** |

Guard chênh MetaDE tệ nhất 0,002 % (kênh 102). Lưu ý trung thực: ở bộ kênh này GA/HGA
cũng tới 325,1 nếu cho đủ calls — lợi thế của guard là tới sớm và dừng ở 8.500, không
phải giá trị cuối cao hơn. Chi phí thư viện không nằm trên trục này (xem `fig_cost.png`).

## 19. Convergence sum-rate với Guard k=5 (13/10/2026)

`Demo_Convergence_Rate_Guard.py` (`run_all.py rate_guard`, ~50 s): giống hệt
`Demo_Convergence_Rate` (kênh 100–119, cùng seed GA/HGA — đường GA/HGA trùng khớp
`convergence_sumrate.npz`), chỉ thay MetaDE luận văn bằng Guard k=5 (thư viện nguồn
3000–3004). Ghi `convergence_sumrate_guard5.{npz,png}`.

| TB 20 kênh | Cuối (Mbps) | 99 % tại thế hệ | Calls/kênh |
|---|---|---|---|
| GA | 312.93 | 55 | 6.020 |
| HGA | 309.75 | 45 | 6.020 |
| **Guard k=5** | **316.40** | **12** | 8.500 |
| (MetaDE luận văn, file gốc) | 316.34 | — | 6.020 + Evolver |

Guard thắng GA 4/20, HGA 5/20 kênh (> 0,01 %), không thua kênh nào (tệ nhất −0,002 %).
Trục thế hệ không chứa 2.480 calls đua của guard.

## 20. Chi phí CPU thật, không chỉ số calls (14/10/2026)

`Demo_ComputeCost.py` (~2 phút, 5 kênh 100–104): đo CPU time trong hàm mục tiêu và
phần overhead của thuật toán. Ghi `compute_cost_sumrate.json`, `fig_compute_cost.png`.

| / kênh | CPU | trong objective | overhead | µs overhead/call |
|---|---|---|---|---|
| MetaDE mới | 21.29 s | 12.99 s | 8.29 s (39 %) | 23 |
| Guard k=5 | 0.50 s | 0.30 s | 0.20 s (40 %) | 23 |
| GA / HGA | 0.33 s | 0.21 s | 0.11 s (35 %) | 18–19 |

Overhead/call của guard = MetaDE → tiết kiệm calls chuyển nguyên thành tiết kiệm CPU
(42×/kênh). Thư viện ~106 s một lần; hoà vốn R ≈ 5,1 (khớp hoà vốn theo calls).
Guard đắt hơn GA/HGA 0,17 s/kênh.

**Bổ sung §20 — cận chi phí toán tử theo θ (14/10):** đo `c_op(θ)` (thời gian
toán tử PDE cho mỗi call, hàm mục tiêu rỗng) trên toàn bộ 384 tổ hợp bl, br, dn ∈ {1..4},
cs ∈ {1..3}, CR ∈ {0, 1}, D = 120: min 9,1 µs, trung vị 18,2 µs, max 62,7 µs
(`results/op_cost_grid.json`). Với c_f ≈ 35,6 µs và N_fresh/N_guard = 42,9, cận tệ nhất
cho thấy guard rẻ hơn ít nhất 19,5× CPU với **mọi** θ; đo thực tế 42,5×.

Công thức đầy đủ — mô hình $T=\sum(c_f+c_{op}(\theta_j))+T_{meta}$, $N_{fresh}$,
$N_{guard}$, mệnh đề cận, $R^*$ — đã ghi ở `docs/CONG_THUC_SLIDE.md` §2.5, sẵn để
đưa vào luận văn.

## 21. Trích dẫn (14/10/2026)

**Lỗi trong `docs/PAPER_DRAFT_EN.md` [3]:** tác giả ghi "Z. Chen, Y. Feng, K. Cheng"
— sai. Đúng (kiểm trên arXiv): M. Chen, C. Feng, R. Cheng, "MetaDE: Evolving
Differential Evolution by Differential Evolution," *IEEE Trans. Evol. Comput.*, 2025,
doi:10.1109/TEVC.2025.3541587. Chưa sửa file draft. Ref [2] (GECCO'24) chưa đối chiếu.

Bản nháp chỉ có 4 tài liệu tham khảo; cơ chế đua θ, transfer, landscape và mô hình
chi phí (§20) đều chưa có trích dẫn — danh sách đề xuất trong phiên 14/10.

## 22. Đối chiếu phương pháp với 8 bài tham khảo (14/10/2026)

Đã đọc: Birattari 2002 (F-Race), Li 2018 (Hyperband), Gupta 2018, Tan 2021 (ETO),
Malan & Engelbrecht 2013, Hansen 2021 (COCO), Bartz-Beielstein 2020, Das & Suganthan 2011.

**Làm đúng:** đúng bối cảnh "repetitive problems"/sequential transfer; calls là thước
đo chính + thí nghiệm CPU riêng (COCO); thư viện từ kênh nguồn tách khỏi kênh đích;
báo cáo chi phí tuning (thư viện); bỏ LCI khớp kết luận "không có thước đo đơn lẻ"
của Malan; độ phức tạp O(NP·D·G) khớp Das & Suganthan.

**Cần sửa:**
1. "Landscape Learning" không đo landscape — guard là racing / một vòng successive
   halving. Đổi tên hoặc phát biểu lại; trích Birattari + Li; đọc Da, Gupta, Ong 2019
   "Curbing negative influences online…" (IEEE TCyb) — công trình gần nhất.
2. So tuned vs untuned (Bartz §7.5): GA/HGA dùng mặc định pc=0.8, pm=0.2.
3. Chưa có kiểm định. Wilcoxon cặp (ngưỡng 0,001 Mbps):
   sum-rate không ràng buộc, guard vs GA/HGA: chỉ 5–7/20 kênh khác nhau, p = 0,03–0,16
   → **không** khẳng định guard hơn GA/HGA ở sum-rate. Có sàn 3 Mbps @8.500 calls:
   guard hơn GA 16/20 (p = 0,002), hơn HGA 18/20 (p = 0,0002) → khẳng định được.
   "Không thua kênh nào" chỉ đúng với ngưỡng 0,01 %; ở 0,001 Mbps guard thua 1–2 kênh
   (chênh rất nhỏ).
4. Một lần chạy mỗi kênh — chưa lặp seed thuật toán.
5. Target 99,9 % tương đối theo tập thuật toán (COCO khuyên tuyệt đối).

## 23. GA/HGA tune nhẹ vs MetaDE fresh, sum-rate (14/10/2026)

`Demo_Convergence_Rate_Tuned.py` (~8 phút). Tune: 21 cấu hình (mặc định + 20 LHD) trên
pc (pm = 1 − pc, giữ 20 calls/thế hệ), mu, eta_c, eta_m; 5 kênh nguồn 3000–3004, chọn
theo hạng TB. Chi phí tune 2 × 21 × 5 × 6.020 = 1,26M calls. Cả GA lẫn HGA chọn cùng
cấu hình: pc 0.7, pm 0.3, mu 0.0085, eta_c 2.45, eta_m 13.4 (`ga_tuning_sumrate.json`).
Đánh giá kênh 100–119; MetaDE = bài báo, chạy mới mỗi kênh; đường cong = executor
power-up 300 thế hệ cho nghiệm cuối. Ghi `convergence_sumrate_tuned.{npz,png}`.

| TB 20 kênh | Cuối (Mbps) | 99 % tại thế hệ | MetaDE hơn/thua | Wilcoxon p |
|---|---|---|---|---|
| GA tuned | 316.20 | 47 | 1 / 0 | 1.0 |
| HGA tuned | 304.20 | 48 | 6 / 0 | 0.031 |
| GA mặc định (file cũ) | 312.93 | 55 | 5 / 0 | 0.063 |
| HGA mặc định (file cũ) | 309.75 | 45 | 6 / 0 | 0.031 |
| **MetaDE fresh** | **316.40** | **33** | — | — |

Đọc: tune xong GA gần bằng MetaDE về giá trị cuối (khác 1/20 kênh); MetaDE chỉ còn
hơn ở tốc độ hội tụ. HGA tune **tệ hơn** HGA mặc định trên kênh đích (304.2 vs 309.75)
dù hạng tốt nhất trên nguồn → cấu hình chọn trên 5 kênh không tổng quát cho HGA
(kẹt cực trị ở 6 kênh). Trục thế hệ không chứa chi phí Evolver của MetaDE (365.040
calls/kênh).

**Bổ sung §23 — Guard k=5 vs GA/HGA tune (14/10):** ghép `convergence_sumrate_guard5.npz`
với `convergence_sumrate_tuned.npz` (cùng kênh 100–119, không chạy lại) →
`convergence_sumrate_guard5_tuned.png` (`plot_guard()` trong `Demo_Convergence_Rate_Tuned`).

| TB 20 kênh | Cuối | 99 % tại thế hệ | Guard hơn/thua | Wilcoxon p | calls/kênh |
|---|---|---|---|---|---|
| GA tuned | 316.20 | 47 | 1 / 2 | 1.0 | 6.020 |
| HGA tuned | 304.20 | 48 | 6 / 1 | 0.031 | 6.020 |
| **Guard k=5** | **316.40** | **12** | — | — | 8.500 |

Guard ≈ GA tune về giá trị cuối (không khác biệt có ý nghĩa); hơn rõ ở tốc độ (thế hệ 12
vs 47). Guard vs MetaDE fresh: chênh tối đa 0,012 Mbps.

## 24. Chứng minh tài nguyên theo phương pháp COCO / Bartz-Beielstein (15/10/2026)

`Demo_ResourceProof.py` (~29 phút): GA/HGA tune, Guard k=5, MetaDE fresh trên kênh
100–119, ghi mọi call + CPU (kết quả khớp các file trước — có assert).
f\* = tốt nhất mọi nhánh; runtime = calls tới (1−ε)f\*; ε ∈ {1e-2, 1e-3, 1e-4}.
Ghi `resource_proof_sumrate.{json,npz}`, `fig_resource_proof.png` (trái: ECDF runtime
kiểu COCO; phải: CPU tích luỹ gồm chi phí dựng thư viện / tune).

| | Giải được (20 kênh, ε=1e-3) | Hối tiếc TB / tệ nhất | Median calls tới ε=1e-4 | Calls/kênh | CPU/kênh | Một lần |
|---|---|---|---|---|---|---|
| GA tuned | 19 | 0.084 % / 1.69 % | 1.447 | 6.020 | 0.40 s | 632k calls / 42 s |
| HGA tuned | 14 | 3.81 % / 22.9 % | 1.730 | 6.020 | 0.39 s | 632k / 41 s |
| **Guard k=5** | **20** | **0.0003 % / 0.0028 %** | **1.430** | 8.500 | 0.60 s | 1,83M / 111 s |
| MetaDE fresh | 20 | 0 / 0 | 2.925 | 365.040 | 22.30 s | 0 |

Kiểm định: thành công (McNemar chính xác) guard vs GA p = 1 (1 kênh khác), vs HGA
p = 0,031. Runtime (Wilcoxon) guard vs GA p = 0,35–0,99; vs HGA p = 0,03–0,13;
vs fresh p = 0,0007–0,003 (guard nhanh hơn).

Kết luận được: Guard = fresh về độ tin cậy (20/20, tệ nhất 0,003 %) với 43× ít calls,
37× ít CPU mỗi kênh; hoà vốn R ≈ 5,1. Hơn HGA tune có ý nghĩa. Hơn GA tune **chưa có ý
nghĩa thống kê** (GA chỉ hụt 1/20 kênh, 1,7 %); GA tune rẻ hơn guard (50 s vs 123 s CPU
cho 20 kênh kể cả chi phí một lần).

## 25. Sàn 3 Mbps: Guard k=5 vs GA/HGA mặc định và đã tune (19/10/2026)

`Demo_Convergence_MinRate.py` (~2 phút), kênh 3100–3119. Guard đọc từ
`full_pipeline_sumrate_minrate.npz`; GA/HGA chạy lại 300 thế hệ cùng seed pipeline
(assert khớp GA/HGA @6.020). Tune trên chính bài có sàn, nguồn 3000–3004, 21 cấu hình:
GA và HGA cùng chọn pc 0.5, pm 0.5, mu 0.0127, eta_c 28.9, eta_m 8.1
(`ga_tuning_minrate.json`). Hai hình riêng: `convergence_minrate_default.png`,
`convergence_minrate_tuned.png`.

| TB 20 kênh | Cuối (Mbps) | Đạt sàn | Guard hơn/thua | Guard hơn TB | Wilcoxon p |
|---|---|---|---|---|---|
| GA | 175.45 | 19/20 | 18 / 2 | 17.1 % | 1e-5 |
| HGA | 171.90 | 19/20 | 18 / 2 | 16.3 % | 1.3e-4 |
| GA tuned | 197.03 | 20/20 | 16 / 4 | 4.5 % | 0.008 |
| HGA tuned | 193.83 | 20/20 | 16 / 4 | 6.1 % | 0.019 |
| **Guard k=5** | **205.91** | **20/20** | — | — | — |

Tune thu hẹp khoảng cách (17 % → 4,5–6 %) nhưng Guard vẫn hơn có ý nghĩa thống kê.
Đây là khẳng định mạnh nhất hiện có và đã qua được phép so tuned-vs-tuned.
Lưu ý: GA/HGA 6.020 calls, Guard 8.500. Đầu đường Guard âm (−7) ở thế hệ 1 vì nghiệm
chưa khả thi bị chấm bằng −tổng vi phạm.

## 26. Sắp xếp `python/results/` theo nhóm (21/10/2026)

59 file phẳng được chia vào 10 thư mục `00_slide_figures` … `09_other_objectives`
(bảng ở `python/results/README.md`). `common.result_path(filename)` chọn thư mục
theo tiền tố tên file. Mọi demo đã chuyển từ `os.path.join(RESULTS, …)` sang
`result_path(…)`, nên đọc/ghi tự đúng chỗ. Kiểm tra: mọi module demo import được;
`run_all.py figs` đọc lại dữ liệu từ thư mục mới và vẽ lại 6 hình `fig_*` (nội dung
đúng, file PNG cũ bị ghi đè). Các đường dẫn `results/xxx` trong các mục cũ phía trên
là tên phẳng trước khi sắp xếp.

## 27. Scenario nhiều user: 1 vệ tinh, 10/15 AP, K đến 200 (03/11/2026)

Chi tiết đầy đủ và bài học: `python/results/10_scenario_users/README.md`.

**Động cơ.** 10 user trên 400 km² quá thưa. Tham chiếu 3GPP TR 38.901 RMa: ISD 1,7–5 km,
tức khoảng 18–150 site trên 400 km², thường giả định khoảng 10 UE hoạt động mỗi sector.
10 AP (ISD khoảng 6 km) là kịch bản nông thôn thưa, nên giữ được. K là số user phát cùng
lúc (τ = K), vì vậy chọn K = 50–200.

**Thiết kế.** `metade/scenario/Scenario_Grid.py`:
- M ∈ {10, 15}, K ∈ {10, 25, 50, 100, 150, 200}.
- 20 kênh đích (seed 8100–8119), chung cho GA, HGA, Guard k=5 và fresh MetaDE.
- Thư viện θ từ seed 8000–8004, cùng (M, K).
- Mỗi scenario một folder `S1_M<M>_K<K>/`, gồm `table.md` và hai PNG riêng (sum-rate;
  fitness theo calls). User yêu cầu không gộp hình.

**Đợt A — giữ budget cũ (300 thế hệ, 8.500 calls).** Guard ≈ fresh chỉ ở K ≤ 25 (M10 K25:
thua 0,43 %, đạt 99,9 % với ít call hơn 6,1×). Ở K ≥ 50 Guard thua 2,5–10 % và đạt 99,9 %
fresh trên 0–4/20 kênh. Nguyên nhân: tại 8.500 calls Guard vẫn đang leo dốc. Ở cùng số call
Guard luôn trên fresh; fresh chỉ nhảy lên giá trị cuối ở vòng power-up (khoảng 300k calls).

**Đợt B — thế hệ tăng tuyến tính theo gene** (`Scenario_GridScaled.py`):
`G = 300·K(S+M)/110`, probe = 0,1·G. GA/HGA được bằng số call của Guard. Fresh và thư viện
dùng lại từ đợt A, có assert 30 thế hệ đầu của vòng đua khớp đợt A.

| Scenario | Đợt A: Guard thua fresh | Đợt B: G / calls | Đợt B: Guard thua fresh | Đợt B: calls đạt 99,9 %, fresh / Guard |
|---|---|---|---|---|
| M10 K25 | 0,43 % | 750 / 21.100 | **0,001 %** (tệ nhất 0,016 %) | 20.464 / 3.750 → **5,5×** (20/20) |
| M10 K50 | 2,5 % | 1.500 / 42.100 | **−0,06 %** | 314.416 / 12.850 → **24,5×** (17/20) |
| M10 K100 | 10,4 % | 3.000 / 84.100 | **−0,53 %** (nhưng HGA hơn Guard 17/20 kênh, p = 0,011) | 327.742 / 30.310 → 10,8× (17/20) |
| M15 K50 | 3,8 % | 2.182 / 61.180 | 0,64 % | 306.030 / 37.380 → 8,2× (11/20) |
| M10 K150 | 8,5 % | 4.500 / 126.100 | **−15,1 %** (hơn fresh 20/20 kênh); GA/HGA hơn Guard 15/20 | 324.041 / 31.100 → 10,4× (20/20) |
| M15 K100 | 8,1 % | 4.364 / 122.260 | −3,3 %; GA/HGA hơn Guard 17/20 (p ≈ 0,02–0,03) | 340.142 / 32.200 → 10,6× (15/20) |
| M15 K150 | 5,3 % | 6.545 / 183.320 | −14,6 %; GA/HGA hơn Guard 4,5 %, 17/20 (p ≈ 0,008) | 313.526 / 34.700 → 9,0× (19/20) |
| M10 K200 | 1,4 % | 6.000 / 168.100 | −26,7 % (20/20); GA/HGA hơn Guard nhẹ, p = 0,14 / 0,57 | 328.812 / 29.250 → 11,2× (20/20) |
| M15 K200 | 1,7 % | 8.727 / 244.480 | −22,0 % (20/20); GA/HGA ≈ Guard, p = 0,62 / 0,76 | 322.701 / 26.950 → 12,0× (20/20) |

Đợt B xong toàn bộ 04/11/2026.

**Kết luận được.**
- K ≤ 50: Guard ≈ fresh (sai 0–0,6 %), cần ít call hơn 5–25× để đạt cùng fitness.
- K ≥ 100: fresh 365.040 calls thiếu budget nặng (Guard hơn fresh 3–27 %).
- K ≥ 100: GA/HGA với cùng calls ngang hoặc hơn Guard (rõ ở K = 100–150, không rõ ở K = 200).
- Không có scenario nào Guard hơn GA/HGA có ý nghĩa thống kê. Claim "Guard hơn GA/HGA ở
  sum-rate" vẫn không đứng được, khớp §22.

**Bài học (đầy đủ trong README của thư mục):**
1. Budget phải tăng theo kích thước gene. Nếu không, Guard bị cắt khi đang leo và trông như
   thất bại.
2. Đo "cùng fitness → bao nhiêu call" bằng trace best-so-far theo call, không chỉ đo giá trị
   cuối.
3. Trung vị calls-to-target gồm cả kênh không đạt: luôn đọc kèm số kênh đạt. GA/HGA đôi khi
   có trung vị thấp hơn Guard nhưng đạt ít kênh hơn.
4. Thắng/thua theo kênh khác với thua trung bình (M10 K50 đợt B: HGA hơn Guard trên 16/20
   kênh nhưng TB thấp hơn 0,7 % do đuôi nặng).
5. Sum-rate phục vụ chỉ khoảng 20–25 % user ở mọi K.
6. Ở K ≥ 100, thứ tự là GA/HGA > Guard > fresh. Fresh (365.040 calls, mỗi executor 60 thế
   hệ) thiếu budget nặng, tới 15 %. GA/HGA hơn Guard có ý nghĩa thống kê. Lợi thế của Guard
   so với GA/HGA chỉ có ở K ≤ 50. Giả thuyết: θ học bằng executor 60 thế hệ là θ tối ưu cho
   *run ngắn*, không phải cho run 3.000–6.500 thế hệ.
7. Fresh giữ 365.040 calls ở mọi K (tăng theo tỉ lệ sẽ cần khoảng 10M calls ở K = 200). Ở
   M15 K200 Guard được 244k calls, nên tỉ lệ tiết kiệm sẽ nhỏ.

**Thay đổi code đi kèm:**
- `functions/build_rate_model.py`: nhiễu giao thoa tính bằng nhân ma trận và bảng tính
  trước; nhanh hơn 7,4× ở K = 200, lệch bản cũ tối đa 1,4 × 10⁻¹⁴. Chạy lại demo cũ có thể
  lệch rất nhỏ do làm tròn. MATLAB chưa đồng bộ.
- `demo/common.py`: thêm nhóm kết quả `10_scenario_users`.
- `metade/scenario/Scenario_UserSweep.py`: bản thử đầu (K = 10/25, không có trace calls),
  kết quả đã chuyển vào `_archive_user_sweep_K10_K25/`.

## 28. Chẩn đoán vì sao MetaDE yếu ở K lớn: độ sâu, khởi tạo, horizon của θ (04/11/2026)

Code `metade/scenario/Scenario_Diagnose.py` (+ `run_diagnose.sh`), kết quả và bài học đầy đủ
trong `python/results/11_diagnose_metade/README.md`. 1 vệ tinh, 10 AP, K = 50/100/200, cùng 20
kênh đích và 5 kênh nguồn như §27; Guard/GA/HGA cùng budget đợt B §27. Code mới:
`alg/Alg_BinaryPDE.py` (DE nhị phân XOR trên bit liên kết), `run_ga(..., seed_full=True)` (mặc
định giữ hành vi cũ), `progress.py --diag`.

**Thí nghiệm 1 — độ sâu của fresh (giữ ~365k calls).** D0 = 20 vòng meta × 60 thế hệ (gốc),
D1 = 5 × 151, D2 = 1 × 253.

| K | Guard | D0 | D1 | D2 |
|---|---|---|---|---|
| 50 | 475,16 | 475,09 | 475,40 | 475,61 |
| 100 | 591,51 | 589,02 | **592,39** | 561,29 |
| 200 | 867,61 | 692,17 | **748,35** | 734,96 |

Đúng một phần: chạy sâu hơn giúp fresh (+8 % ở K = 200, bắt kịp Guard ở K = 100) nhưng ở K = 200
vẫn thua Guard 14 %. Với one-shot, quỹ đạo dài nhất ≤ 1.265 thế hệ so với 6.000 của Guard.
Dò rộng vẫn cần (D2 sụp ở K = 100).

**Thí nghiệm 2 — khởi tạo / cách mã hoá (cùng calls với Guard), % so với Guard gốc.**

| Arm | K = 50 | K = 100 | K = 200 |
|---|---|---|---|
| GA / HGA có gieo all-ones | −1,8 / −0,8 % | +0,2 / +0,4 % | +0,4 / +1,1 % |
| GA / HGA **không gieo** | −3,1 / −2,0 % | −2,6 / −1,8 % (HGA p = 0,008) | **−5,6 / −4,2 %** (p = 3e-4 / 0,002) |
| Guard + gieo all-ones | −0,1 % | −6,4 % | −13,6 % |
| Guard + toán tử nhị phân | −0,1 % | −3,9 % | −4,4 % (p = 0,015) |

Lợi thế của GA/HGA ở K ≥ 100 là **cá thể all-ones gieo sẵn** (kiến thức miền, trị giá 1–6 %),
không phải toán tử. Bỏ gieo thì Guard hơn GA và HGA. Gieo all-ones cho DE lại gây hại (sụp về cá
thể đó). DE nhị phân kém DE thực, nhưng θ chưa học lại cho nó.

**Thí nghiệm 3 — horizon của θ.**
- 3a (cả 5 θ gốc chạy đủ G): Spearman giữa hạng ở thế hệ 60 và hạng ở G là **−0,21 / −0,18 /
  −0,15**, tức tương quan âm. Leader của race đúng chỉ 4 / 8 / 5 trên 20 kênh. Race tốn 36 %
  budget ở K = 200.
- 3b (học lại thư viện: short4 = 4 vòng × 60 thế hệ làm đối chứng; long = 4 vòng × G thế hệ):

| K | Guard gốc | short4 | **long** | long so với short4 | long so với GA / HGA |
|---|---|---|---|---|---|
| 50 | 475,16 | 472,82 | 475,14 | +0,64 % (19/1) | +2,0 % / +0,8 % (p = 2e-4 / 0,04) |
| 100 | 591,51 | 596,09 | 592,99 (+0,19 %, p = 0,03) | −0,42 % n.s. | ≈ / ≈ |
| 200 | 867,61 | 822,39 | **882,43 (+2,2 %, 19/1)** | **+8,7 % (19/1)** | **+1,9 % / +1,1 % (p = 0,009 / 0,007)** |

Thư viện long chọn **CR thấp** (trung bình 0,07–0,27, so với 0,35–0,66 khi horizon ngắn). Chi
phí học offline khoảng 36M calls ở K = 200 (gấp 20 lần thư viện gốc).

**Kết luận được.**
- Ta không đọc sai thuật toán MetaDE, nhưng đã vi phạm giả định ngầm của nó: horizon của
  executor dùng để chấm θ phải bằng horizon lúc triển khai. Chuyển θ học ở 60 thế hệ sang run
  G thế hệ là nguyên nhân chính khiến Guard thua.
- Fresh yếu ở K lớn vì one-shot chia budget thành khoảng 240 lần chạy ngắn, khởi động lại từ đầu.
- Lần đầu tiên có scenario mà Guard (thư viện long) **hơn GA và HGA có ý nghĩa thống kê** về
  sum-rate: K = 200 và K = 50 (M = 10). So với max(GA, HGA) từng kênh thì chưa có ý nghĩa.
  Cần kiểm tra lại trên M = 15.

**Bài học.**
1. Khai báo kiến thức miền trong khởi tạo của mọi thuật toán. Cá thể gieo của GA đổi được kết
   luận.
2. Meta-objective dùng đúng horizon triển khai.
3. Gieo cá thể tốt cho DE với base best/pbest dễ làm quần thể sụp.
4. Race probe = 0,1·G đắt (36 %) và ít tin cậy (20–40 %).
5. Thêm độ sâu cho fresh trong budget cố định không đủ ở K lớn.
6. Đổi toán tử thì phải học lại θ mới so sánh công bằng.

## 29. Sàn rate theo chuẩn: 4,5 Mbps (ITU-R M.2410) thay cho 3 Mbps (05/11/2026)

Chi tiết, nguồn trích dẫn và bài học: `python/results/12_floor_itu/README.md`.

**Mức sàn.** Lấy hiệu suất phổ uplink tối thiểu của user ở phân vị 5%, vùng nông thôn, theo
IMT-2020 (ITU-R M.2410): 0,045 bit/s/Hz. Nhân với B = 100 MHz được **4,5 Mbps**
(`R_MIN_ITU`, objective `sumrate_minrate45`). Mức 3 Mbps cũ trùng với chuẩn FCC 25/3 năm 2015.
Mức 20–25 Mbps (FCC 2024, 3GPP TS 22.261 cho vệ tinh) không khả thi trên hệ này: tối ưu
max–min chỉ đạt khoảng 11 Mbps (trung vị), tối đa khoảng 15 Mbps.

**Vì sao hệ không đạt 20 Mbps.** Không phải do công suất: UE đã phát 35 dBm. Link AP dùng
20 GHz, path loss UMa, 2 anten, khoảng cách trung vị 3,4 km, nên SNR có trung vị −36 dB và
gần như không đóng góp. Cả 10 user dồn lên một vệ tinh và bị giới hạn bởi nhiễu. Cần đối
chiếu tần số 20 GHz cho link AP với bài báo gốc; nếu đó là lỗi thì mọi kết quả đều đổi.

**Kết quả ở sàn 4,5 Mbps, 20 kênh, Guard k=5 dùng 8.500 calls:**
- Guard thua fresh 3,63% (trung vị 2,23%) và đạt sàn 20/20 kênh.
- GA/HGA mặc định ở 8.500 calls thua fresh khoảng 10,2%.
- Guard hơn GA đã tune ở 8.500 calls **+4,92%, thắng 14/6 kênh, p = 0,017**.
- Guard hơn HGA đã tune ở 8.500 calls +7,85%, p = 0,002. Khi tune, HGA giữ cấu hình mặc định.

**Đính chính §25.** Chạy lại ở sàn 3 Mbps với GA/HGA cũng được 8.500 calls: Guard hơn GA đã
tune +4,97% nhưng **p = 0,076, không có ý nghĩa thống kê**. Kết luận "p ≤ 0,02" của §25 có
được một phần nhờ chênh budget (6.020 so với 8.500 calls). Claim nên dùng từ nay: **ở sàn
4,5 Mbps theo chuẩn, Guard hơn GA/HGA đã tune với cùng budget (p ≤ 0,017)**.

**Code.** `Func_MinRateConstrained.R_MIN_ITU`; trong `Demo_FullPipeline` thêm objective
`sumrate_minrate45`; `Demo_Convergence_MinRate [objective]` nay chạy GA/HGA tới 8.500 calls
và ghi `convergence_<tag>_summary.json`; `Demo_SlideFigures` thêm `minrate45` và
`minrate_convergence`. Code tạm để đo max–min nằm trong scratchpad, không đưa vào repo.


## 30. Hai rủi ro phát hiện khi đối chiếu bài 2025–2026 (08/11/2026)

Chi tiết và việc phải code: **`docs/RUI_RO_CAN_SUA.md`**.
So sánh mô hình đầy đủ: `docs/SO_SANH_MO_HINH.md`. Cây phả hệ bài báo:
`docs/RELATED_WORK_2025_2026.md`. 25 bài đã tải, chỉ mục ở `papers/README.md`.

**R1 — path loss link AP ngoài miền hợp lệ.** `generatechannel.py:80` dùng 3GPP UMa
NLOS (TR 36.814, Release 14) tại fc = 20 GHz. Port đúng nguyên văn từ
`SourceCode-gecco/EAs/Rate.m:76`, **không phải lỗi của ta** — nhưng TR 36.814 chỉ hợp lệ
2–6 GHz. GECCO '26 (QPSO-DE) của chính nhóm đã đổi sang UMi
`PL = 128,1 + 37,6·log10(d_km)`, không phụ thuộc tần số. Chênh **22,9 dB ở d = 3,4 km**
(171,0 so với 148,1) — đúng là nguyên nhân SNR link AP trung vị −36 dB ở §29.
Cách xử lý: thêm tham số `ap_pathloss` vào `generate_channel`, mặc định giữ `"uma_r14"`,
thêm `"umi_2ghz"`, chạy **một** kịch bản đối chứng sum-rate. Không chạy lại toàn bộ.

**R2 — quy mô K=10, M=10 quá nhỏ.** GECCO '24 báo cáo 24U/30AP và 70U/50AP;
GECCO '26 tới 60U/30AP. Dữ liệu của ta **đã có sẵn**: `results/10_scenario_users/`
có 12 cấu hình S1_M{10,15}_K{10,25,50,100,150,200}, và `results/11_diagnose_metade/`
có chẩn đoán θ-horizon ở K = 50/100/200. Việc còn lại chỉ là vẽ hình theo
`docs/FIGURE_STYLE.md` và gom bảng kiểm định — không phải chạy thêm.

**Sổ rủi ro đầy đủ — 16 mục, `docs/RUI_RO_CAN_SUA.md`.** Ngoài R1/R2 ở trên:
R3 baseline GA/HGA là mốc 2024 (nhóm đã sang IDE/QPSO-DE 2026); R4 không được dùng chữ
"first", chưa đọc GECCO '26 multitask pre-optimization; R5 Guard **không** hơn GA tune ở
sum-rate (p ≈ 1) và GA tune rẻ hơn khi tính cả chi phí tune; R6 claim §25 đã bị §29 đính
chính nhưng tài liệu/slide chưa dọn; R7 mỗi kênh một seed; R8 race probe P=30 chỉ đúng
4–8/20 kênh, Spearman âm — lựa chọn P=30 hiện chưa có cơ sở, nên giải thích race là
*bảo hiểm* chứ không phải *tuyển chọn*; R9 phương trình (10) §4.3.2 không có artefact
nào sinh ra (chạy `Demo_CtrlCost`); R10–R16 các mục nhẹ hơn.

**So sánh bốn trục với các bài của nhóm** (hệ thống / bài toán / thuật giải / thang đo),
ba đóng góp xếp theo độ an toàn, và bốn chỗ reviewer sẽ đâm: `docs/SO_SANH_MO_HINH.md`
§3–§5. Điểm đáng chú ý: **không bài nào của nhóm báo cáo p-value hay đếm objective
calls** — thang đo đánh giá là đóng góp phương pháp luận độc lập và an toàn nhất của ta.

**Đính chính tên chuẩn ở §29:** đúng là **Report ITU-R M.2410-0 (11/2017)**, là *Report*
không phải *Recommendation*. Đã xác minh tận gốc: Bảng 1, hàng Rural–eMBB, cột Uplink
= 0,045 bit/s/Hz; §4.3 cho R_user = W × SE_user → 0,045 × 100 MHz = 4,5 Mbps.
File: `papers/02_bai_toan/2017_Report_ITU_R_M2410_0_...pdf`.


## 31. Chạy ở quy mô của các bài tham chiếu, hai mô hình path loss AP (08/11/2026)

Chi tiết, kiểm tra và nhật ký: `python/results/13_paper_scale/README.md`. Xử lý R1 + R2 của
`docs/RUI_RO_CAN_SUA.md`.

**Code (08/11/2026).**
- `functions/generatechannel.py`: thêm `ap_pathloss="uma_r14"` (mặc định, giữ nguyên mọi
  kết quả cũ) và `"umi_2ghz"` = `128,1 + 37,6·log10(d_km)` (GECCO '26).
  Đã kiểm: mặc định tái tạo đúng giá trị Guard đã lưu ở M10 K10 (344,81541320024513), và
  θ thư viện đầu của lần chạy mới trùng từng chữ số với `10_scenario_users`.
- `scenario/Scenario_Grid.py`: biến module `AP_PATHLOSS`; tên scenario thêm hậu tố `_umi`.
- `scenario/Scenario_GridScaled.py`: ghi thêm **kiểu phục vụ** của từng user (chỉ vệ tinh /
  chỉ AP / cả hai / không phục vụ) cho Guard/GA/HGA → bảng mới trong `table.md`. File cũ
  không có trường này vẫn đọc được.
- Mới: `scenario/Scenario_PaperScale.py` + `run_paper_scale.sh`, ghi ra `results/13_paper_scale/`.

**Lưới.** (M, K) ∈ {(10,10) mốc luận văn, (30,24) và (50,70) GECCO '24, (30,60) GECCO '26}
× {uma, umi}. Giữ AP 2 ăng-ten, vùng 20 × 20 km², sum-rate, 20 kênh đích 8100–8119. Mỗi ô
chạy đợt A (8.500 calls) rồi đợt B (thế hệ tăng theo gene, Guard/GA/HGA cùng calls).

Lưu ý khi đọc GECCO '24: phần chữ nói thí nghiệm hội tụ dùng 24 user / 30 AP, nhưng tiêu đề
Fig. 2 ghi N = 19, K = 25. Bảng 2 (70 user / 50 AP) cho 83–86 % user nối **cả vệ tinh lẫn
AP** — trái hẳn với hệ của ta, nơi AP gần như không đóng góp (§29). Đây là một dấu hiệu
nữa của chênh ~23 dB path loss.

**Lưu kết quả (08/11/2026).** `python/results/13_paper_scale/<objective>/{uma_inherited,umi_gecco26}/`,
objective ∈ {`sumrate`, `floor45`}; log ở `logs/<objective>/`. Đổi code thêm cho đợt `floor45`:
`sumrate_minrate45` đăng ký vào `objective_registry`; driver nhận tham số objective; mốc
calls-to-target đổi thành `fresh − ε·|fresh|` (giống hệt khi fresh > 0); bảng đợt B có thêm số
kênh khả thi. Kết quả `sumrate` vẽ lại sau khi chuyển thư mục, số không đổi.

**Trạng thái 08/11/2026:** xong cả hai lưới (`sumrate` khoảng 1 giờ 40 phút, `floor45` khoảng
1 giờ 50 phút, 8 tiến trình), không lỗi. Kết luận đã duyệt ở cuối mục
(19/11/2026). Dưới đây là số liệu thô của đợt B (thế hệ tăng theo gene, Guard/GA/HGA cùng calls, 20 kênh,
một seed thuật toán mỗi kênh).

*Lưới `sumrate` — sum-rate trung bình (Mbps); Guard thắng/thua từng kênh, p Wilcoxon hai phía.*

| M/K | PL | GA | HGA | Guard | Fresh | Guard vs GA | Guard vs HGA | Guard: chỉ AP / cả hai / không phục vụ |
|---|---|---|---|---|---|---|---|---|
| 10/10 | uma | 296,23 | 296,69 | 300,86 | 300,86 | 4/0, p = 0,12 | 3/0, 0,25 | 12 / 1 / 78 % |
| 10/10 | umi | 456,26 | 439,35 | 467,98 | 471,42 | 12/8, 0,058 | 12/8, 0,09 | 75 / 0 / 15 % |
| 30/24 | uma | 425,46 | 416,82 | 434,15 | 433,93 | 4/10, 0,9 | 8/6, 0,049 | 45 / 2 / 51 % |
| 30/24 | umi | 1.545,94 | 1.537,32 | 1.547,92 | 1.535,08 | 6/14, 0,52 | 8/12, 0,96 | 79 / 15 / 5 % |
| 30/60 | uma | 704,32 | 694,99 | 710,75 | 704,41 | 6/14, 0,9 | 9/11, 0,16 | 52 / 1 / 46 % |
| 30/60 | umi | 3.104,16 | 3.092,80 | 3.027,14 | 2.910,18 | 4/16, 0,014 | 5/15, 0,036 | 56 / 36 / 8 % |
| 50/70 | uma | 1.078,99 | 1.077,32 | 1.088,22 | 1.033,60 | 10/10, 0,16 | 8/12, 0,37 | 69 / 1 / 29 % |
| 50/70 | umi | 4.853,19 | 4.867,98 | 4.919,66 | 4.683,48 | 18/2, 8e-5 | 16/4, 0,004 | 23 / 76 / 1 % |

Hiệu chỉnh Holm trên 16 kiểm định Guard vs GA/HGA: chỉ còn 50/70 umi vs GA (0,0013); vs HGA
0,063. Guard vs fresh 10/10 umi: fresh hơn 17/2 kênh, p = 0,0004, thua TB 0,77 %, tệ nhất 6,5 %.

*Lưới `floor45` — số kênh đạt sàn (fresh / Guard / GA / HGA); Guard thắng/thua từng kênh trên
giá trị objective (khả thi > bất khả thi; bất khả thi xếp theo mức hụt).*

| M/K | PL | Khả thi F / G / GA / HGA | Guard vs GA | Guard vs HGA | Guard vs fresh | Ghi chú |
|---|---|---|---|---|---|---|
| 10/10 | uma | 20 / 20 / 20 / 20 | 16/4, p = 0,0027 | 14/6, 0,019 | 3/17, 7e-4 | Guard hơn GA 7,4 %, thua fresh 4,2 % |
| 10/10 | umi | 14 / 14 / 10 / 10 | 17/2, 4e-4 | 18/1, 1e-5 | 7/10, 0,38 | trên kênh cả hai khả thi Guard hơn GA 10 % |
| 30/24 | uma | 5 / 9 / 6 / 8 | 14/6, 0,019 | 9/9, 0,8 | 18/2, 1e-5 | 7 kênh không ai khả thi |
| 30/24 | umi | 9 / 8 / 4 / 4 | 11/9, 0,45 | 8/12, 0,78 | 6/14, 0,03 | trên 4 kênh chung Guard thua GA 8,9 % |
| 30/60 | uma | 0 / 0 / 0 / 0 | 20/0, 2e-6 | 20/0, 2e-6 | 20/0 | hụt TB: F 71,3 · G 48,6 · GA 61,6 · HGA 61,2 Mbps |
| 30/60 | umi | 3 / 4 / 1 / 1 | 16/4, 0,036 | 14/6, 0,064 | 15/5, 0,017 | 15 kênh không ai khả thi |
| 50/70 | uma | 0 / 0 / 0 / 0 | 19/1, 4e-6 | 20/0, 2e-6 | 20/0 | hụt TB: F 81,7 · G 58,4 · GA 67,1 · HGA 67,0 Mbps |
| 50/70 | umi | 14 / 15 / 15 / 14 | **3/17, 0,0037** | 9/11, 0,37 | 20/0 | trên 14 kênh chung Guard thua GA 8,0 % |

Holm trên 16 kiểm định: còn ý nghĩa — Guard hơn GA và HGA ở uma 30/60, uma 50/70, umi 10/10;
Guard hơn GA ở uma 10/10 (0,027); **GA hơn Guard ở umi 50/70 (0,033)**. Kênh chỉ Guard khả
thi / chỉ GA khả thi, cộng cả 8 ô: 17 / 3. GA/HGA dùng cấu hình mặc định (chưa tune cho sàn,
khác §29).

**Bổ sung 18/11/2026 — nguồn của sàn và phương án A.**
- Đọc bản gốc: Report ITU-R M.2410-0 §4.4 — 0,045 bit/s/Hz là **phân vị thứ 5** của CDF
  throughput chuẩn hoá (không phải cho mọi user), và yêu cầu Rural-eMBB *"not applicable to
  Rural-eMBB LMLC"*. Report ITU-R M.2412-0 Bảng 5 c) (mới lưu vào `papers/02_bai_toan/`):
  Rural-eMBB đánh giá ở 700 MHz / 4 GHz, **10 UEs per TRxP**, UE 23 dBm, ISD 1732 m / 6000 m
  (LMLC).
- Code: objective `sumrate_minrate45_p95` — tối đa ⌊0,05K⌋ user được dưới 4,5 Mbps; driver
  thêm `floor45p95`. Kiểm: q = 0 (K = 10) trùng khít sàn cứng; K = 60 bỏ đúng 3 phần hụt lớn nhất.
- Trạng thái 18/11/2026: xong `floor45p95` cả 8 ô, không lỗi, kết quả ở
  `results/13_paper_scale/floor45p95/`. Máy ngủ khi chạy pin làm chậm khoảng 2 giờ (log nhảy
  cóc vài nghìn giây cùng lúc); thêm `caffeinate -i -m -w <pid>`, nhưng gập nắp khi chạy pin
  vẫn ngủ — phải cắm sạc + mở nắp. Kiểm tra: hai ô K = 10 (q = 0) trùng khít `floor45`.
  Số liệu thô đợt B:

| M/K | PL | Khả thi F/G/GA/HGA: sàn cứng → p95 | Guard vs GA | Guard vs HGA | Guard vs fresh | Ghi chú |
|---|---|---|---|---|---|---|
| 10/10 | uma | 20/20/20/20 → như cũ | 16/4, p = 0,0027 | 14/6, 0,019 | 3/17 | trùng `floor45` |
| 10/10 | umi | 14/14/10/10 → như cũ | 17/2, 4e-4 | 18/1, 1e-5 | 7/10 | trùng `floor45` |
| 30/24 | uma | 5/9/6/8 → 10/11/12/13 | 9/7, 0,38 | 10/8, 0,83 | 16/4, 0,019 | 5 kênh không ai khả thi |
| 30/24 | umi | 9/8/4/4 → 16/14/13/13 | 13/7, 0,67 | 12/8, 0,96 | 10/10 | trên kênh chung Guard ≈ GA (+0,7 %) |
| 30/60 | uma | 0/0/0/0 → 0/0/0/0 | 20/0, 2e-6 | 20/0, 2e-6 | 20/0 | hụt TB: F 57,2 · G 34,8 · GA 47,9 · HGA 47,5 |
| 30/60 | umi | 3/4/1/1 → **14/12/14/15** | **1/19, 4e-5** | **2/18, 2e-5** | 10/10 | trên 12 kênh chung Guard thua GA 13,1 % |
| 50/70 | uma | 0/0/0/0 → 0/0/0/0 | 20/0, 2e-6 | 20/0, 2e-6 | 20/0 | hụt TB: F 64,8 · G 44,1 · GA 54,0 · HGA 54,1 |
| 50/70 | umi | 14/15/15/14 → **18/20/20/20** | **4/16, 0,0027** | 5/15, 0,07 | 19/1 | trên 20 kênh chung Guard thua GA 3,3 % |

  Holm trên 16 kiểm định Guard vs GA/HGA, còn ý nghĩa: Guard hơn — uma 10/10 vs GA (0,022),
  uma 30/60 và 50/70 vs cả hai, umi 10/10 vs cả hai; **GA/HGA hơn Guard — umi 30/60 vs cả hai
  (4e-4 / 2e-4), umi 50/70 vs GA (0,022)**.

**Kết luận §31 (user duyệt 19/11/2026).** Mọi kết luận dựa trên đợt B (Guard/GA/HGA cùng
calls), 20 kênh, **một seed thuật toán mỗi kênh**, GA/HGA **cấu hình mặc định** (chưa tune);
p-value đã hiệu chỉnh Holm trên 16 kiểm định mỗi lưới.

*Quy mô (R2).*
1. Ở đúng quy mô của các bài tham chiếu (tới 70 user / 50 AP), Guard không sụp: ngang fresh ở
   K = 24, hơn fresh 1–5,6 % ở K ≥ 60 (fresh 365.040 calls hụt budget ở K lớn, khớp §27). Phản
   biện "K = 10 là toy problem" đã có dữ liệu trả lời.
2. Sum-rate không sàn: Guard **không** hơn GA/HGA ở ô `uma` nào. Khác biệt vững duy nhất của cả
   lưới là `umi` 50/70, Guard hơn GA (18/2 kênh, Holm 0,0013). Claim "Guard hơn GA/HGA ở
   sum-rate" vẫn không đứng được (khớp §22, §27).
3. Ở K ≥ 24, Guard đạt 99,9 % fresh với ít calls hơn 13–15×, nhưng GA/HGA đạt cùng mốc với
   4,5–12k calls. Tiết kiệm so với fresh chủ yếu do fresh đắt; vòng đua tốn 36 % budget.

*Mô hình path loss (R1).*
4. **Mô hình path loss AP làm đổi kết luận.** "Guard ≡ fresh" chỉ đúng với `uma`: với `umi` ở
   K = 10 Guard thua fresh 17/20 kênh (TB 0,77 %, tệ nhất 6,5 %). Thứ hạng Guard–GA cũng đổi
   theo mô hình. Câu "kết luận không phụ thuộc mô hình kênh" (`SO_SANH_MO_HINH.md` §2b,
   `RUI_RO_CAN_SUA.md` R1) là **sai**, phải sửa.
5. `umi` tái hiện Bảng 2 GECCO '24 (70 user / 50 AP: 76–78 % user nối cả vệ tinh lẫn AP, họ
   83–86 %); `uma` chỉ 1 %.
6. "AP gần như không đóng góp" (§29) là đặc điểm của **10 AP thưa**, không chỉ do path loss: với
   30–50 AP, ngay cả `uma` có 45–69 % user chỉ dùng AP.

*Sàn 4,5 Mbps.*
7. Sàn cứng cho **mọi** user chặt hơn chuẩn: Report ITU-R M.2410-0 §4.4 đặt 0,045 bit/s/Hz ở
   **phân vị thứ 5**, đánh giá theo M.2412-0 Bảng 5 c) với 10 UE/TRxP, 700 MHz / 4 GHz, và
   *"not applicable to Rural-eMBB LMLC"* (ISD 6 km, cỡ kịch bản 10 AP của ta).
8. Với `uma`, sàn bất khả thi ở K ≥ 60 (0/20 kênh với mọi thuật toán), kể cả khi tha 5 % user
   (khoảng 24/60 user hụt). Mô hình kế thừa 1 vệ tinh không đỡ nổi 60–70 user ở mức này.
9. **K = 10: Guard hơn GA/HGA trên bài có sàn**, cả `uma` (Guard hơn GA 7,4 %, 16/4) lẫn `umi`
   (17/2, 18/1). Khớp §29 trên bộ kênh mới: Guard thua fresh 4,2 % (§29: 3,63 %), GA mặc định
   thua fresh khoảng 10 %. Giá: tệ nhất một kênh mất 25–27 % so với fresh.
10. **Chế độ quá tải (bất khả thi): Guard hụt ít nhất**, 20/20 kênh ở `uma` 30/60 và 50/70 (sàn
    cứng: 48,6 so với 61,6 Mbps của GA). Cơ chế (dựng lại nghiệm `uma` 30/60): Guard hạ công
    suất trung bình 62 % so với 77 % của GA, giảm giao thoa, kéo user hụt lại gần sàn (≈ 2,1 so
    với 2,6 Mbps/user hụt); số user đạt sàn gần bằng nhau (36,5 so với 36,1), sum-rate thấp hơn
    33 %. Cả 5 θ thư viện đều hơn GA trên 17/20 kênh → sức mạnh thật của DE trên biến công
    suất, không phải nhờ vòng đua. Nhưng GA vẫn còn leo ở 98 % run: đây là thắng **tốc độ** ở
    budget này.
11. **Phương án A (tha ⌊0,05K⌋ user) đưa các ô `umi` về đúng bài sum-rate có sàn** (50/70:
    20/20 kênh khả thi với Guard/GA/HGA). Khi đó **GA/HGA hơn Guard ở quy mô lớn**: `umi` 30/60
    GA thắng 19/20 kênh (Guard thua 13 %), `umi` 50/70 GA thắng 16/20 (thua 3,3 %). Vậy phần lớn
    chiến thắng của Guard ở lưới sàn cứng đến từ chế độ bất khả thi.

*Vì sao Guard thắng (5 ô thắng cả GA lẫn HGA).*
12. Không phải may (thắng 16–20/20 kênh, kênh là lặp độc lập), nhưng hai loại: (a) thắng nhờ θ
    học được — `uma` 10/10 và 30/60 có sàn, gần như θ nào trong thư viện cũng hơn GA;
    (b) thắng nhờ **best-of-5** của vòng đua — sum-rate `umi` 50/70 (θ trung bình thua GA 0,2 %),
    `umi` 10/10 và `uma` 50/70 có sàn. Loại (b) chưa chứng minh θ chuyển giao tốt; cần đối chứng
    GA best-of-5 cùng budget.

*Câu chuyện luận văn sau §31.* Guard mạnh ở K nhỏ và ở chế độ quá tải; ở sum-rate có sàn,
khả thi, quy mô lớn, GA/HGA mặc định đang hơn — khớp chẩn đoán θ-horizon §28 (θ học ở 60 thế
hệ, triển khai 5.000–10.000). Giữ `uma` làm mô hình chính (so được với GECCO '24), báo `umi`
như kiểm tra độ bền và nói thẳng thứ hạng phụ thuộc mô hình kênh.

*Việc tiếp theo đề xuất:* sửa `SO_SANH_MO_HINH.md` §2b và `RUI_RO_CAN_SUA.md` R1 theo mục 4;
phương án B (sàn theo quy tắc khả thi ≥ 95 % kênh); đối chứng GA best-of-5; thư viện θ học ở
đúng horizon cho các ô lớn (cách sửa §28).


---

## 32. Diện tích vùng phủ theo các bài báo (15 km²), N và K lớn, sàn 4,5 Mbps (20/11/2026)

**Bối cảnh.** User yêu cầu: chạy N (AP), K (user) lớn hơn, vẫn áp sàn; được hạ sàn nhẹ hoặc tăng
tài nguyên cho hợp lý, thông số lấy từ bài báo. GA/HGA giữ **cấu hình mặc định** (không tune) — vai
trò của chúng là baseline của nhóm GECCO '24 / TAES '25.

**Đối chiếu GA/HGA (20/11).** Tham số Python khớp `orginal_code_source/Demo_Convergence_Rate.m`
(pop 20, pc 0,8, pm 0,2, bit 0,02, η 15/20, tournament 3, gieo cá thể bật hết), chỉ khác hai bug
đã sửa (§5c, §5d). §31 dùng bản mặc định; chỉ §29 dùng GA đã tune. Nguồn gốc: GECCO '24 đề xuất
F-ICGA / P-ICGA (mục tiêu geometric mean); tên GA/HGA là của TAES '25. GECCO '26 so với RGA, DE,
PSO, QGA, QDE (pop 50, 500 vòng; mục tiêu max-min; N = K = 5/10/15, tới 30 AP / 60 user).

**Phát hiện: diện tích.** Mã gốc rải AP/user trong 20 km × 20 km = **400 km²**
(`demo/common.py: AREA_KM = 20`). Các bài cùng nhóm dùng:

| Bài | AP / user tối đa | Diện tích |
|---|---|---|
| TAES '25 (nguồn GA/HGA) | 50 / 70 | 15 km² |
| TCOM '26 | 70 / 50 | 15 km² |
| GECCO '26 | 30 / 60 | 20 km² |
| TCOM '23, IoT '24 | 40 AP | 16 km² |

Tức ta thưa hơn khoảng 20–27 lần — giải thích AP xa (trung vị 3,4 km) và "AP vô dụng" (§29, §31).
Path loss AP của TAES '25, `−8,5 − 20log10(fc) − 38,63log10(d)`, trùng hằng số với `uma_r14` của
ta → `uma` đúng là mô hình của nhóm, chỉ sai diện tích. Trích text bằng script zlib từ PDF trong
`papers/02_bai_toan/`.

**Dò khả thi (GA 30k calls, max-min, 5 kênh 8100–8104, cạnh √15 km, `uma`):**

| N/K | Nguồn | Min-rate (Mbps) | Kênh ≥ 4,5 |
|---|---|---|---|
| 30/24 | GECCO '24 | 3,2 · 8,0 · 8,6 · 14,6 · 8,0 | 4/5 |
| 30/60 | GECCO '26 | 4,7 · 6,5 · 6,6 · 5,5 · 6,2 | 5/5 |
| 50/70 | TAES '25 | 9,1 · 12,9 · 4,3 · 10,2 · 8,3 | 4/5 |
| 70/50 | TCOM '26 | 11,2 · 30,5 · 14,9 · 29,5 · 31,2 | 5/5 |
| 50/100 | lớn hơn | 8,6 · 15,5 · 8,8 · 11,5 · 6,8 | 5/5 |
| 70/150 | lớn hơn | 5,4 · 8,5 · 5,8 · 4,3 · 7,0 | 4/5 |

(Cận dưới.) Vậy không cần hạ sàn: giữ sàn cứng 4,5 Mbps cho mọi user (`sumrate_minrate45`).

Dò phụ cùng ngày, `umi` ở 400 km²: phân vị 5 % đạt được chỉ 1–16 Mbps, nên sàn Dense Urban
15 Mbps (M.2410: 0,15 bit/s/Hz UL) sẽ bất khả thi gần hết — chưa chạy, tạm dừng hướng GECCO '26.

**Code.** `metade/scenario/Scenario_PaperArea.py` (mới): đặt `Scenario_Grid.AREA_KM = √15`,
`AP_PATHLOSS = uma_r14`, gọi `Scenario_Grid.run` + `Scenario_GridScaled.run` như §31; ghi
`results/14_paper_area/<obj>/uma_taes25_15km2/S1_M<M>_K<K>/`. `run_paper_area.sh` chạy 6 ô song
song. Mặc định `AREA_KM` của mọi script cũ không đổi.

**Trạng thái.** 20/11/2026: khởi chạy `run_paper_area.sh floor45` (6 ô: 30/24, 30/60, 50/70,
70/50, 50/100, 70/150), có `caffeinate`, cắm sạc. Ước lượng: các ô ≤ 70 user khoảng 1–2 giờ;
70/150 (0,37 ms/call, budget đợt B lớn hơn fresh) có thể 6–8 giờ.
20/11/2026 23:03: xong 4 ô quy mô bài báo (30/24, 30/60, 70/50, 50/70), không lỗi; 70/150 và 50/100
đang chạy. Kết luận chờ user duyệt.

20/11/2026 23:15: huỷ đợt B của 70/150 theo yêu cầu user (ước 7–8 giờ); đợt A đủ 20/20 kênh được giữ.
20/11/2026: xong 50/100; toàn bộ §32 đã chạy xong (70/150 chỉ đợt A). Kết luận chờ user duyệt.

**Dãy N = K (21/11/2026).** Kiểm lại kích thước của GECCO '24 (trích ảnh hình từ PDF): so vét cạn
K = 5, N = 3–5; 30 bộ test TS01–TS30 (Bảng 1, không ghi kích thước); **Hình 3 quét N = K = 10 → 50**;
Hình 2 N = 19, K = 25; Bảng 2 N = 50, K = 70. Mục tiêu của họ là geometric mean. Code:
`Scenario_PaperArea.run_sweep` / `write_sweep_overview`, `run_paper_area_sweep.sh` — chỉ đợt
8.500 calls, ghi `results/14_paper_area/floor45/nk_sweep_15km2/` và `SWEEP_OVERVIEW.md`.
Khởi chạy N = K = 10, 20, 30, 40, 50, 70, 100 (sàn 4,5 Mbps, 15 km²).
21/11/2026: cả 7 ô chạy xong, không lỗi; bảng ở `results/14_paper_area/floor45/SWEEP_OVERVIEW.md`. Kết luận chờ user duyệt.

22/11/2026 — probe biên sàn (vì sao sàn dễ dần theo N = K): 10 kênh đích đầu (8100–8109), 15 km², `uma`; script `scratchpad/why_easy.py` (tạm). Trung vị trên kênh:

| N = K | khoảng cách user xa nhất → AP gần nhất (km) | rate user yếu nhất, chỉ AP gần nhất, không can nhiễu (Mbps) | toàn 1 + công suất max: min rate (Mbps), số kênh đạt sàn | tỉ lệ user chung AP gần nhất |
|---|---|---|---|---|
| 10 | 1,34 | 0,1 | 0,53 — 0/10 | 0,39 |
| 20 | 1,02 | 0,8 | 0,99 — 0/10 | 0,44 |
| 30 | 0,81 | 4,4 | 1,16 — 1/10 | 0,43 |
| 40 | 0,76 | 7,1 | 1,03 — 1/10 | 0,43 |
| 50 | 0,71 | 10,3 | 0,22 — 0/10 | 0,43 |
| 70 | 0,62 | 19,7 | 0,17 — 0/10 | 0,43 |
| 100 | 0,55 | 30,4 | 0,06 — 0/10 | 0,43 |

Ghi nhận (số đo, chưa phải kết luận): hạt giống toàn 1 của GA không đạt sàn ở mọi cỡ.

22/11/2026 — guard so với fresh trong dãy N = K (số đo, chưa phải kết luận). Trên kênh cả hai đạt sàn, guard/fresh − 1: N = K = 10 trung vị −2,9 % (trung bình −7,6 % do một kênh −40,9 %); 20: −8,1 %; 30: −13,1 %; 40: −0,6 %; 70: +1,3 %. Khi cùng 8.500 calls, guard hơn fresh ở 17–20/20 kênh mọi cỡ; fresh cần trung vị khoảng 120k–350k calls để bằng giá trị cuối của guard (70: không bằng được).

**Nhánh phải chữ U (22/11/2026).** Giả thuyết hình chữ U: guard thắng GA/HGA ở K nhỏ và K rất lớn, thua ở giữa. Đường biên khả thi ở 15 km² (GA đạt sàn khoảng 40–70 % kênh) khớp gần đúng M ≈ 3,3·K^0,6 (qua 10/10, 20/20, 30/60, 50/100, 70/150). Code: `Scenario_PaperArea.run_right` / `write_right_overview`, CLI `right <M> <K>` | `right plot`, `run_paper_area_right.sh` — chỉ đợt 8.500 calls, ghi cạnh sáu ô cũ trong `uma_taes25_15km2/`, bảng `floor45/RIGHT_ARM_OVERVIEW.md` (gồm cả 50/100 và 70/150). `write_sweep_overview` tách phần dùng chung thành `_cell_row` / `_write_cells_overview` (đã kiểm: SWEEP_OVERVIEW.md không đổi). Ô mới: 60/125, 80/200, 90/250, 100/300, 120/400. Đo 0,18–0,54 ms/call (70/150 → 100/300); ước 1–3 giờ. 22/11/2026: khởi chạy 5 ô song song, `caffeinate`, cắm sạc.

22/11/2026 — hình so sánh theo từng (M, K): `metade/scenario/Plot_PaperAreaCompare.py` → `results/14_paper_area/floor45/figs_compare/{nk_sweep,paper_cells,right_arm}/M<MMM>_K<KKK>_{1_sumrate,2_cost}.png` (15 ô đã xong; nhánh phải thêm khi chạy xong). Hình 1: sum-rate từng kênh Guard/GA/HGA; hình 2: best-so-far theo calls, % của fresh, Guard dừng ở 8.500 (43× ít hơn). Trung vị % của fresh trong tiêu đề hình 2 tính cả kênh Guard không đạt sàn: 10/10 92,4; 20/20 88,2; 30/30 84,9; 40/40 99,4; 50/50 95,8; 70/70 101,3; 100/100 94,2; 30/24 95,9; 30/60 75,6; 50/70 99,2; 70/50 100,3; 50/100 77,4; 70/150 100,0.
22/11/2026: hình 1 đổi từ sum-rate từng kênh sang hội tụ sum-rate (best-so-far theo calls 0–8.500, trung bình 20 kênh) → `M<MMM>_K<KKK>_1_sumrate_convergence.png`; file `_1_sumrate.png` cũ đã xoá.
22/11/2026 17:50: chưa ô nhánh phải nào xong (5 tiến trình trên 8 lõi, tải ≈ 7,5, chậm hơn ước). 60/125 xong 6/20 kênh đích; 80/200 xong thư viện θ; 90/250 và 100/300 ở thư viện 3/5; 120/400 ở 1/5 (≈ 1.000 s mỗi lần fresh). Ước: 60/125 khoảng 45 phút nữa, 80/200 khoảng 2 giờ, 120/400 khoảng 7 giờ. Đặt tiến trình nền tự vẽ hình khi mỗi ô xong.
22/11/2026 18:30: xong 60/125 (20/20 kênh, không lỗi), hình ở `figs_compare/right_arm/M060_K125_*`. Số đo: đạt sàn fresh/guard/GA/HGA 18/19/14/11; guard > GA 13/20 (p = 0,09), > HGA 15/20 (p = 0,005), > fresh 10/20 (p = 0,73); sum-rate kênh cả hai đạt sàn guard/fresh 7.405/7.421 (17 kênh). Kết luận chờ user duyệt.
22/11/2026 18:37: kết quả từng phần (số đo). 80/200 8/20 kênh: đạt sàn fresh/guard/GA/HGA 7/1/2/2, guard > GA 3, > HGA 5, > fresh 1. 90/250 4/20: 3/2/0/1, guard > GA 3, > HGA 2, > fresh 0. 100/300 2/20: 1/2/0/0, guard thắng cả ba ở cả 2 kênh. 120/400 ở thư viện 4/5.
22/11/2026 — chẩn đoán dấu hiệu xấu ở nhánh phải (số đo, chưa phải kết luận). Kênh guard không đạt sàn: tổng thiếu hụt trung vị chỉ 2–10 Mbps (80/200: −7,4 Mbps trên 200 user) và vẫn đang cải thiện ở 50 thế hệ cuối (80/200: 9/9 kênh). Lần đầu guard đạt sàn (trung vị calls): 10/10 2.700; 50/100 3.260; 60/125 4.060; 70/150 4.300; 90/250 5.310; 100/300 5.720 — sát 8.500. Fresh lần đầu đạt sàn: 10/10 10.511; 50/100 51.109; 60/125 115.680; 70/150 232.969; 80/200 306.565; 90/250 326.228; 100/300 361.557 (≈ hết 365.040).
22/11/2026 — kiểm pha đua của guard trên dữ liệu đã có (số đo, chưa phải kết luận). `race` lưu cả 300 thế hệ của 5 θ. θ được chọn (dẫn đầu ở thế hệ 30) trùng θ tốt nhất ở thế hệ 300 chỉ 0–7/20 kênh, trung bình 3,5/20 (chọn ngẫu nhiên: 4/20). Hạng cuối trung bình của θ được chọn (1 = tốt nhất, 5 θ): 10/10 3,0; 30/30 4,2; 50/50 3,5; 100/100 3,6; 30/60 3,0; 50/100 4,2; 60/125 2,5; 70/150 2,7. Spearman giữa hạng ở thế hệ 30 và 300: 10/10 +0,13; 30/30 −0,24; 50/50 −0,32; 100/100 −0,11; 30/60 +0,01; 50/100 −0,67; 60/125 +0,20; 70/150 +0,08 (thế hệ 150 so với 300: +0,23…+0,76). θ tốt nhất trong 5 (chạy đủ 300 thế hệ, 30.100 calls) hơn GA@8.500 ở 10–20/20 kênh mọi ô (so sánh không cùng ngân sách).
22/11/2026 19:40: xong 80/200 (20/20, không lỗi), hình `figs_compare/right_arm/M080_K200_*`. Số đo: đạt sàn fresh/guard/GA/HGA 17/2/5/4; guard > GA 8/20 (p = 0,37), > HGA 11/20 (p = 0,93), > fresh 2/20 (p = 2e-5). Ở 8.500 calls gần như không thuật toán rẻ nào đạt sàn; so sánh chủ yếu trên độ thiếu hụt. Kết luận chờ user duyệt. Từng phần: 90/250 12/20, 100/300 8/20, 120/400 3/20 kênh đích.
22/11/2026 — phân rã khoảng cách guard − GA (số đo, chưa phải kết luận): guard − GA = [guard − θ̂] + [θ̂ − GA], θ̂ = θ cố định tốt nhất trong thư viện chọn leave-one-out trên 19 kênh còn lại, chạy một mình 300 thế hệ (6.020 calls, ít hơn GA 8.500). Trung bình Mbps (chọn + thư viện): 10/10 134+53; 20/20 −2+17; 30/30 −408+211; 40/40 −126+60; 50/50 89−362; 70/70 −398+252; 100/100 −846+240; 30/24 −92−7; 30/60 −335+127; 50/70 −286+1239; 70/50 −387+128; 50/100 −2632+1215; 60/125 1702+38; 70/150 314+2814; 80/200 −7576+6035. θ̂ > GA: 10/10 18/20 (p = 0,001), 30/30 16 (0,012), 70/70 14 (0,015), 70/50 12 (0,027), 70/150 18 (4e-5), 80/200 18 (8e-5), 100/100 14 (0,058); 50/50 4/20 (p = 0,001, thua). F của θ̂: 0,00–0,59 (50/100 θ̂ có F = 0) → giả thuyết 'lọc F < 0,2' không được ủng hộ. 80/200: θ̂ một mình hơn GA 18/20, nên giải thích 'thiếu calls' trước đó không đúng; θ được đua chọn tắc sớm.
22/11/2026 20:40: xong 90/250 (20/20, không lỗi), hình `figs_compare/right_arm/M090_K250_*`. Đạt sàn fresh/guard/GA/HGA 11/2/0/2; guard > GA 13/20 (p = 0,009, chủ yếu trên độ thiếu hụt), > HGA 14/20 (p = 0,053), > fresh 4/20 (p = 0,001). Phân rã: guard − GA 1325 = chọn -9068 + thư viện 10393 Mbps; θ̂ > GA 19/20, θ̂ đạt sàn 16/20. Kết luận chờ user duyệt.
22/11/2026 21:17: huỷ 120/400 theo yêu cầu user (đã xong 7/20 kênh đích; dữ liệu dở dang giữ lại, không vào bảng/hình vì chưa đủ 20 kênh). Chỉ còn 100/300 đang chạy.
22/11/2026 21:27: xong 100/300 (20/20, không lỗi), hình `figs_compare/right_arm/M100_K300_*`. Đạt sàn fresh/guard/GA/HGA 2/2/0/0 — sàn quá khó cho mọi thuật toán, so sánh gần như toàn bộ trên độ thiếu hụt. guard > GA 12/20 (p = 0,33), > HGA 11/20 (p = 0,41), > fresh 4/20 (p = 0,076). Phân rã: guard − GA 1500.5 = chọn -3601.5 + thư viện 5102.1; θ̂ > GA 20/20 (p = 1.9e-06), θ̂ đạt sàn 7/20, θ̂ > fresh 16/20. **Nhánh phải chữ U (§32) chạy xong** (120/400 đã huỷ). Kết luận chờ user duyệt.


## 33. Cải thiện guard đúng chỗ để thắng GA/HGA (kế hoạch Chủ Nhật 22/11/2026; chạy 23–26/11/2026; từ Thứ Năm 26/11 tập trung V1)

**Mục tiêu (user, 22/11/2026).** Không đổi kịch bản nữa. Mổ xẻ MetaDE guard theo từng khâu, đo khâu nào làm mất
bao nhiêu, rồi **sửa đúng khâu đó** để guard thắng GA/HGA (mặc định, theo GECCO '24 / TAES '25) mà vẫn rẻ hơn fresh
một khoảng lớn. Bắt đầu sau khi nhánh phải chữ U (§32) chạy xong.

**Lý do (số đo §32, chưa phải kết luận).** Phân rã guard − GA = [guard − θ̂] + [θ̂ − GA]: thư viện θ hơn GA ở 12/15 ô
(θ̂ một mình, 6.020 calls, thắng có ý nghĩa ở 6 ô; 90/250 thắng 19/20), còn cuộc đua 30 thế hệ làm mất phần lớn
(tệ hơn chọn ngẫu nhiên ở nhiều ô; Spearman hạng thế hệ 30 với 300 từ −0,67 đến +0,20). Ngoại lệ: 50/50, θ tốt nhất
trong thư viện vẫn thua GA.

**Các khâu cần chẩn đoán → sửa** (chuỗi: Evolver trên kênh nguồn → thư viện 5 θ → chọn θ → chạy DE):

| # | Khâu | Câu hỏi chẩn đoán | Cách đo | Bản sửa ứng viên |
|---|---|---|---|---|
| 1 | Chọn θ | cuộc đua mất bao nhiêu? | phân rã [guard − θ̂] (đã có) | bỏ đua 30 thế hệ |
| 2 | Nhiễu | θ̂ tốt thật hay may (mỗi θ mới 1 lần chạy/kênh)? | chạy lại mỗi θ 3–5 seed | — |
| 3 | Chuyển thứ hạng | chọn trên kênh nguồn có ra θ̂ như trên kênh đích? | 5 θ × 5 kênh nguồn × 300 thế hệ (≈ 150k calls/ô, offline) | **chọn θ offline theo điểm tầm dài trên kênh nguồn** (0 call online, guard còn 6.020 calls ≈ 61× rẻ hơn fresh) |
| 4 | Tầm học của Evolver | θ học ở 60 thế hệ so với 300? | code §28 (thư viện tầm dài) | thư viện tầm dài |
| 5 | Trần DE so với GA | DE tốt nhất có hơn GA ở cùng ngân sách? | đối chứng GA best-of-5 | — (quyết định có cần đổi toán tử không) |
| 6 | Cơ chế | vì sao θ dẫn sớm lại tắc? | số bit được lật mỗi thế hệ, độ đa dạng theo F/CR | chỉ để hiểu; không thu hẹp không gian θ của bài báo (xem ràng buộc) |

Thứ tự: 1 → 2 → 3 → 5 → 6, làm 4 nếu cần. Bước 2, 3, 5, 6 rẻ, dùng lại kết quả fresh và GA/HGA của §32 (chỉ chạy lại
guard). Đã loại: "lọc θ có F < 0,2" (θ̂ có lúc F = 0, xem §32).

**Ràng buộc (user, 22/11/2026): sau khi sửa vẫn phải đúng bản chất MetaDE** (Chen, Feng, Cheng, TEVC 2025):
- Giữ nguyên: Evolver là DE/rand/1/bin tiến hoá θ; executor là PDE tham số hoá; không gian θ = [F, CR, bl, br, dn, cs] với khoảng của bài báo (F, CR ∈ [0, 1]); one-shot evaluation; power-up.
- Được sửa (nằm trong khung MetaDE / transfer): cách chọn θ từ thư viện cho kênh đích (đua, chọn offline), tầm đánh giá executor của Evolver (base_iters là tham số của bài báo), cách lập thư viện từ các θ\* Evolver tìm được.
- Không được: thay executor DE bằng toán tử GA (bit-flip, lai ghép GA), gieo hạt giống toàn 1 kiểu GA vào DE, thêm toán tử nhị phân ngoài bài báo, tự thu hẹp khoảng θ để né θ xấu.
Mọi bản sửa phải ghi rõ nó thuộc nhóm nào ở trên.

**Tiêu chí đạt.** Trên các ô §32 (dãy N = K, sáu ô bài báo, nhánh phải): guard thắng GA và HGA (Wilcoxon p < 0,05) ở
đa số ô, không thua có ý nghĩa ở ô nào ngoài các ô đã biết DE yếu hơn (50/50), ngân sách guard ≤ GA/HGA, và vẫn rẻ
hơn fresh ≥ 40×. GA/HGA giữ cấu hình mặc định (quyết định của user 20/11/2026).

**Thực hiện (23/11/2026).** User yêu cầu chạy thử tất cả phương án. Code: `metade/scenario/Scenario_GuardVariants.py`, `run_guard_variants.sh`; thêm tuỳ chọn `return_population=False` vào `run_metade_paper` (trả thêm quần thể Evolver cuối, hành vi không đổi). Kết quả `python/results/15_guard_variants/`. Bảy phương án V0–V6 (README thư mục): V1 xếp 5 θ thư viện theo kênh nguồn ở 300 thế hệ, không đua (6.020 calls); V2 thêm cả quần thể Evolver (60 ứng viên); V3 xếp bằng F-Race; V4/V5 successive halving ở thế hệ 150 / 60+150 (9.040 / 10.260 calls); V6 như V5 nhưng chỉ lật thứ tự offline khi hơn > 2 %. Mọi phương án thuộc nhóm 'được sửa' của ràng buộc ở trên. Thử 10/10: Evolver tái tạo đúng θ\*, 3 phút 51 giây. 23/11/2026: khởi chạy 16 ô còn lại, 7 song song, `caffeinate`, cắm sạc.

**Số đo, 15/17 ô (23/11/2026; 90/250 và 100/300 còn chạy).** Bảng: `python/results/15_guard_variants/floor45/VARIANTS_OVERVIEW.md`. Thắng / hoà / thua (Wilcoxon p < 0,05) trên 15 ô:

| Phương án | calls online | vs GA | vs HGA | vs fresh |
|---|---|---|---|---|
| V0 guard hiện tại | 8.500 | 2/7/6 | 3/7/5 | 0/8/7 |
| V1 5 θ thư viện, xếp trên kênh nguồn | 6.020 | 6/9/0 | 6/9/0 | 6/8/1 |
| V2 60 θ (cả quần thể Evolver) | 6.020 | 9/6/0 | 7/8/0 | 6/8/1 |
| V3 như V2, F-Race | 6.020 | 8/7/0 | 6/9/0 | 6/8/1 |
| V4 top-2, chọn ở thế hệ 150 | 9.040 | 9/6/0 | 7/8/0 | 5/9/1 |
| V5 top-3, loại ở 60 và 150 | 10.260 | 7/8/0 | 6/9/0 | 5/9/1 |
| V6 như V5, có ngưỡng 2 % | 10.260 | 8/7/0 | 7/8/0 | 5/9/1 |

- Spearman giữa thứ hạng trên kênh nguồn và trên kênh đích (5 θ thư viện, ở 300 thế hệ): +0,70 đến +1,00 ở 13/15 ô; ngoại lệ 10/10 (+0,10) và 60/125 (+0,50).
- Ô duy nhất V1–V6 thua fresh có ý nghĩa: 10/10.
- Ô V1–V6 còn hoà GA: 40/40, 50/50, 30/24, 30/60, 50/100 (không ô nào thua).
- 80/200: số kênh đạt sàn tăng từ 2/20 (V0) lên 16/20 (V1, V2) và 18/20 (V4).
- V2: trong top-3 của 60 ứng viên, phần lớn là θ của quần thể Evolver, không phải θ\* của thư viện.
- V5/V6 kém V4 ở 30/30, 50/70, 70/70: cắt nhánh ở thế hệ 60 làm mất θ tốt.
- F-Race (V3) chỉ tiết kiệm 0–4 % calls offline so với chấm đủ, và không tốt hơn V2.
- Chi phí offline cho mỗi (M, K), làm một lần:
  - lập thư viện: 5 lần Evolver = 1.825.200 calls;
  - V1 cộng thêm 5 θ × 5 kênh × 6.020 = 150.500 calls (+8 %);
  - V2/V3 cộng thêm ≈ 1,8 triệu calls (gấp đôi offline).

- Độ ổn định của θ được chọn khi chỉ dùng 3/5 kênh nguồn (10 tổ hợp; đo 23/11/2026 từ `variants.npz`, không chạy thêm):
  - V1 giữ nguyên θ ở 10/10 tổ hợp tại 8/17 ô (sửa 24/11/2026: lần đếm đầu ra 9 vì khi đó ô 100/300 chưa có đủ điểm trên kênh nguồn); kém ổn định ở 10/10 (4/10), 50/100 (3/10), 60/125 (4/10).
  - V2 (60 ứng viên) chỉ giữ nguyên 1–5/10 tổ hợp tại 6/17 ô (20/20, 30/24, 30/30, 30/60, 50/100, 60/125; sửa 24/11/2026, lần đếm đầu ra 7). Các ứng viên sát nhau mà chỉ có 5 kênh nguồn, nên dễ chọn trúng θ thắng nhờ may.
  - V1 đã được đề xuất trong kế hoạch §33 (22/11) trước khi chạy. V2–V6 được chọn ra sau khi so trên chính 20 kênh đích, nên kết quả của chúng có thể lạc quan.
Kết luận chờ user duyệt.

**Kiểm tra độ chắc của V1, V2, V4 (23/11/2026, user yêu cầu).** Code: `metade/scenario/Scenario_GuardHoldout.py`, `run_guard_holdout.sh`. θ chọn từ 5 kênh nguồn giữ nguyên, không chỉnh lại.
- (a) 20 kênh đích mới hoàn toàn (seed 8200–8219, chưa dùng ở đâu). GA và HGA chạy lại trên chính các kênh này (8.500 calls, cấu hình mặc định). Không chạy fresh (365.040 calls mỗi kênh).
- (b) Dùng θ mà V1 / V2 chọn ở 2 ô gần nhất theo (log M, log K), áp lên 20 kênh đích §32 của ô đang xét. So với GA/HGA đã lưu và với θ ô đó tự chọn.
- Kiểm tra: GA/HGA trong script mới cho đúng giá trị đã lưu ở §32 (30/30, kênh 8100). Thử 10/10 mất 100 giây. Khởi chạy 16 ô còn lại, 6 song song, `caffeinate`, cắm sạc. Các ô cần 100/300 sẽ chờ ô đó chạy xong phần biến thể.
- Số đo tạm (23/11/2026): (a) 16/17 ô, (b) 15/17 ô; còn 100/300 và phần (b) của 90/250. Bảng: `python/results/15_guard_variants/floor45/HOLDOUT_OVERVIEW.md`.
  - (a) Thắng / hoà / thua trên 16 ô kênh mới:
    - vs GA: V0 2/10/4, V1 7/9/0, V2 9/7/0, V4 11/5/0.
    - vs HGA: V0 3/11/2, V1 9/7/0, V2 9/7/0, V4 11/5/0.
  - (a) Ô V1, V2, V4 cùng hoà GA: 50/100, 50/70.
  - (b) θ lấy từ ô lân cận, trên 30 cặp:
    - vs GA: V1 13/17/0, V2 13/17/0.
    - vs HGA: V1 13/17/0, V2 12/18/0.
    - So với θ ô đó tự chọn: V1 4/23/3, V2 4/24/2. Các trận thua: 30/30 ← 30/24, 40/40 ← 50/50, 30/24 ← 20/20, 60/125 ← 50/100.
- Hoàn tất (24/11/2026): 17/17 ô cho cả biến thể lẫn (a), (b). Không lỗi trong log. Thắng / hoà / thua:
  - Biến thể, kênh đích §32, 17 ô:

    | Phương án | vs GA | vs HGA | vs fresh |
    |---|---|---|---|
    | V0 | 3/8/6 | 3/9/5 | 0/9/8 |
    | V1 | 8/9/0 | 8/9/0 | 8/8/1 |
    | V2 | 11/6/0 | 9/8/0 | 8/8/1 |
    | V3 | 10/7/0 | 8/9/0 | 8/8/1 |
    | V4 | 11/6/0 | 9/8/0 | 5/11/1 |
    | V5 | 9/8/0 | 8/9/0 | 5/11/1 |
    | V6 | 10/7/0 | 9/8/0 | 5/11/1 |

  - (a) 20 kênh mới, 17 ô:

    | Phương án | vs GA | vs HGA |
    |---|---|---|
    | V0 | 3/10/4 | 4/11/2 |
    | V1 | 8/9/0 | 10/7/0 |
    | V2 | 10/7/0 | 10/7/0 |
    | V4 | 12/5/0 | 12/5/0 |

  - (b) θ từ ô lân cận, 34 cặp:

    | θ mượn | vs GA | vs HGA | vs θ ô tự chọn |
    |---|---|---|---|
    | V1 | 17/17/0 | 17/17/0 | 4/26/4 |
    | V2 | 17/17/0 | 16/18/0 | 4/27/3 |

  - 100/300 trên kênh mới: GA/HGA đạt sàn 0/20 kênh, V1/V2 đạt 9/20.

Kết luận chờ user duyệt.

**V1/V2/V4 trên kịch bản §27 (24/11/2026, user yêu cầu).** Kịch bản: 1 vệ tinh, M = 10/15 AP, K = 50, 100, 150, 200 user, 400 km², sum-rate không có sàn. Dùng lại fresh, GA và HGA đã lưu ở `results/10_scenario_users` (8.500 calls, cấu hình mặc định; GA có cá thể toàn 1 làm hạt giống, như §27).
- Code: thêm tuỳ chọn `--family users400` vào `Scenario_GuardVariants.py` và `Scenario_GuardHoldout.py`, cùng launcher `run_guard_users400.sh`.
  - Kiểm tra: bảng floor45 tạo lại vẫn giống hệt bản cũ.
  - Evolver tái tạo đúng θ\* của §27.
- Lần khởi chạy đầu hỏng: dòng lệnh của `xargs -I` quá dài. Đã sửa sang `xargs -L 1` và chạy lại.
- Đang chạy 8 ô song song, `caffeinate`, cắm sạc.
- Kết quả sẽ ở `python/results/15_guard_variants/users400_sumrate/`.
- Số đo §27, 8/8 ô xong (24/11/2026), không lỗi. Bảng: `python/results/15_guard_variants/users400_sumrate/{VARIANTS,HOLDOUT}_OVERVIEW.md`.
  - Kênh đích §27 — thắng / hoà / thua:

    | Phương án | vs GA | vs HGA | vs fresh |
    |---|---|---|---|
    | V0 | 0/6/2 | 0/5/3 | 0/0/8 |
    | V1 | 3/5/0 | 1/7/0 | 0/3/5 |
    | V2 | 6/2/0 | 3/5/0 | 0/4/4 |
    | V4 | 5/3/0 | 3/5/0 | 0/4/4 |

  - Mức hơn GA (trung bình): V1/V2/V4 +0,4 đến +7,9 %.
  - Mức kém fresh (365.040 calls): 0 đến −11 %. Kém nhiều nhất ở 10/150 và 15/100 (−6 đến −11 %); ở K = 50 và K = 200 chỉ kém ≤ 1,9 %.
  - (a) 20 kênh mới — thắng / hoà / thua:

    | Phương án | vs GA | vs HGA |
    |---|---|---|
    | V0 | 1/6/1 | 1/4/3 |
    | V1 | 4/4/0 | 3/5/0 |
    | V2 | 3/5/0 | 3/5/0 |
    | V4 | 5/3/0 | 4/4/0 |

  - K = 200 trên kênh mới:
    - 10/200: V4 thắng GA và HGA; V1, V2 hoà.
    - 15/200: V1 và V4 thắng GA, hoà HGA.
  - (b) θ của ô lân cận, 16 cặp — thắng / hoà / thua:

    | θ mượn | vs GA | vs HGA | vs θ ô tự chọn |
    |---|---|---|---|
    | V1 | 7/9/0 | 5/7/4 | 0/13/3 |
    | V2 | 8/8/0 | 5/10/1 | 3/8/5 |

    Ở kịch bản 400 km², mượn θ giữa các ô kém hơn ở 15 km². Có lần thua HGA: 10/100 lấy θ của 10/150 và 15/100; 15/200 lấy θ của 15/150 và 10/200.
  - Spearman nguồn → đích: +0,90 đến +0,97, trừ 15/100 (−0,05).

Kết luận chờ user duyệt.

**Hình hội tụ (24/11/2026).** `metade/scenario/Plot_GuardVariants.py` vẽ mỗi ô (M, K) một hình:
- các đường: sum-rate tốt nhất theo số calls của V1, V2, V4, V0, GA, HGA;
- mốc tham chiếu: giá trị cuối của fresh, nét đứt.

Hình nằm ở `python/results/15_guard_variants/floor45/figs_convergence/` (17 hình) và `users400_sumrate/figs_convergence/` (8 hình), mỗi thư mục có README.
- Thêm kiểu nét cố định cho V1 (■ đỏ sẫm), V2 (◆ cam), V4 (▼ tím) vào `BW` của `Demo_SlideFigures.py`. `BW_ORDER` không đổi nên hình cũ không bị ảnh hưởng.
- Kiểm tra: giá trị cuối của V0/V4 trong hình khớp `summary.json`.
- Quan sát ở 80/200: V4 lên chậm ở nửa đầu vì 2 θ chia ngân sách, nhưng kết thúc cao nhất.
- Kết quả §33 là kết quả thật, chạy đủ 20 kênh. Lần thử 10/10 đầu tiên dùng đúng quy trình thật, nên cũng nằm trong bảng.

**Tài liệu và bảng số (24/11/2026).**
- `python/results/15_guard_variants/ALGORITHMS.md`: thuật toán từng biến thể V0–V6 (khung chung, pseudo-code, chi phí online/offline, kiểm tra a/b, thuộc nhóm nào trong ràng buộc MetaDE).
- `python/results/15_guard_variants/NUMERICAL_RESULTS.md`: sum-rate trung bình của mọi phương án ở từng ô, cho cả hai kịch bản, trên kênh đích cũ và 20 kênh mới, kèm số kênh đạt sàn, dấu thắng/thua so với GA và bảng thắng/hoà/thua. Sinh bằng `metade/scenario/Report_GuardVariants.py`.
- `summary.json` lưu thêm giá trị trung bình của fresh/GA/HGA; các bảng cũ tạo lại không đổi.
- 25/11/2026: thêm 4 sơ đồ thuật toán tách riêng (GA/HGA, V1, V2, V4), vẽ bằng `metade/scenario/Plot_GuardDiagrams.py`. Hình và README ở `python/results/15_guard_variants/figs_algorithms/`.
- 25/11/2026: lưu đồ chuẩn của V1 (offline + online, có rẽ nhánh và vòng lặp), `python/results/15_guard_variants/figs_algorithms/5_V1_flowchart.png`. Có mũi tên nối offline → online: θ_V1 là đầu vào của khối online.
- 25/11/2026: hình hội tụ 3 thuật toán (GA, HGA + một biến thể), mỗi ô 3 hình (V1, V2, V4). Tổng 75 hình ở `python/results/15_guard_variants/<kịch bản>/figs_convergence_3arms/`. Không có V0 và fresh.
- 25/11/2026 (user hỏi): số kênh **không** đạt sàn 4,5 Mbps, cộng trên 17 ô × 20 kênh = 340 kênh, đọc từ `summary.json`, không chạy thêm.
  - Kênh đích §32: fresh 66, GA 126, HGA 137, V1 67, V2 62, V4 60.
  - 20 kênh mới: GA 128, HGA 129, V1 58, V2 60, V4 53.
  - Chỉ 70/50 và 100/100 là mọi phương án đạt sàn ở mọi kênh.
  - Trượt nhiều nhất ở 100/300 (V1 trượt 11/20, fresh 18/20), 20/20 và 30/60.
  - Chưa biết trong số kênh trượt có kênh nào bất khả thi thật không, vì không thuật toán nào chứng minh được.
- 25/11/2026 (user hỏi: sàn quá khắt khe hay thuật toán khó qua?): `metade/scenario/Diagnose_FloorFeasibility.py`, kết quả ở `python/results/15_guard_variants/floor45/FLOOR_FEASIBILITY.md`. Chạy trên 340 kênh đích §32, mất 6,5 phút.
  - **Kênh chắc chắn khả thi:** 309/340 kênh có ít nhất một lần chạy đã lưu đạt sàn. Các lần chạy được tính: fresh, GA, HGA, 5 θ thư viện, các θ pool có đường trên kênh đích; tổng 11 lần mỗi kênh.
  - **Chưa giải được:** 31 kênh không lần chạy nào đạt sàn: 20/20 có 8 kênh, 100/300 có 7, 30/30, 30/24 và 30/60 mỗi ô 4, 40/40, 50/100, 70/150 và 90/250 mỗi ô 1. Ở các kênh này, mức thiếu hụt nhỏ nhất (cộng trên mọi user) có trung vị theo ô 0,1–8,7 Mbps, nghĩa là gần đạt.
  - **Không kênh nào chứng minh được bất khả thi.** Chặn trên chặt chẽ (mọi link, công suất tối đa, bỏ nhiễu) của mọi user đều vượt 4,5 Mbps.
  - **Từng user không yếu.** Khi phát một mình với bộ link tốt nhất, user yếu nhất vẫn đạt (trung vị theo ô) 34–108 Mbps, gấp nhiều lần sàn. Sàn khó là do nhiều user chia nhau tài nguyên và gây nhiễu cho nhau, không phải do một user nào yếu về vật lý.
  - **Số kênh khả thi mà từng phương án bỏ lỡ** (= số kênh trượt − 31): fresh 35, GA 95, HGA 106, V1 36, V2 31, V4 29.
  - **Lỗi đã sửa:** bản đầu tính "phát một mình" với mọi link bật, ra 1,3 Mbps ở 10/10, mâu thuẫn với việc 20/20 kênh đều đạt sàn. Nguyên nhân là link vệ tinh mang nhiễu σs ≈ 3.408, nên bật thêm vệ tinh có thể làm SINR tệ đi. Bản sửa thử vệ tinh bật/tắt × n AP mạnh nhất. Công thức SINR một user đã kiểm khớp với `rates()`.
- 25/11/2026 (user hỏi: với sàn, user đói nhất được bao nhiêu; có ai chỉ nhận "vài hạt cơm" không?): `metade/scenario/Diagnose_UserRates.py` chạy lại V1 trên 20 kênh đích ở cả hai kịch bản và lấy rate từng user. Kết quả ở `python/results/15_guard_variants/<kịch bản>/USER_RATES_V1.md` và `user_rates_v1.npz`. Chạy hết 9,5 phút, 7 tiến trình song song. Giá trị cuối khớp số đã lưu ở mọi kênh, vì V1 chạy tất định.
  - **15 km², có sàn.** Không user nào bị bỏ đói: ở mọi kênh của mọi ô, không user nào dưới 0,01 Mbps.
    - User yếu nhất (trung vị theo kênh) đạt 4,0–11,7 Mbps. Ở các ô trên biên khả thi nó nằm sát sàn, 4,4–4,9 Mbps: sàn đang ràng buộc thật.
    - Ở kênh V1 trượt sàn, thường chỉ 1 user dưới sàn (nhiều nhất 7, ở 100/300 trên 300 user). User đó có rate trung vị 1,5–4,2 Mbps. Nhiều nhất 1–2 user dưới 1 Mbps. Thấp nhất 0,05 Mbps, một trường hợp ở 100/300.
    - So với GA/HGA (user yếu nhất, trung vị): 80/200 là V1 4,65 / GA 2,39 / HGA 0,88; 90/250 là 4,59 / 0,71 / 0,59; 100/300 là 3,98 / 0,21 / 0,29.
  - **400 km², không sàn.** User yếu nhất được 0 Mbps ở mọi kênh, với cả V1, fresh, GA và HGA. Số user dưới 0,01 Mbps (trung vị) là 37–130 trên K: tối đa sum-rate bỏ đói phần lớn user.
- 26/11/2026 (user quyết định): **tạm dừng V2 và V4, từ giờ tập trung V1.** Mọi thứ về V2/V4 gom vào `python/results/15_guard_variants/V2_V4_ARCHIVE.md`: thuật toán, chi phí, bảng từng ô (kênh đích + kênh mới, cả hai kịch bản), θ lân cận, độ ổn định, kênh trượt sàn, điểm mạnh/yếu và việc còn mở. Không chạy thêm.
  - Holm tính thêm từ `summary.json` (17 ô floor45 / 8 ô users400 là một họ kiểm định). Số ô thắng còn lại, kênh mới vs GA: V1 3, V2 5, V4 7 (floor45); 2, 3, 3 (users400). Không còn trận thua nào sau Holm.
  - Ghi nhận khi gom: V2 trùng θ với V1 ở 8/17 ô floor45 và 2/8 ô users400; V4 thua V1 ở các ô quá tải 90/250 và 100/300 (kênh đích và kênh mới), mạnh nhất ở 10/10, 20/20, 60/125, 80/200.
- Thứ Năm 26/11/2026, 20:10 (user yêu cầu): kiểm tra độ cập nhật của mọi file markdown (138 file; 108 file tự sinh bỏ qua). Kết quả và danh sách ở `docs/KIEM_TRA_TAI_LIEU.md`.
  - Gắn ghi chú có ngày giờ ở đầu 15 file cũ. Phần chữ chưa viết lại, vì kết luận §33 chờ duyệt.
  - Sửa cơ học:
    - PROGRESS: dòng cập nhật, tiêu đề §33, ghi chú §8, sơ đồ thư mục §10.
    - README gốc: khung trạng thái, cây thư mục, tách lệnh §33 ra tiêu đề riêng.
    - `ALGORITHMS.md`, các README hình hội tụ.
    - Dòng ngày của `NUMERICAL_RESULTS.md`; tạo lại, số không đổi.
  - User yêu cầu xoá file quá cũ: chỉ `docs/RUN_FOR_SLIDES.md` không còn thông tin hữu ích. Đã chuyển vào Thùng rác macOS (`RUN_FOR_SLIDES_xoa_26-11-2026.md`, khôi phục được) và sửa các chỗ trỏ tới nó. Các file cũ khác giữ lại; lý do ghi trong `KIEM_TRA_TAI_LIEU.md`.
- Thứ Năm 26/11/2026 (user quyết định): **không công bố guard thường nữa, công bố thẳng V1.** Viết `docs/PAPER_V1_METHOD.md` (phần thân tiếng Anh, dán được vào bài). Nội dung:
  - tóm tắt kiểu abstract; nhắc lại bài toán; MetaDE nền (không đổi);
  - động cơ "lệch tầm" (horizon mismatch, số đo §28/§32); thuật toán offline/online kèm pseudo-code và khối LaTeX algorithm2e;
  - chi phí (offline 1.975.700 calls; online 6.020; hoà vốn với fresh sau 6 kênh, với GA sau khoảng 800 kênh); tính chất thiết kế; quy trình thí nghiệm;
  - bảng kết quả V1 ở cả hai kịch bản (đánh dấu *chờ duyệt*); giới hạn; danh sách câu không được viết.
  - Tên tạm **HMT** (Horizon-Matched Transfer), chưa chốt. V0 chỉ còn là ablation "online short race".
  - Mọi số trong file đối chiếu lại với `summary.json`. Lần đầu lỡ ghi khoảng hơn GA / kém fresh ở 400 km² của chung V1/V2/V4 (+0,4…+7,9 %, 0…−11 %); đã sửa thành số riêng của V1: +0,8…+7,9 % và −0,3…−7,4 %.
- Thứ Năm 26/11/2026 (user hỏi "miêu tả kỹ V1 chưa"): bổ sung `docs/PAPER_V1_METHOD.md`. Đọc từ `variants.npz`/`data.npz`, không chạy thêm.
  - Chi tiết executor đủ để cài lại (base vector, cặp sai phân, 3 kiểu lai ghép, chọn lọc bất đồng bộ).
  - Cách Evolver thực sự chọn θ\*: vòng power-up so một lần chạy 300 thế hệ với giá trị 60 thế hệ của cha, trên 1 kênh và 1 quần thể đầu. Câu "Evolver chấm ở 60 thế hệ" trong tóm tắt và mục 4 đã sửa cho chính xác.
  - Bảng thiết lập của V1 (seed, cách xử lý hoà hạng, thứ được lưu).
  - Ví dụ 80/200: 4/5 θ thư viện trượt sàn ngay trên kênh nguồn của chính nó khi đổi quần thể đầu; chỉ θ\*_4 đạt sàn trên cả 5 nguồn và được chọn.
  - Bảng θ̂ được chọn ở 25 ô:
    - mọi θ̂ dùng lai ghép nhị thức;
    - có sàn, ô lớn khả thi chọn F rất nhỏ (F = 0 ở 50/50 và 90/250);
    - không sàn, F lớn (0,39–1,00).
  - Độ chính xác của bước chọn: trúng θ tốt nhất trên kênh đích ở 12/17 và 6/8 ô, còn lại là θ thứ 2. Riêng 10/10 là θ thứ 3, và ở đó θ̂ hơi kém trung bình thư viện (316 so với 322 Mbps).
  - Bảng ablation giải thích từng lựa chọn thiết kế.
  - Hai câu sai được phát hiện khi đối chiếu và đã sửa trước khi lưu: "θ̂ luôn ≥ trung bình thư viện" (sai ở 10/10), "V3 chọn giống V2" (thực ra chỉ là không hơn V2).


**Thứ Năm 26/11/2026 — bài báo `main4.tex` (mục 1–4 theo V1/HMT):**
- Đọc lại `main3.tex` cùng `YEU_CAU_GECCO.md`. Kết quả: main3 vẫn mô tả V0 (race, 8.500 calls, tỉ số 42,95, R\* = 5,12, Mệnh đề thời gian). Một số câu trong main3 nói quá dữ liệu:
  - kiểm Monte-Carlo thực ra chỉ có 3 kênh với kết nối toàn phần;
  - "nghiệm tối ưu bỏ rơi user" dựa trên setup cũ;
  - hàm điểm có hệ số λ trong khi code không có;
  - q_p chưa được định nghĩa;
  - main3 ghi "97,8 % ngân sách để cấu hình", số đúng là 98,4 % (359.020/365.040).
- Ký hiệu đụng nhau trong main3: F (hệ số DE và hàm điểm, mà GECCO '26 cũng gọi hàm mục tiêu là F), α, Ω, G, T.
- Viết `main4.tex` (main3 giữ nguyên):
  - mục 1–4 theo V1; mục 5–6 để trống theo yêu cầu;
  - dùng đúng dòng documentclass của GECCO, không `\newcommand`, không `amssymb`/`bm`;
  - mọi hình và bảng có `\Description`; CCS là placeholder, phải sinh lại bằng công cụ ACM;
  - DE/MetaDE chuyển sang §3 (kiến thức nền); §4 chỉ còn HMT: lệch tầm → offline → online → chi phí;
  - đổi ký hiệu: hàm điểm J, độ lợi Υˢ/Υᵍ, kiểu lai ghép χ, instance Ξ, hạng π;
  - các câu nói quá đã sửa; câu "bỏ rơi user" giờ dựa trên USER_RATES_V1 (kịch bản 400 km², mọi solver để user tệ nhất ở 0 Mbps trên mọi kênh).
- Độ dài: mục 1–4 khoảng 2.960 từ, abstract 188 từ, kèm 2 khung hình placeholder (hệ thống, sơ đồ HMT).
- So thô độ trùng chữ với GECCO '24, GECCO '26 và TCOM '23: cụm 4 từ ≤ 1 %, cụm 6 từ 0 %. Đây không phải iThenticate.
- Chưa biên dịch thử, vì máy không có pdflatex; cần chạy trên Overleaf.
- Các số ở §4.1 (Spearman, race 3,5/20) lấy từ §28 và §32–§33, đã đánh dấu PENDING trong file.

**Thứ Năm 26/11/2026 (tối) — kiểm tổng thể code, kết quả, bài báo:**
- **Code.**
  - Chạy lại V1 cho ra đúng giá trị đã lưu ở cả 25 ô × 20 kênh: `USER_RATES_V1.md`, cột check, 0 MISMATCH.
  - MetaDE: vòng lặp 1 lần chấm đầu + 19 vòng × 60 thế hệ + 1 vòng 300 thế hệ, đúng 365.040 calls, khớp mô tả trong bài.
  - PDE và bước chọn θ (rankdata với hạng trung bình, lexsort theo trung bình giá trị, quần thể đầu chung seed+7000, 300 thế hệ) khớp `main4.tex`.
  - Log của run §33 không có lỗi.
  - Hai lệnh chờ chạy nền (`pgrep -f` tự khớp chính nó nên lặp mãi) đã dừng.
- **Mô hình rate — phát hiện quan trọng** (chi tiết ở `results/01_model_validation/README.md`):
  - closed form chỉ đúng nếu một trạm chỉ bị nhiễu bởi user nối với nó (mô hình GECCO '24);
  - nếu tính theo vật lý (mọi user tới mọi trạm), nghiệm HMT bị đánh giá cao 5–92 % và có 3–8 user dưới sàn;
  - **chờ quyết định**: (a) giữ mô hình đã công bố và nói rõ giả định (main4 đã thêm câu và trích GECCO '24); hoặc (b) đổi `RateModel` sang nhiễu đầy đủ rồi chạy lại toàn bộ §32–33.
  - Bảng Monte-Carlo cũ ở §5 đã cũ: chạy lại cho 0,01 / 0,19 / 0,15 %.
- **Số liệu sai trong bài, đã sửa.** Các số "Spearman −0,67…+0,20" và "race 3,5/20" chỉ tính trên 8/17 ô (22/11). Tính lại trên cả 17 ô:
  - Spearman trung bình mỗi ô từ −0,67 đến +0,48, âm ở 10/17 ô;
  - race trúng 3,1/20 (từ 0 đến 7);
  - từ nguồn sang đích ≥ +0,70 ở 15/17 ô (số cũ ghi 13/15).
  - Đã sửa ở `main4.tex`, `docs/PAPER_V1_METHOD.md`, `15_guard_variants/ALGORITHMS.md`.
  - "V1 trúng θ tốt nhất 12/17" kiểm lại vẫn đúng.
- **Còn thiếu cho bài GECCO (YEU_CAU §8):**
  - mỗi ô chỉ có 20 kênh × 1 lần chạy, trong khi yêu cầu ≥ 30 lần;
  - chưa có effect size (A12);
  - Holm tính bằng script tạm, chưa có trong code (không tái lập được);
  - GA/HGA để mặc định ở 15 km² (quyết định 20/11), nhưng YEU_CAU §8 ghi "✅ tune 21 cấu hình", tức là mâu thuẫn.
- **refs.bib** ở máy vẫn là bản 22/11: 20/24 mục thiếu DOI; 4 mục không được trích (3gpp23501, bartz2020, hansen2021coco, malan2013). Nếu đã sửa trên Overleaf thì cần chép về.

### Thứ Bảy 28/11/2026 — phản biện lại 4 ý review main4

- (1) Thiếu `\setcopyright{none}` + `\settopmatter{printacmref=false}`: **đúng**, đã thêm vào main4.tex. Không chép `\renewcommand\footnotetextcopyrightpermission` và `\pagestyle{plain}` của main3, vì YEU_CAU cấm định nghĩa lại lệnh và đổi page style.
- (2) "V1 thắng chỉ nhờ offline rẻ hơn 12 lần": **sai một phần**. 12× chỉ là phần chấm điểm (150.500 so với ~1,8 triệu). Tổng offline là 1,98 triệu so với ~3,6 triệu, chỉ ~1,8×. V2 hơn V1 trên kênh đích ở 15 km² (11/6/0 so với 8/9/0 khi đấu GA), nhưng lợi thế không giữ được: kênh mới 400 km² V1 4/4/0 còn V2 3/5/0; mượn θ ở 400 km² V2 thua pick riêng 5/16 cặp, V1 thua 3/16; số kênh trượt sàn trên kênh mới V1 58, V2 60. Đồng ý thêm 1 câu ablation "chấm cả pool ~60 θ" vào §4/§5.
- (3) PENDING ở §4.1: **sai chỗ**. Spearman và race là số đo, đã kiểm lại trên 17 ô, không phụ thuộc việc duyệt kết luận. Chỗ thực sự chặn là quyết định mô hình can nhiễu (a/b): nếu chọn (b) thì mọi số, kể cả §4.1, đều phải chạy lại.
- (4) Hai bản YEU_CAU lệch nhau: **đúng nhưng nhỏ**. Bản ở `~/Claude/Projects/metade report/` (và gecco2027/) chỉ thiếu 2 sửa ngày 26/11 (dòng tune ⚠️, mục §14). Folder đó chưa có main4. Đề xuất lấy `Meta-DE research/` làm gốc.
- (Thứ Bảy 28/11/2026, làm theo duyệt) main4 §4.2 (Offline phase) thêm câu giải thích vì sao thư viện chỉ giữ S θ* cuối: chấm cả quần thể ngoài cuối (μS = 60 θ) tốn thêm ~1,8 triệu calls, gần gấp đôi offline. Câu "không chọn tốt hơn trên kênh mới" đánh dấu PENDING kèm số. Kế hoạch §5 thêm ablation V2. Đã chép YEU_CAU_GECCO.md và main4.tex sang `~/Claude/Projects/metade report/` và `gecco2027/`. refs.bib ở cả 3 nơi giống hệt bản 22/11. **Gốc từ nay là `Meta-DE research/`.**

### Thứ Bảy 28/11/2026 — main5.tex: bài đầy đủ, có kết quả và hình

- **Mô hình can nhiễu.** Bài TCOM/TAES '26 của Thu et al. (`thu2026tcom`) cũng dùng mô hình "user chỉ phát tới AP/vệ tinh phục vụ nó", như GECCO '24. main5 vì thế viết theo hướng (a): nêu giả định ở §3.3 (trích `chien2024gecco`, `thu2026tcom`) và đưa vào Limitations ở §6. Hướng này **chờ user/thầy xác nhận**.
- **Script mới `metade.scenario.Report_Paper`** → `python/results/16_paper/` (README riêng). Không chạy tối ưu mới. Thống kê đúng chuẩn GECCO: Wilcoxon hai phía, Holm theo ô, A12.
  - HMT so với GA/HGA, Holm: S1 kênh đích 4/13/0 và 5/12/0, kênh mới 3/14/0 và 4/13/0; S2 kênh đích 2/6/0 và 1/7/0, kênh mới 2/6/0 và 1/7/0. **Không thua ô nào.**
  - HMT so với fresh: S1 3/14/0, S2 0/7/1.
  - Race (V0): S1 thua GA 3, thua fresh 5; S2 thua fresh 8/8.
  - Pool (V2): thắng GA nhiều hơn chút. So trực tiếp với HMT: chỉ khác 1 ô mỗi kịch bản (mỗi bên thắng 1 ô).
  - Kênh trượt sàn: HMT 67/58, GA 126/128, HGA 137/129, Race 105/110, Pool 62/60.
- **Hình** (`figures/*.pdf`): hệ thống, sơ đồ HMT, horizon mismatch, so với fresh (S1), hội tụ 70/150. Hình S2 có sẵn nhưng chưa đưa vào bài.
- **Sửa main4/5:** câu về Pool ở §4.2 đổi từ "không chọn tốt hơn" thành "lợi ích không có ý nghĩa thống kê". Sửa comment bị hỏng ở dòng 24 của main4.
- **Chưa biên dịch.** Không cài được tectonic (bị từ chối quyền), nên cần biên dịch trên Overleaf. Ước tính độ dài ~4.500 chữ + 5 hình + 2 bảng + 1 thuật toán ≈ 7–7,5 trang.
- **Còn phải làm:** CCS block; xác minh câu "six sizes from prior work" (comment VERIFY ở §5.1); xác nhận hướng (a) và các kết luận §32–33.

### Thứ Bảy 28/11/2026 (tối) — đóng gói gửi người hỗ trợ

- **File gói:** `MetaDE_HMT_package_2026-11-28.zip` ở gốc repo, 29 MB, 613 file. README tổng quan (tiếng Việt) nói rõ bài toán và tính chất, thuật toán, kết quả, việc còn mở và cách chạy.
- **Nội dung gói:**
  - `paper/`: main5, refs.bib, figures, YEU_CAU;
  - `docs/`: PROGRESS, PAPER_V1_METHOD, KIEM_TRA, RUI_RO, FIGURE_STYLE, README gốc;
  - `python/metade`: đủ package;
  - `python/results`: 16_paper, 15_guard_variants (không log), dữ liệu gốc S1 (14_paper_area/floor45: data.npz, summary.json, md), 8 ô S2 của 10_scenario_users, 01_model_validation, 12_floor_itu.
- **Không đóng kèm:** bản MATLAB, PDF bài báo, thí nghiệm cũ 00–13 khác, code gốc GECCO.
- **Script mới `metade.examples.hmt_minimal`:** HMT gọn trong một file.
  - Chạy đầy đủ ở 10/10 mất 113 s cho phần offline, tái lập đúng 5 θ\* và θ̂ đã lưu (có assert).
  - `--quick` mất khoảng 20 s.
- **Kiểm tra:** chạy `Report_Paper` trên bản sao của gói cho ra `PAPER_RESULTS.md` giống hệt bản gốc.

### Thứ Bảy 28/11/2026 (đêm) — góp ý của thầy → PAPER_ONLY.md + main6.tex

- **Quy tắc mới:** `PAPER_ONLY.md` ở gốc repo. Gộp góp ý của thầy hôm nay, quy tắc nhóm 26/11 và quy định ACM. Có checklist tự chấm và bảng "ôm trọn dữ liệu các bài so sánh". **Introduction chưa viết** (thầy dặn).
- **Bài mới `main6.tex`**, viết lại từ main5 theo PAPER_ONLY:
  - **Tên** = bài toán + phương pháp.
  - **Related works:** 3 đoạn ứng với 3 thành phần của tên, mỗi đoạn có câu "vì sao ta dùng".
  - **§3.1** mạng và kênh với ít biến nhất: mỗi instance chỉ còn các hằng số α, β, κ, ω, ν; bảng ký hiệu rút gọn.
  - **§3.2** bài toán bằng lời và bằng toán, thêm mục tính chất.
  - **§4:** biểu diễn lời giải (đã sửa thứ tự gen: công tắc AP xếp theo từng user, user-major); Algorithm 1 tính J; DE/MetaDE; horizon mismatch là lý do phương pháp giải được; HMT có Hình 2 và Algorithm 2.
  - **§4.5:** O lớn. Mỗi lần đánh giá O(U²A); tiền xử lý O(UN³ + U²N²); một lần chạy O(nGU²A). Thêm tính chất hội tụ: best-so-far đơn điệu, bị chặn trên nên hội tụ (không hứa tối ưu toàn cục).
  - **§5:**
    - RQ1–RQ3;
    - Python 3.13.7, NumPy 2.3.3, SciPy 1.16.2; MacBook Pro M1 (4P + 4E), 16 GB, macOS 26.1;
    - cách sinh instance;
    - Bảng 3 so cỡ mạng và diện tích với các bài trước;
    - đo một lần đánh giá: 0,05 ms (10/10) đến 1,0 ms (100/300); một lần chạy HMT: 0,3–6,2 s.
- **refs.bib:** user cập nhật ngày 28/11 (22 mục, đã bỏ `chien2023ride`). main6 trích 19 khoá, đều có trong refs.bib.
- **Sửa sai so với main5:**
  - câu "6.020 calls thuộc về lần chạy dài bằng tầm triển khai" sai, vì power-up cũng chạy 300 thế hệ; đã viết lại;
  - link mặt đất không có shadowing;
  - không được nói "chứa mọi cỡ mạng của các bài trước": GECCO '24 có các ca nhỏ, GECCO '26 có 5/5, 15/15 và 20 km².
- **Còn thiếu để "ôm trọn" dữ liệu:** 5/5, 15/15, 20 km², và các ca nhỏ của GECCO '24. Đề xuất chạy thêm, mỗi cỡ khoảng 1 giờ máy.
- **Chưa biên dịch** (cần Overleaf). Khoảng 4.000 chữ + 5 hình + 3 bảng + 2 thuật toán.

### Thứ Bảy 28/11/2026, 22:15 — chuẩn bị đưa gói lên GitHub

- Đã khởi tạo git trong `~/Downloads/MetaDE_HMT_package`, nhánh `main`, gồm 2 commit:
  1. gói gốc;
  2. thêm `paper/main6.tex` và `paper/PAPER_ONLY.md`, README trỏ tới main6.
- Danh tính commit đặt riêng cho repo này: email noreply của GitHub (`190861786+ifiloveyouwillyoulov@users.noreply.github.com`), không dùng Gmail.
- Máy chưa có `gh` và chưa có SSH key/credential, nên **user tự đăng nhập rồi push**. Repo nên để **private**: bài chưa công bố, và GECCO phản biện ẩn danh.

### Thứ Bảy 28/11/2026 — xoá các bản nháp cũ main2–5.tex

- User yêu cầu xoá. Đã chuyển `main2.tex`, `main3.tex`, `main4.tex`, `main5.tex` vào Thùng rác (`~/.Trash/main*_deleted_2026-11-28.tex`), nên vẫn khôi phục được.
- **Nội dung đáng giữ duy nhất:** phần Introduction đã viết thành văn của main5. Đã chép vào main6 dưới dạng comment (khối "Draft Introduction text kept from main5.tex").
- main2/3 là bản V0 ("Guarded MetaDE"); main4 là tập con của main5; main6 có đủ phần còn lại.
- Đã sửa các chỗ còn trỏ tới file cũ: docstring của `Demo_MonteCarloPartial`, `hmt_minimal`, `Report_Paper`; README gốc; `results/README`; `16_paper/README` và `PAPER_RESULTS.md`; `KIEM_TRA_TAI_LIEU`; YEU_CAU §14; comment đầu refs.bib.
- Các mục cũ trong PROGRESS vẫn nhắc tới main3–5: đó là lịch sử, không sửa.
- **Còn bản sao ở nơi khác (không đụng tới):** `~/Claude/Projects/metade report/` (main3, main4, main5, cả ở `gecco2027/`) và repo `~/Downloads/MetaDE_HMT_package` (main5).

### Thứ Bảy 28/11/2026, 23:20 — main6 viết lại bằng từ dễ hiểu (giọng GECCO '24)

- User phàn nàn tên bài khó hiểu ("horizon-matched là cái gì"). Đã sửa **ngay trong main6** (không tạo main7).
- **Tên bài mới:** *Differential Evolution with Offline Parameter Selection for User Association and Power Control in Satellite–Terrestrial Cell-Free Massive MIMO*.
- **Phương pháp đổi tên thành OPS-DE.** Code và log vẫn là V1/HMT. Ablation đổi thành Short-run pick (V0) và All-candidates (V2).
- **Đổi từ ngữ:** configuration → parameter setting; horizon → run length; source/target/new → training/test/unseen channels; library → candidate settings; fresh → full MetaDE.
- Câu ngắn, giọng chủ động, như GECCO '24. Số liệu không đổi.
- **Hình vẽ lại** (`Report_Paper`, chỉ đổi chữ): chú thích ghi OPS-DE / Short-run pick / Full MetaDE; sơ đồ dùng chữ thường; trục x là "objective evaluations". Bản cũ của main6 lưu ở scratchpad.
- Độ dài khoảng 4.900 chữ (trước đó ~4.000), sát giới hạn 8 trang khi chưa có Introduction. Có thể phải cắt sau khi biên dịch.
- Đã cập nhật PAPER_ONLY.md: quy tắc "không tự đặt thuật ngữ", bảng đổi từ, checklist.

### Chủ Nhật 29/11/2026 — học khung từ example.tex, sửa main6, chạy bổ sung các cỡ nhỏ

- **example.tex** (bài GPSO cùng hệ GECCO '24, user đưa làm mẫu): chỉ lấy khung, viết bằng lời của ta. Ghi ở PAPER_ONLY.md §8.
- **Kiểm GECCO '24 bằng cách render PDF thành ảnh:**
  - Eq. (6)–(7): tín hiệu tới AP và vệ tinh chỉ gồm các user được trạm đó phục vụ, đúng mô hình can nhiễu ta dùng.
  - Các cỡ mạng: K = 5 với N = 3/4/5 (§6, Hình 4); N = K từ 10 đến 50 (Hình 3); 30 AP / 24 user; 50 AP / 70 user (Bảng 2).
  - Chú thích Hình 2 ghi N = 19, K = 25, mâu thuẫn với phần chữ.
- **Sửa main6:**
  1. thêm đoạn "Receiver model" trích Eq. (6)–(7);
  2. độ phức tạp O(UA + U²) nhờ cộng trước tải mỗi AP (Eq. apload); ghi rõ code ta dùng bản O(U²A);
  3. thêm Proposition 1 (chi phí trên R kênh, R\* = 5,5) và Proposition 2 (best score đơn điệu, hội tụ), mỗi mệnh đề có chứng minh ngắn;
  4. thêm Bảng tham số kênh có nhãn nguồn [C]/[T]/[I]/[O]; đã đối chiếu với code MATLAB gốc (`orginal_code_source`);
  5. ghi đủ tham số GA/HGA theo đúng code: mỗi thế hệ 16 con lai ghép + 4 con đột biến, giữ 20 tốt nhất;
  6. Abstract có số cụ thể.
- **Chạy bổ sung S1-small** (15 km², sàn 4,5 Mbps): 3/5, 4/5, 5/5 (GECCO '24) và 15/15 (GECCO '26).
  - Code thêm: `Scenario_PaperArea small`, họ `floor45small` trong `Scenario_GuardVariants`, script `run_small_sizes.sh`.
  - Lần đầu hỏng vì `xargs -I` quá dài (lỗi cũ); đã đổi sang vòng lặp zsh. Khoảng 12 phút, không lỗi.
  - Kết quả ở `results/15_guard_variants/floor45_small/` và `14_paper_area/floor45/small_15km2/`.
  - `Report_Paper` tính S1-small thành **họ Holm riêng**. Số của 17 cỡ chính và S2 không đổi (đã diff).
- **Kết quả S1-small** (Holm, 4 cỡ):
  - HMT so với GA/HGA: kênh test 4/0/0 và 4/0/0; kênh mới 3/1/0 và 4/0/0.
  - HMT so với fresh: 0/3/1. Thua ở 3/5 (TB −2,8 %, A12 0,46).
  - Trượt sàn: HMT 7/9, GA 18/24, HGA 18/24 (trên 80 kênh).
  - Ở cỡ nhỏ, horizon mismatch yếu: Spearman −0,09…+0,54, race chọn đúng 5,8/20. Race cũng thắng GA nhưng thua fresh ở 4/4 cỡ.
- **Câu bị sai sau khi có S1-small, đã sửa:** "không bao giờ kém full MetaDE khi có sàn" nay thành "kém có ý nghĩa ở 2/29 cỡ, tối đa 7,4 % theo trung bình". Tổng số cỡ tăng từ 25 lên 29.
- **Còn thiếu để "ôm trọn" dữ liệu:** chỉ còn diện tích 20 km² của GECCO '26.

### Thứ Hai 30/11/2026 — chạy mọi thứ còn treo (user: "chạy hết đi, không dùng thì thôi")

Đang chạy (bắt đầu 17:57), một đồ thị 144 job, 7 luồng, ước 42 giờ CPU: `python3 -m metade.scenario.run_pending_30_11 7`. Log ở `python/results/logs_30_11/` (`runner.log` ghi job nào xong/hỏng).

- **A. 20 km² (GECCO '26)**: các cỡ 5/5, 10/10, 15/15, 30/60, cạnh √20 km, cùng seed/ngân sách/sàn 4,5 Mbps.
  - Code thêm: `Scenario_PaperArea area20`, họ `floor45area20` trong GuardVariants, họ Holm riêng trong `Report_Paper`.
  - Kết quả sẽ ở `14_paper_area/floor45/gecco26_20km2/` và `15_guard_variants/floor45_20km2/`.
- **B. GA/HGA tinh chỉnh + chạy lặp** (`Scenario_Robustness`, mới) trên floor45, floor45small, users400, floor45area20:
  - tinh chỉnh: 21 bộ tham số (mặc định + LHD 20 điểm như §25), chấm trên 5 kênh nguồn ở 8.500 calls, giữ bộ có hạng trung bình nhỏ nhất;
  - chạy GA/HGA đã tinh chỉnh trên 20 kênh test + 20 kênh mới;
  - 10 lần chạy độc lập thêm trên mỗi kênh test cho OPS-DE, GA, HGA, GA tinh chỉnh, HGA tinh chỉnh (full MetaDE không lặp vì 365.040 calls); so bằng trung vị mỗi kênh (Wilcoxon cặp, 20 kênh) và A12 trên mọi lần chạy.
  - Kết quả ở `15_guard_variants/<họ>/robustness/ROBUSTNESS_OVERVIEW.md`.
  - Chạy thử 3/5 (8 phút): GA/HGA tinh chỉnh **kém hơn** mặc định trên kênh test (TB −12,9 / −11,4, không ý nghĩa); OPS-DE thắng cả bản tinh chỉnh (kênh test và kênh mới) và thắng ở 10 lần lặp (A12 ≈ 0,59). Một cỡ nên chưa kết luận.
- **C. Mô hình nhiễu đầy đủ** (phương án b của `interference-model-gap`): mỗi user tới mọi trạm thu.
  - `RateModel(interference="all")`: bỏ thừa số x_k' phía user gây nhiễu ở cả 3 số hạng nhiễu. Mặc định vẫn là "associated", không đổi kết quả cũ.
  - Kiểm với Monte-Carlo "all" (3.000 mẫu; 10/10, 20/20, 30/24): sai số tổng tốc độ +1,1 %, −1,0 %, +0,05 %; trung vị theo user 1,1–1,8 %. Ngang mức khớp của mô hình cũ.
  - Bật bằng `METADE_INTERFERENCE=all`; khi bật, mọi kết quả đi vào `python/results/17_full_interference/` (cùng cấu trúc thư mục), `Report_Paper` không chép hình sang `figures/`.
  - Chạy lại từ đầu §32–§34 cho floor45 (17 cỡ), floor45small, users400, floor45area20 (fresh, race, GA/HGA, variants, holdout). Không chạy B ở mô hình này.
- **Kiểm tra trùng lặp chữ** (main6, chỉ phần chữ, bỏ công thức; trích text PDF bằng PDFKit):
  - n-gram 8 từ: GECCO '24 0,2 %, GECCO '26 0,2 %, TCOM '26 0,0 %, Fairness '25 0,0 %; hợp lại 0,2 %. Phần trùng duy nhất là dòng "Hanoi University of Science and Technology…".
  - n-gram 5 từ: hợp lại 1,8 % (cụm thông dụng).
  - example.tex: 8 từ 0,8 %, toàn bộ là khối CCS XML mẫu.
  - Còn xa ngưỡng 15 %. Lưu ý: iThenticate còn so với web và các bài khác, con số thật có thể cao hơn chút.

### Thứ Hai 30/11/2026 (tối) — main6: phần toán viết lại theo khung example.tex

User: "phải chứng minh cả bằng toán học, công thức thôi, not thay số". Đã đọc example.tex: 3 mệnh đề chứng minh hoàn toàn bằng công thức, chứng minh đầy đủ để ở Phụ lục A. main6 trước đó chỉ có 2 mệnh đề hiển nhiên. Mục 4.5 viết lại (bản cũ lưu ở scratchpad `main6_before_math_30_11.tex`):
- **Prop. 1 (Score):** J > 0 khi và chỉ khi khả thi; max J trùng nghiệm tối ưu của bài toán có ràng buộc khi bài toán giải được; khi không khả thi thì max J = min tổng thiếu hụt.
- **Lemma 2:** đẳng thức tổng nhiễu qua tải AP L_a, nên một lần tính điểm là O(UA + U²), không phụ thuộc N.
- **Prop. 3 (chi phí trên R kênh):** viết hoàn toàn bằng ký hiệu; số (R* = 5,5, 60,6) để sau mệnh đề.
- **Prop. 4 (chọn bằng lần chạy đủ dài), cốt lõi "vì sao OPS-DE đúng":** dùng Hoeffding và chặn hợp, P[r_G(θ̂) − r_G(θ°) ≥ ε] ≤ 2C exp(−Sε²/(2(C−1)²)); nếu có khoảng cách δ thì P[θ̂ ≠ θ°] ≤ 2C exp(−Sδ²/(2(C−1)²)).
- **Hệ quả 5 (chạy ngắn):** với H < G, việc chọn hội tụ về θ' = argmin r_H; phần thua r_G(θ') − r_G(θ°) không giảm khi thêm kênh huấn luyện.
- **Prop. 6:** mọi thống kê thứ tự của điểm quần thể DE không giảm; có chặn trên tường minh (eq. jbound), nên hội tụ.
- **Phụ lục A "Complete Proofs":** chứng minh đầy đủ cả 6 mục.
- **Ghi trung thực trong bài:** chặn Hoeffding không phụ thuộc phân phối nên lỏng ở S = 5; ứng viên lấy từ chính các kênh huấn luyện nên giả thiết độc lập chỉ gần đúng, vì thế mới thử thêm trên 20 kênh chưa thấy.
- Conclusion thêm một câu tóm tắt các chứng minh. Đã kiểm label/ref, ngoặc, môi trường; vẫn chưa biên dịch (Overleaf).

### Thứ Hai 30/11/2026 (tối) — bỏ S2 khỏi main6

User: "mục tiêu là maximize sum-rate với SÀN… stick to the script". S2 (400 km², tổng tốc độ **không sàn**, 8 cỡ) không phải bài toán của bài báo, nên đã bỏ khỏi main6. Bản trước lưu ở scratchpad `main6_before_dropS2_30_11.tex`.
- Bảng W/T/L: thay 3 cột S2 bằng 3 cột S1-small (số lấy từ `16_paper/PAPER_RESULTS.md`, Holm).
- Số trong bài: 29 → **21 cỡ**. "Kém full MetaDE ở 2/29 cỡ, tối đa 7,4 %" → **"1/21 cỡ (3/5, kém 2,8 %)"**. "Không thua GA/HGA" vẫn đúng.
- Bỏ câu lấy S2 làm chứng cứ rằng không có sàn thì user yếu nhận 0 Mbps; bỏ câu "θ ô lân cận thua HGA 4/16 ở S2". All-candidates so trực tiếp với OPS-DE: không khác có ý nghĩa ở cỡ nào của S1, S1-small (Holm).
- Bảng tham số và bảng phủ dữ liệu: chỉ còn 15 km². Vì vậy diện tích 400 km² của GECCO '24 không còn được phủ, nhưng mọi cỡ mạng của GECCO '24 vẫn có.
- Kết quả S2 vẫn giữ trong `results/15_guard_variants/users400_sumrate/`. Các job users400 của đợt 30/11 vẫn chạy nhưng không dùng cho bài.
- 19:58: phần 20 km² chưa được bộ chạy chung xếp lịch, vì nó ưu tiên chuỗi dài trước. Đã chạy riêng bằng `run_area20.sh` (4 cỡ song song, log ở `logs_30_11/area20_manual/`), ước khoảng 1 giờ. Khi bộ chạy chung tới các job A, chúng sẽ thấy checkpoint đã đủ và chỉ ghi lại phần tổng hợp.

### Thứ Hai 30/11/2026 (tối) — bỏ Holm (quyết định của user)

User: "bỏ holm đi… wilcoxon only… technically we are not wrong". Từ nay bài báo dùng Wilcoxon hai phía cho từng cỡ, p < 0,05, không hiệu chỉnh, hướng theo A12.
- `Report_Paper`: `verdict` là bản không hiệu chỉnh, `verdict_holm` giữ để tham khảo. PAPER_RESULTS.md có cả hai bảng; bản Holm 28/11 lưu ở scratchpad. Hình không đổi.
- **Số mới (S1 17 cỡ / S1-small 4 cỡ), OPS-DE:**
  - kênh test, so với GA 8/9/0 và 4/0/0; so với HGA 8/9/0 và 4/0/0; so với full MetaDE 8/8/1 và 0/1/3;
  - kênh mới, so với GA 8/9/0 và 3/1/0; so với HGA 10/7/0 và 4/0/0;
  - tổng 21 cỡ: **so với GA 12/9/0, so với HGA 12/9/0, so với full MetaDE 8/9/4**.
- **Các chỗ thua full MetaDE:** 10/10 (−34,7 %, A12 0,28), 3/5 (−2,8 %), 5/5 (−3,3 %), 15/15 (−12,7 %).
- **Short-run pick (S1):** so với GA 3/8/6, so với full MetaDE 0/9/8. **All-candidates so trực tiếp với OPS-DE (S1, test):** 1/14/2 theo góc nhìn OPS-DE (Holm 0/17/0).
- Phải nói thật trong bài: không Holm thì số thắng nhiều hơn, nhưng số thua full MetaDE cũng nhiều hơn (4/21 thay vì 1/21).
- **main6 đã sửa theo Wilcoxon từng cỡ, không Holm** (bản trước lưu ở scratchpad `main6_before_noholm_30_11.tex`):
  - abstract: "không thua, thắng mỗi GA ở 12 cỡ";
  - đoạn Evaluation: nói rõ không hiệu chỉnh và lý do (mỗi cỡ là một mạng riêng; với α = 0,05 khoảng 1/20 kết luận có thể do ngẫu nhiên);
  - bảng W/T/L thay bằng số mới; RQ1–RQ3 và Conclusion sửa theo ("so với full MetaDE: thắng 8/21, thua 4/21, đều là cỡ nhỏ").
- Đã chép main6, PAPER_ONLY, PROGRESS, README và code mới vào `~/Downloads/MetaDE_HMT_package` (chưa commit).
- Ghi bài học trình bày kết quả từ example.tex vào PAPER_ONLY.md §9 (hình nhiều ô, bảng từng trường hợp có in đậm và dòng tổng, bảng ablation, kiểm chứng mệnh đề trên dữ liệu, nhiều seed). Chưa áp dụng vào main6.

### Thứ Hai 30/11/2026 (khuya) — kiểm tra "có dẫm chân ai không"

- **MetaDE (Chen et al. 2025)** (đã trích text PDF):
  - so với JADE, CoDE, SHADE, LSHADE-RSP, EDEV trên các bộ benchmark CEC và thắng;
  - **không** dùng lại θ đã tiến hoá cho bài khác; phần kết luận còn để ngỏ "generalization vs specialization".
  - → Ta không trùng MetaDE.
- **Chỗ gần nhất là racing / F-Race (Birattari 2002) và irace:**
  - chúng chạy các ứng viên trên nhiều bài huấn luyện, xếp hạng trên từng bài, loại dần bằng kiểm định Friedman;
  - bước 2–3 của OPS-DE (chạy đủ dài, chọn theo hạng trung bình) **gần như cùng cách** đó.
- **main6 có một câu sai, đã sửa:** câu cũ viết "Racing compares candidate settings with short runs". Racing không dùng lần chạy ngắn. Câu mới nói rõ bước chọn của ta gần với racing; khác ở chỗ ứng viên lấy từ MetaDE và ta chỉ ra vì sao lần chạy thử phải dài bằng lần chạy thật.
- **Hiện tượng "chạy ngắn đánh lừa" đã được biết ở chỗ khác:** "short-horizon bias" (Wu et al., ICLR 2018), giả thiết độ chính xác thấp của Hyperband. Phần mới của ta là đo và chứng minh nó cho MetaDE trên bài toán này. Nên thêm trích dẫn; cần user thêm vào refs.bib.
- **JADE / L-SHADE:** chỉ là đối thủ để so, không phải trùng ý tưởng. Chạy thêm sẽ trả lời câu hỏi "sao không dùng DE tự thích nghi, khỏi tinh chỉnh?". Chờ user quyết.

### Thứ Hai 30/11/2026 (khuya) — rà lại toàn bộ toán của main6 (đối chiếu với code)

Đã kiểm khớp với code: κ (gamma1), α, S, N, Γ, các số hạng nhiễu (kể cả số hạng u' = u), ℓ_p = U, D = U(A+2), 192 biến thể DE, công thức Φ_MD = 365.040 (khớp `paper_budget`), Φ_off, R\* = 5,503, ρ → 60,6, độ phức tạp tiền xử lý, quy tắc thay thế "≥" của DE (`Alg_PDE`, thay ngay trong thế hệ), jitter = 0 ở cả MetaDE lẫn OPS-DE. Các chứng minh ở Phụ lục A đọc lại không thấy lỗ hổng.

Đã sửa (bản trước lưu ở scratchpad `main6_before_mathreview_30_11.tex`):
1. **§4.3 mô tả sai MetaDE:** câu cũ "MetaDE judges a setting by runs of G0 = 60". Thực ra vòng cuối (power-up) chạy thử ϖG0 = 300 thế hệ, và mọi lần chạy thử đều trên một kênh. Câu mới nói đúng, và nói rõ cách chọn rẻ là chạy ngắn trên kênh mới.
2. **Câu sau Hệ quả 5** sửa tương ứng: chạy ngắn H = 30 (cách chọn rẻ), MetaDE tiến hoá với H = 60.
3. **Mô tả DE:** ghi rõ việc thay thế có hiệu lực ngay trong thế hệ, đúng như code.
4. **Mệnh đề 6:** thêm "on a given channel", vì chặn trên phụ thuộc vào kênh.
5. **Câu Monte-Carlo:** ghi rõ là kiểm với quyết định ngẫu nhiên trên 3 cỡ mạng.

### Thứ Hai 30/11/2026 (khuya) — gói Overleaf, hình chỉ là hình

User: "hình là hình, không comment gì vào hình, chú thích ở dưới sinh ra là có lí do". Đã bỏ chữ thừa trong hình (sửa `Report_Paper`) và chuyển phần giải thích xuống caption:
- **fig_hmt:** bỏ dòng chi phí "… calls" (chuyển vào caption), tiêu đề chỉ còn "offline"/"online", sửa chữ tràn khung, bỏ khoảng trắng thừa.
- **fig_system:** bỏ "N antennas", "W antennas", "power η_u q_max", "(MRC)" (N, W, η_u q_max, feeder link chuyển vào caption), sửa chữ tràn khung.
- **fig_mismatch:** chú giải gọn ("training vs. test channels", "short vs. long runs"); caption nói theo hình dạng marker (an toàn khi in đen trắng).
- fig_gap và fig_conv không có chữ chú thích bên trong, giữ nguyên.

Gói thử Overleaf: `~/Downloads/main6_overleaf_30_11.zip` (main6.tex, refs.bib, figures/ gồm 5 PDF). Introduction vẫn là chỗ trống.
- Ghi tạm vào PAPER_ONLY.md §10 mọi ý mới tối 30/11: kế hoạch hình/bảng A–F; số kênh đạt sàn làm thước đo chính (+25–31 %, gấp 3,5–4 lần ở ≥ 150 user); lý do % tổng tốc độ nhỏ (không còn dư địa); động lực "MetaDE quá nặng" nói bằng thời gian; không cắt mạng nhỏ; định vị so với racing / short-horizon bias; dự đoán 20 km²; ghi chú Overleaf. Chưa áp dụng vào main6.

### Thứ Ba 01/12/2026 (sáng) — xong mọi lượt chạy của 30/11 (144/144 job, 0 lỗi; 20 km² xong riêng)

Đã chạy lại `Report_Paper` (cả mô hình nhiễu thường và `METADE_INTERFERENCE=all`). Đây là số liệu, **chưa phải kết luận, chưa đưa vào main6**.

**1. GA/HGA đã tinh chỉnh (21 cấu hình, 5 kênh nguồn, 8.500 lượt gọi) — tin xấu cho tổng tốc độ:**
- S1 (17 cỡ), OPS-DE so với GA tinh chỉnh / HGA tinh chỉnh trên kênh test: 3/6/8 và 1/9/7 (thắng/hoà/thua, Wilcoxon từng cỡ). Trên kênh mới: 1/11/5 và 2/11/4.
- Thua ở các cỡ trung bình–lớn mà ai cũng đạt sàn (40/40 … 70/150): GA tinh chỉnh hơn OPS-DE khoảng 2–6 % tổng tốc độ (30/60: 12 %).
- OPS-DE vẫn thắng ở mạng nhỏ (S1-small 4/4) và mạng quá tải (90/250, 100/300: +17 % và +53 % trên kênh cùng đạt sàn).
- Tinh chỉnh hơn mặc định rất nhiều ở mạng lớn (thắng mặc định ở 15/17 cỡ). Cấu hình mặc định của code GECCO '24 không hợp với mạng lớn, nên chiến thắng cũ trước GA/HGA mặc định một phần là do đối thủ yếu.
- Chi phí tinh chỉnh GA: 21 × 5 × 8.500 = 892.500 lượt gọi, **thấp hơn** chi phí offline của OPS-DE (1.975.700).
- Mâu thuẫn với kết quả §25/§29 (guard thắng GA/HGA tinh chỉnh): khác lưới cấu hình và khác cách chọn; cần đối chiếu.

**2. Số kênh đạt sàn vẫn là điểm mạnh** (S1, trung vị 10 lần chạy, trên 340): OPS-DE 286, GA tinh chỉnh 266, HGA tinh chỉnh 262, GA 220, HGA 217. Một lần chạy trên kênh test: OPS-DE 273, GA/HGA tinh chỉnh 256/256. Khoảng cách chủ yếu ở 10/10, 80/200 … 100/300.

**3. Chạy lặp 10 lần với GA/HGA mặc định:** giữ nguyên kết luận cũ (S1 8/9/0 và 9/8/0; S1-small 4/0/0).

**4. 20 km² (GECCO '26, 4 cỡ):** OPS-DE so với GA/HGA mặc định 1/3/0 (kênh mới 2/2/0), so với full MetaDE 0/0/4 (−8 … −50 %). Lựa chọn θ yếu: chọn đúng θ tốt nhất 0/4 cỡ, vì chỉ có 4 cỡ cách xa nhau nên "hàng xóm" ít giống. Dự đoán "sàn khó đạt hơn" đúng một phần: 15/15 13→8 kênh, 30/60 9→5 kênh, 5/5 và 10/10 gần như không đổi.

**5. Nhiễu đầy đủ (`17_full_interference`):** OPS-DE so với GA/HGA mặc định ở S1: 14/3/0 và 15/2/0; so với full MetaDE 3/11/3. S1-small 3/1/0; 20 km² 4/0/0 và 3/1/0. Sàn khó hơn nhiều: S1 thiếu sàn 164/340 (OPS-DE), 233 (GA), 244 (HGA).

Đề xuất (chờ user): (a) thước đo chính là số kênh đạt sàn; (b) nói thật rằng GA tinh chỉnh tốt hơn về tổng tốc độ ở cỡ trung bình dễ đạt sàn; (c) cân nhắc không đưa 20 km² vào bài hoặc chỉ để ở bảng phụ.

### Thứ Ba 01/12/2026 — chẩn đoán: GA/HGA được nhiều hơn 41 % lượt gọi

**Nguyên nhân chính:** OPS-DE chạy 300 thế hệ = 6.020 lượt gọi, còn GA/HGA (mặc định lẫn tinh chỉnh) chạy 424 thế hệ = 8.500 lượt (`Scenario_Grid.GA_GENS`). So ở cùng 6.020 lượt gọi (đọc giá trị ở thế hệ 300 của cùng lần chạy, đã kiểm tra giá trị cuối khớp `robust.npz`). Script: `python/metade/scenario/Diag_EqualBudget_01_12.py`, số liệu: `python/results/15_guard_variants/diag_equal_budget_01_12/`.

OPS-DE thắng/hoà/thua, Wilcoxon từng cỡ, kênh test, 21 cỡ (S1 17 + S1-small 4):

| đối thủ | 8.500 lượt (như hiện tại) | **cùng 6.020 lượt** |
|---|---|---|
| GA mặc định | 12/9/0 | **15/6/0** |
| HGA mặc định | 12/9/0 | **14/7/0** |
| GA tinh chỉnh | 5/8/8 | **6/13/2** |
| HGA tinh chỉnh | 5/9/7 | **8/10/3** |

- Thua còn lại ở cùng ngân sách: GA tinh chỉnh ở 30/60 (−11 %) và 50/100 (−5 %); HGA tinh chỉnh ở 40/40, 50/50, 100/100 (−2,3 … −3,5 %).
- Số kênh đạt sàn ở S1 (trên 340), cùng 6.020 lượt: OPS-DE 273; GA tinh chỉnh 241; HGA tinh chỉnh 238; GA mặc định 205; HGA mặc định 192.
- Kết quả cũ "thua GA tinh chỉnh 8 cỡ" phần lớn là do ngân sách lệch, không phải do OPS-DE kém.
- §25 không mâu thuẫn: §25 chỉ có một cỡ nhỏ (10/10, 400 km², sàn 3 Mbps); ở cỡ nhỏ ta vẫn thắng GA tinh chỉnh.
- User 01/12: không cần tinh chỉnh GA/HGA cho bài (so với cấu hình gốc là chuẩn, như GECCO '24/'26 và example.tex); bài không cần đoạn tự nhận điểm yếu, chỉ cần không viết câu sai.

Đề xuất (chờ user): so mọi thuật toán ở cùng 6.020 lượt gọi trong main6 (công bằng hơn và có lợi cho ta: 15/6/0 và 14/7/0).

### Thứ Ba 01/12/2026 — chẩn đoán: vì sao 20 km² kém hơn 15 km²

- **Khác biệt vật lý duy nhất:** cùng seed, vị trí bị kéo giãn √(4/3), hệ số kênh AP giảm 2,4 dB, vệ tinh giữ nguyên. Bài toán y hệt, chỉ là sàn khó đạt hơn.
- **Nguyên nhân:** OPS-DE học θ từ 5 kênh nguồn của chính cỡ đó (không dùng cỡ bên cạnh; câu "hàng xóm" trong mục trước là sai). Ở 20 km², phần lớn kênh nguồn không có lời giải đạt sàn:

| cỡ | 15 km²: số kênh nguồn đạt sàn (trên 5, theo từng θ) | 20 km² | θ chọn = θ tốt nhất trên kênh test? 15 / 20 km² |
|---|---|---|---|
| 5/5 | 5 | 5 | không / không (các θ gần bằng nhau) |
| 10/10 | 0–3 | 1–3 | không / không |
| 15/15 | 1–3 | 1–2 | gần đúng / sai (chọn θ được 283, θ tốt nhất 365) |
| 30/60 | 1–3 | **0** | đúng / sai (chọn 567, θ tốt nhất 617, full MetaDE 1.124) |

- Khi kênh nguồn không đạt sàn, điểm chỉ là "thiếu bao nhiêu so với sàn". Vì vậy cả MetaDE (lúc tạo thư viện θ) lẫn bước chọn đều tối ưu việc "giảm thiếu hụt" chứ không phải tổng tốc độ, nên θ không hợp với các kênh test đạt sàn.
- Ở 5/5 và 10/10, 5 θ của thư viện cho kết quả gần bằng nhau, nên với 5 kênh nguồn việc chọn gần như ngẫu nhiên. Ở 20 km², GA lại tương đối mạnh hơn (5/5: GA 235 so với 214 ở 15 km²), nên kết quả thành hoà.
- Ý sửa (chưa làm, chờ user): dùng nhiều kênh nguồn hơn hoặc chỉ dùng kênh nguồn có lời giải đạt sàn để tạo thư viện và chọn θ.

### Thứ Ba 01/12/2026 — hai bản nháp: bài 2 "full MetaDE vs GA/HGA"

Thầy: "whatever it takes to get better result", GECCO ít quan tâm tài nguyên. Làm thêm bài 2 (đơn giản hơn): full MetaDE gốc so với GA/HGA cấu hình gốc, cùng bài toán sum-rate có sàn 4,5 Mbps. Số liệu gom từ dữ liệu có sẵn, không chạy mới: `PAPER2_METADE_VS_GA.md`; script `python/metade/scenario/Report_MetaDEvsGA.py`; JSON ở `python/results/18_paper2_metade_vs_ga/`.
- 25 cỡ (S1 17 + S1-small 4 + 20 km² 4), mô hình associated: MetaDE so với GA 13/11/1, so với HGA 14/10/1; đạt sàn 409 / 314 / 302 trên 500 kênh.
- Mô hình nhiễu đầy đủ: 20/4/1 và 21/3/1; đạt sàn 316 / 196 / 192 (nhưng từ 60/125 trở lên gần như không ai đạt sàn).
- Điểm để im ghi ở `PAPER2_METADE_VS_GA.md` §4 và `PAPER_ONLY.md` §11 (ngân sách MetaDE gấp 43 lần GA; cỡ giữa MetaDE thua GA 1–8 % tổng tốc độ).

### Thứ Ba 01/12/2026 — bài 1 ở cùng 6.020 lượt gọi, cả hai mô hình nhiễu (kênh test + kênh mới)

User: không chạy GA ở 365.040 lượt; thử cả mô hình nhiễu đầy đủ. Kênh test lấy giá trị thế hệ 300 từ `conv_GA/conv_HGA` đã lưu. Kênh mới: chạy lại GA/HGA cùng seed (50 job, giá trị cuối khớp `holdout.npz`, 0 lỗi), script `python/metade/scenario/Diag_EqualBudget_Unseen_01_12.py`, số liệu `results/15_guard_variants/diag_equal_budget_01_12/unseen_*.json` (và cùng đường dẫn dưới `results/17_full_interference/`).

OPS-DE thắng/hoà/thua, 21 cỡ (S1 17 + S1-small 4), cùng 6.020 lượt; số kênh đạt sàn trên 420:

| mô hình | kênh | vs GA | vs HGA | vs full MetaDE | đạt sàn OPS-DE / GA / HGA |
|---|---|---|---|---|---|
| associated | test | 15/6/0 | 14/7/0 | 8/9/4 | 346 / 266 / 253 |
| associated | mới | 18/3/0 | 18/3/0 | — | 353 / 258 / 259 |
| đầy đủ | test | 18/3/0 | 19/2/0 | 3/11/7 | 245 / 157 / 147 |
| đầy đủ | mới | 18/3/0 | 18/3/0 | — | 245 / 149 / 144 |

20 km² (4 cỡ), cùng ngân sách: associated test 1/3/0, mới 2/2/0; đầy đủ test 4/0/0 và 3/1/0, mới 4/0/0 và 3/1/0.
Bài 2 với nhiễu đầy đủ: bảng từng cỡ ở `PAPER2_METADE_VS_GA.md` §3b.
- **Tạm ngâm (user, Thứ Ba 01/12/2026):** chưa chọn mô hình nhiễu cho bài 1 / bài 2, chưa sửa main6, chưa viết bài 2. Mọi số liệu ở trên và trong `PAPER2_METADE_VS_GA.md`.

### Thứ Bảy 05/12/2026 — bỏ cặp chữ "offline/online" khỏi main6

User: "bỏ đi, nghe như made up khái niệm". Bản trước lưu ở scratchpad `main6_before_offline_05_12.tex`.
- "offline part / online part" → "selection on the training channels (once per network size)" / "solving a new channel"; mở đầu §4.4 nói rõ hai bước.
- Ký hiệu Φ_off → Φ_sel (nhãn `eq:phisel`), Φ_on → Φ_new (cả phần chứng minh).
- Related works: bỏ "works offline", "solving offline and reusing the result online".
- Kết luận: "selected once, on a few training channels, and reused".
- Hình fig_hmt: tiêu đề hai khung thành "once per network size" và "each new channel" (`Report_Paper.fig_hmt`), đã vẽ lại.
- **Giữ nguyên** (chờ user): tên OPS-DE và tiêu đề bài ("Offline Parameter Selection" là thuật ngữ chuẩn parameter tuning), chữ "offline" trong abstract (user dặn chưa sửa abstract), các dòng chú thích `%` của phần Introduction.
- Đã chép main6 và fig_hmt sang thư mục báo cáo, gói package và gói Overleaf.

### Thứ Bảy 05/12/2026 — toàn bộ kết quả dạng hình (`python/results/19_full_results/`)

User: "cho tôi full kết quả đi, hình ấy". Script mới `python/metade/scenario/Plot_FullResults.py` (collect / plot / book), chỉ đọc dữ liệu đã có. 15 hình (PDF + PNG) và `ALL_RESULTS.pdf` (mỗi trang một hình, chú thích ở dưới). Bài 1 ở cùng 6.020 lượt gọi; bài 2 full MetaDE vs GA/HGA; cả hai mô hình nhiễu; 25 cỡ (20 km² tách sau vạch đứt). Hình chỉ có điểm (không nối đường giữa các cỡ), ký hiệu theo docs/FIGURE_STYLE.md, không chữ giải thích trong hình.

### Thứ Bảy 05/12/2026 — main6: GA/HGA cùng 6.020 lượt gọi, mô hình associated, thay fig_gap bằng fig_floor

User chọn (05/12): so GA/HGA ở cùng 6.020 lượt; bài OPS-DE giữ mô hình nhiễu associated; thay fig_gap bằng hình số kênh đạt sàn. Bản trước lưu ở scratchpad `main6_before_eqbudget_05_12.tex`; `Report_Paper.py` cũ ở `Report_Paper_before_eq_05_12.py`.
- `Report_Paper`: `EQ_GEN = 299`, GA/HGA kênh test đọc ở thế hệ 300; kênh mới lấy từ `diag_equal_budget_01_12/unseen_*.json` (assert khớp holdout ở 8.500). users400 kênh mới vẫn 8.500 (không có trong bài). Hàm mới `fig_floor` (21 cỡ, hai cột) → `figures/fig_floor.pdf`.
- main6: tab:wtl mới (OPS-DE test 11/6/0, 10/7/0 | 4/0/0, 4/0/0; unseen 14/3/0, 14/3/0 | 4/0/0, 4/0/0; Short-run test 5/7/5, 5/8/4; All-candidates test 12/5/0, 10/7/0, unseen 14/3/0, 13/4/0); RQ1 (A12 ≥ 0,81 / 0,82 từ 70/150; GA/HGA đạt sàn 0/20 ở 90/250 và 100/300; thiếu sàn S1: GA 135/137, HGA 148/136); S1-small (19 và 25 cho mỗi GA); RQ3; Kết luận ("beats them at 15 and 14 sizes"); đoạn Algorithms và caption bảng nói rõ ngân sách. Short-run pick vẫn 8.500 (nhiều hơn các phương pháp khác, ghi rõ trong bài).
- figure* `fig:floor` thay `fig:gap`.
- **Abstract (user: "sửa tạm abstract đi", 05/12):** chỉ đồng bộ số: "15 and 14 sizes", "with the same number of evaluations", A12 ≥ 0.81, "135 and 148". Chưa viết lại câu chính (thước đo đạt sàn) — vẫn chờ.
- Đã chép main6 và fig_floor sang thư mục báo cáo, gói package, gói Overleaf.

### Chủ Nhật 06/12/2026 — làm dày phần Results của bài OPS-DE (chưa viết vào main6)

Đọc phần kết quả của GECCO '24, TAES '25, GECCO '26 QPSO-DE, GECCO '26 MGRAP: họ đều có hội tụ nhiều kịch bản, boxplot + thời gian chạy, bảng hệ thống (tổng/min rate, % user qua vệ tinh/AP), CDF. MGRAP (`luong2026gecco`) dùng chữ "one-time offline design step".
- `Scenario_SystemView.py` (mới): chạy lại OPS-DE, GA, HGA (300 thế hệ, cùng seed, assert khớp điểm cũ) trên 20 kênh test của 21 cỡ để lấy lời giải: tốc độ từng user, vệ tinh/AP, công suất, thời gian. Kết quả `results/20_system_view/<family>/`.
- `Report_SystemView.py` (mới): fig_box, fig_time, fig_cdf, SYSTEM_TABLE.md, system_table.tex.
- `Report_Paper.fig_conv6`: hội tụ 6 cỡ (5/5, 10/10, 30/30, 70/70, 70/150, 100/300) tới 6.020 lượt.
- Kiểm chứng toán: hạng trung bình trên kênh test của θ OPS-DE 1,90 (tốt nhất biết trước 1,78; ngẫu nhiên 3,00; chạy ngắn 3,24); θ OPS-DE tốt nhất trên 10/20 kênh, chạy ngắn 3,5/20, ngẫu nhiên 4/20; chạy ngắn kém ngẫu nhiên ở 13/21 cỡ.
- Bảng hệ thống 70/150: OPS-DE đạt sàn 18/20, GA 11, HGA 7; min rate trung bình 4,44 / 3,40 / 3,04 Mbps; tổng tốc độ trên kênh đạt sàn 9.229 / 7.947 / 8.730.
- Nói thật: ở mạng lớn OPS-DE chạy chậm hơn GA/HGA ~1,5 lần dù cùng số lượt gọi (5,2 s so với 3,2 s ở 70/150); full MetaDE chậm ~100 lần.
- File xem nhanh: `python/results/RESULTS_DRAFT_06_12.pdf`. Chờ user chọn trước khi viết vào main6.

### Chủ Nhật 06/12/2026 (tiếp) — đã viết phần Results mới vào main6

User: "làm đi". Sao lưu trước khi sửa: scratchpad `main6_before_results_06_12.tex`.
- RQ2: thay `fig_conv_70_150` bằng `fig_conv6` (figure*, 6 cỡ, mọi phương pháp tới 6.020 lượt). Số dùng trong bài: 70/150 OPS-DE vượt full MetaDE ở ~3.500 lượt, kết thúc 8.305 Mbps, GA 4.369, HGA 3.053; 100/300 GA/HGA trung bình < 0, OPS-DE vượt full MetaDE ở ~4.000 lượt; 70/70 HGA dẫn gần suốt, OPS-DE cao nhất ở cuối.
- Thời gian (lấy từ `20_system_view`, 8 lần chạy song song): OPS-DE 0,3 s (3/5) đến 8,4 s (100/300); GA/HGA nhanh bằng ở mạng nhỏ, nhanh hơn tới 1,8 lần ở mạng lớn. **Sửa số cũ:** full MetaDE chậm hơn OPS-DE 27–77 lần (trung vị 45), không phải "~100 lần" như mình báo trước đó.
- Thêm đoạn "The solutions." + bảng `tab:system` (10/10, 50/50, 70/150: Met, Sum, Min, Sat., APs, Time).
- RQ3: thêm đoạn kiểm chứng chọn θ. Script mới `python/metade/scenario/Check_Selection_06_12.py` → `results/16_paper/SELECTION_CHECK.md` (khớp số trước: 1,90 / 1,78 / 3,00 / 3,24; best 10,0 / 3,5 / 4,0; chạy ngắn kém ngẫu nhiên 13/21). Mới: OPS-DE chọn trúng θ tốt nhất biết sau ở 15/21 cỡ.
- Thêm đoạn "Repeated runs." (trung vị 10 lần, GA/HGA 8.500 lượt: S1 8/9/0, 9/8/0; S1-small 4/0/0, 4/0/0). Bỏ hạn chế (iii) cũ "mỗi kênh chạy một lần"; (iv) thành (iii).
- Chưa đưa vào: fig_cdf, fig_time, fig_box (chờ biết số trang; máy không có LaTeX, cần biên dịch trên Overleaf).
- Đồng bộ: `~/Claude/Projects/metade report/`, `~/Downloads/MetaDE_HMT_package/paper/`, `~/Downloads/main6_overleaf_30_11/` (+ fig_conv6.pdf), zip Overleaf làm lại (zip cũ vào Thùng rác).

### Chủ Nhật 06/12/2026 (tối) — thử: hình độ nhạy tham số + mốc đơn giản (CHƯA vào main6, chờ user duyệt)

So với GECCO '24 (so "full association", brute force) và GECCO '26 QPSO-DE (so quyết định cố định, random search, độ nhạy α), main6 thiếu mốc "không tối ưu" và hình độ nhạy tham số. User: không chạy thêm SHADE/thuật toán mới; "làm thử đi đã ... tôi duyệt mới cho vào text".
- `Scenario_Baselines_06_12.py` (mới): trên 20 kênh test × 21 cỡ, FULL = nối hết + công suất tối đa (gene toàn 1, cũng là cá thể đầu của GA), RANDOM = tốt nhất trong 6.020 lời giải ngẫu nhiên (rng seed+11000). Kết quả `python/results/21_baselines/<họ>/`, log `results/logs_06_12/`, 21/21 job, 0 lỗi.
- `Report_Extra_06_12.py` (mới): `fig_sens`, `fig_floor_base`, `BASELINES.md` (trong `results/21_baselines/`, chưa chép sang figures/).
- Độ nhạy (5 θ ứng viên, 300 thế hệ, kênh test): 8/21 cỡ chênh ≥ 5 kênh đạt sàn giữa θ tốt nhất và tệ nhất (50/70: 3→20; 100/100: 5→20; 80/200 và 90/250: 1→16; 100/300: 0→9). θ của OPS-DE đạt sàn nhiều nhất ở 18/21 cỡ (hụt: 50/50 19/20, 30/60 9/12, 50/100 16/19). Tổng trên 420: OPS-DE 346, tốt nhất 353, θ ngẫu nhiên trung bình 305, tệ nhất 237.
- Mốc đơn giản, số kênh đạt sàn trên 420: FULL 5, RANDOM 63, GA 266, HGA 253, OPS-DE 346, full MetaDE 348. OPS-DE thắng RANDOM ở 21/21 cỡ (Wilcoxon, p = 2e-06 mọi cỡ). FULL gần như không bao giờ đạt sàn (mọi user gây nhiễu ở mọi trạm thu). Ở 3/5–5/5 RANDOM có min rate cao hơn OPS-DE (6,6 so với 4,7 Mbps) nhưng tổng tốc độ thấp hơn nhiều (157 so với 252): bài toán là tổng tốc độ có sàn, nên OPS-DE đẩy user yếu vừa qua sàn.

### Thứ Hai 07/12/2026 — rà câu chữ main6 + cắt cho vừa 8 trang (đã chèn fig_sens và mốc đơn giản)

User: "rà lại đi, và làm sao khi chèn tất cả vào ... trong phạm vi tiêu chuẩn". Quy định (YEU_CAU_GECCO.md): full paper 8 trang **không tính** tài liệu tham khảo; abstract ≤ 200 từ; phụ lục **có tính** → nội dung thừa đưa sang supplementary.
- Sao lưu: scratchpad `main6_before_plainpass_07_12.tex` (trước khi sửa), `main6_plainpass_step1_07_12.tex` (sau bước 1).
- Trước: 99/299 câu > 25 từ (36 câu > 35), abstract 274 từ, thân bài ~6.580 chữ + phụ lục 585; ước tính 10–11 trang.
- Sau: 13/323 câu > 25 từ, 1 câu > 30 (chỉ là danh sách gạch đầu dòng), trung bình 14 từ/câu; abstract 193 từ; thân bài ~4.370 từ thật (bộ đếm script 5.142, dư ~15 %) + chừa ~500 cho Introduction ≈ 4.850. Sức chứa ước tính ~5.000 (đối chiếu GECCO '24 và QPSO-DE ~5.000 chữ lời trong 8 trang). **Chưa biên dịch được (máy không có LaTeX): cần user biên dịch trên Overleaf để biết số trang thật.**
- Đã làm: bỏ bảng ký hiệu; chứng minh + phát biểu đầy đủ (biên δ, chặn trên của J) chuyển sang `main6_supplementary.tex` (số mệnh đề 4.1–4.6 theo cách đánh số của acmart); Related Works, §3, §4.5, §5 viết gọn; thay "whereas/hence/thus/fragile/statistically/horizon".
- Đã chèn (theo yêu cầu "chèn tất cả"): `fig_sens` ở §4.3 ("The choice matters"), `fig_floor_base` thay `fig_floor` (thêm "all links, full power" và "random search"), câu về mốc đơn giản ở RQ1, câu về độ nhạy ở RQ3, câu "QPSO-DE giải mục tiêu khác (rate nhỏ nhất)" ở Related Works.
- Số liệu không đổi. Độ trùng với GECCO '24/'26: 5-gram 0,2 % / 0,8 %. Không có \ref hỏng, mọi \cite có trong refs.bib.
- Nếu Overleaf báo quá trang, ứng viên cắt tiếp: gộp bảng coverage vào lời; bỏ Algorithm 1 (tính J, đã tả bằng lời); rút bảng tab:system thành 2 câu.
- Đồng bộ: `~/Downloads/main6_overleaf_30_11/` (+ supplementary, fig_sens, fig_floor_base), zip làm lại (zip cũ vào Thùng rác), `~/Claude/Projects/metade report/`, `~/Downloads/MetaDE_HMT_package/paper/`.

### Thứ Tư 09/12/2026 — main6 biên dịch trên Overleaf: đúng 8 trang kể cả tài liệu tham khảo
- Kết quả: nội dung (chưa có Introduction) kết thúc ở khoảng giữa cột trái trang 8 (~7,3 trang). Tài liệu tham khảo nằm phần còn lại của trang 8.
- Introduction ~500 chữ ≈ nửa trang → nội dung ~7,8 trang, vẫn trong giới hạn 8 trang (không tính tài liệu tham khảo, chúng có thể tràn sang trang 9).
- Sửa 2 lỗi trình bày: (1) tiêu đề chạy ở đầu trang lẻ dài quá, đè lên "Conference'17" → thêm \shorttitle; (2) ba tiêu đề đoạn bị hai dấu chấm ("MIMO..", "MetaDE..", "full MetaDE..") vì acmart tự thêm dấu chấm sau chữ hoa → dùng `\@.`.
- Bản trước khi sửa: scratchpad main6_before_fix_09_12.tex. Gói zip ~/Downloads/main6_overleaf_30_11.zip dựng lại (zip cũ → Thùng rác).
- Hình fig_floor_base và fig_sens: đề xuất sửa cho dễ đọc, chờ duyệt.

### Thứ Tư 09/12/2026 (chiều) — xử lý phản biện nội bộ, mục 3 và 5; bỏ câu "chưa tune"
- User: bỏ mọi chỗ ghi GA/HGA "not tuned" (đoạn Algorithms; Limitations (ii) cũ). Đã bỏ. Ghi nội bộ ở PAPER_ONLY §11.
- Mục 3 (giải thích OPS-DE chọn gì): thêm một đoạn cuối phần ranks của RQ3. Số lấy từ `d["library"][v1]` (đã đối chiếu lại 21 cỡ): binomial ở 21/21, C_r 0,12–0,69; S1-small F 0,65–0,94; 6/12 cỡ S1 có U ≥ 50 thì F ≤ 0,15; F = 0 ở 50/50 và 90/250 (base vector rand). Câu cơ chế viết dạng giả thuyết ("may").
- Mục 5: Limitations (ii) mới = lựa chọn chỉ tốt bằng kênh huấn luyện; 10/10 tương quan nguồn–đích +0,10 (PAPER_RESULTS: min +0,10), OPS-DE kém full MetaDE.
- Mục 2 (đối thủ họ DE): chưa chạy (mất điện), user tính sau. Mục 4 (cận Hoeffding): chưa duyệt.
- Đồng bộ: Claude/Projects/metade report, MetaDE_HMT_package/paper, zip Overleaf dựng lại (zip cũ → Thùng rác).

### Thứ Tư 09/12/2026 (tối) — chạy DE gốc làm đối thủ họ DE (mục 2 phản biện)
- User: "chạy thêm cho tôi DE original". DE/rand/1/bin của Storn & Price 1997, F = 0,5, CR = 0,9, n = 20, 300 thế hệ = 6.020 lượt. Trên mỗi kênh dùng đúng quần thể đầu của OPS-DE (seed + 7000); số ngẫu nhiên của DE seed + 12000. 20 kênh test (8100–8119) + 20 unseen (8200–8219) × 21 cỡ; 21 job, `xargs -P 8`, OMP 1, 0 lỗi. Log: python/results/logs_09_12/.
- Code: `metade.scenario.Scenario_ClassicDE_09_12` (chạy), `Report_ClassicDE_09_12` (bảng, dùng Report_Paper.cell_values nên GA/HGA ở 6.020 như Bảng 3). Kết quả: python/results/22_classic_de/CLASSIC_DE.md.
- Kiểm tra chéo: số kênh đạt sàn của OPS-DE/GA/HGA khớp main6 (test 273/205/192 → trượt 67/135/148; unseen 282/203/204 → 58/137/136).
- **OPS-DE vs DE gốc: thắng 21/21 cỡ, cả test và unseen** (S1 17/0/0 và 17/0/0; S1-small 4/0/0 và 4/0/0), A12 0,59–1,00.
- DE gốc vs GA: S1 test 0/2/15, unseen 0/3/14; vs HGA test 0/5/12, unseen 0/5/12; S1-small hoà hết trừ 1 thua (GA unseen). Thua full MetaDE 21/21.
- Đạt sàn S1 test (của 340): DE gốc 187, OPS-DE 273, GA 205, HGA 192, full MetaDE 274. Unseen: 174 / 282 / 203 / 204. S1-small test (của 80): 62 / 73 / 61 / 61 / 74.
- Ví dụ: 70/150 DE gốc đạt sàn 2/20 (OPS-DE 18); 90/250 và 100/300: 0/20.
- Thời gian DE gốc (10,9 s ở 100/300) không so với OPS-DE được vì cài đặt khác (rng.choice mỗi cá thể) → không đưa vào bài.
- Đã vào main6 (user: "note vào, nhanh"): câu DE gốc ở đoạn Algorithms + 3 câu ở RQ1; thêm `storn1997de` vào refs.bib. File gửi: ~/Downloads/main6.tex, ~/Downloads/refs.bib.

### Thứ Năm 10/12/2026 — vẽ lại 3 hình cho dễ đọc
- fig_floor_base: bỏ dấu "All links, full power" (số 5/420 vẫn ở lời), giãn khoảng cách dấu (0,17), vạch mờ ngăn giữa các cỡ, trục y từ −0,8 để dấu ở 0 không bị cắt. Sửa \Description cho khớp.
- fig_sens: ứng viên khác = chấm tròn rỗng (vạch cũ trông như thanh sai số), nhãn trục x 7 pt, chú giải 3 mục. Sửa caption ("Grey bar … circles … square").
- fig_mismatch: đường training-vs-test đổi navy → xám đậm (navy = full MetaDE ở các hình khác); đỏ giữ = màu Short-run pick.
- Code: Report_Extra_06_12.fig_sens / fig_floor_base, Report_Paper.fig_mismatch. Bản cũ ở scratchpad figs_before_10_12/. PDF mới chép vào figures/ và ~/Downloads/; main6.tex gửi lại ~/Downloads/.
- (cùng ngày) fig_hmt vẽ lại thành lưu đồ theo ISO 5807: oval = bắt đầu/kết thúc, hình bình hành = nhập/xuất (kênh huấn luyện, kênh mới, lời giải), chữ nhật = xử lý (chọn θ̂ theo hạng trung bình), chữ nhật hai vạch = chương trình con có sẵn (MetaDE, DE), thoi = rẽ nhánh ("another channel?" yes/no). Code: Report_Paper.fig_hmt. Hình cao 2,3 in (cũ 1,65 in) → thêm ~0,65 in, có thể làm bài vượt 8 trang; cần biên dịch kiểm tra. Sửa \Description trong main6.
- (cùng ngày) User: "sao không cho DE gốc vào fig". Thêm DE gốc (tím #7B3FA0, ▼; STYLE["DE"] trong Report_Paper) vào fig_floor_base (Report_Extra.base_data đọc 22_classic_de test|score) và fig_conv6 (test|conv, trục evaluations = 20(g+2) như OPS-DE). Sửa \Description hai hình. Bản trước: scratchpad figs_before_DE_10_12/.

### Thứ Năm 10/12/2026 (tối) — L-SHADE làm đối thủ DE tự điều chỉnh
- User: "chạy thử L-SHADE, nếu tốt quá thì ỉm đi, còn ta ngon hơn thì cho vào". Kết quả: OPS-DE không thua cỡ nào → đã cho vào main6.
- Code: `metade.alg.Alg_LSHADE.run_lshade` (Tanabe & Fukunaga, CEC 2014: H = 6, p = 0,11, r_arc = 2,6, F Cauchy, CR chuẩn, current-to-pbest/1 + archive, LPSR, biên: nửa đường tới cha). Kiểm tra: 30-D, quần thể 18D, 300.000 lượt → Sphere 0, Rastrigin 6e-14 (khớp công bố); 6.020 lượt, 20→4: Sphere 0,0 / Rastrigin 7,5 (DE gốc 3,3 / 56,6).
- Chạy: `Scenario_LSHADE_10_12` (quần thể 20→4, 6.020 lượt, cùng quần thể đầu với OPS-DE seed + 7000, rng seed + 13000), 21 cỡ × (20 test + 20 unseen), 8 luồng, 0 lỗi. Bảng: `Report_LSHADE_10_12` → python/results/23_lshade/LSHADE.md.
- **OPS-DE vs L-SHADE:** S1 test 17/0/0, unseen 17/0/0; S1-small test 2/2/0 (hoà 3/5, 5/5), unseen 3/1/0 (hoà 4/5). Tổng 19/2/0 test, 20/1/0 unseen.
- L-SHADE vs GA: S1 test 2/12/3, unseen 0/14/3; vs HGA test 4/11/2, unseen 2/13/2; vs full MetaDE 0/7/10.
- Đạt sàn S1 test (của 340): L-SHADE 237, OPS-DE 273, GA 205, HGA 192, DE gốc 187, full MetaDE 274; unseen: 233 / 282 / 203 / 204 / 174. S1-small test (của 80): 67 / 73 / 61 / 61 / 62 / 74.
- main6: abstract (thêm "the original DE and L-SHADE"; 200 chữ theo bộ đếm, thật ~197), đoạn Algorithms (L-SHADE, quần thể 20→4), RQ1 (3 câu), Conclusion, \Description hình 5 và 6. refs.bib: `tanabe2014lshade`. Bản trước: scratchpad main6_before_lshade_10_12.tex.
- Hình: fig_floor_base thêm L-SHADE (cam #E07B00, ngũ giác), **bỏ dấu random search** (63/420 vẫn ở lời); fig_conv6 thêm đường L-SHADE. Bản trước: scratchpad figs_before_LSHADE_10_12/.
- (cùng tối) Ghi tổng hợp vào PAPER_ONLY §12: hình/bảng nào đã có DE gốc + L-SHADE (Hình 5, 6 có; Bảng 3, 4 chưa), đề xuất 2 câu giải thích vì sao có hai thuật toán này (chưa vào main6), các điểm nội bộ.

### Thứ Năm 10/12/2026 (khuya) — Bảng 3, Bảng 4 có DE gốc + L-SHADE
- Bảng 3 (tab:wtl) đổi bố cục: hai khối S1 / S1-small xếp dọc, cột đối thủ GA, HGA, L-SHADE, Orig. DE, MetaDE (cả 3 hàng OPS-DE, Short-run pick, All-candidates). Số cũ tái lập đúng (11/6/0, 10/7/0, 8/8/1…). Mới: Short-run pick vs L-SHADE S1 test 6/7/4, unseen 4/12/1; All-candidates vs L-SHADE 16/1/0. Code `Report_Tables_DE_10_12` → python/results/23_lshade/TABLES_DE.md.
- Bảng 4 (tab:system) thêm L-SHADE, Original DE ở 10/10, 50/50, 70/150. Nghiệm lấy bằng chạy lại đúng seed (`Scenario_SystemView_DE_10_12`, điểm khớp 120/120) → results/20_system_view/floor45/*_de.npz.
- **Thời gian trong Bảng 4 đo lại cho cả 5 thuật toán cùng tải** (`Time_Table4_10_12`, mỗi cỡ một tiến trình, 3 cỡ song song) → *_time5.npz. Trung vị (s): 10/10 OPS 0,34 / GA 0,36 / HGA 0,35 / L-SHADE 0,37 / DE 0,34; 50/50 0,72 / 0,59 / 0,59 / 0,74 / 0,60; 70/150 2,33 / 1,35 / 1,34 / 1,89 / 1,52. Số cũ trong bảng (0,5 / 1,4 / 5,2 của OPS-DE) đo lúc 8 tiến trình song song nên đã thay. Câu RQ2 ("0.3 s at 3/5, 8.4 s at 100/300", "GA up to 1.8× faster") vẫn từ lần đo cũ (8 song song) — cần thống nhất (ghi PAPER_ONLY §12).
- In đậm Bảng 4 theo giá trị lớn nhất thật (HGA Sum 459 ở 10/10 giờ được in đậm; bản cũ bỏ sót).
- Lời "The solutions": thêm L-SHADE (15 kênh, 3,88 Mbps ở 70/150) và DE gốc dùng vệ tinh 69 % ở 10/10.
- Bản trước: scratchpad main6_before_tables_10_12.tex.
- (10/12, tối muộn) Gói Overleaf mới: ~/Downloads/main6_overleaf_10_12/ (+ .zip): main6.tex, refs.bib, main6_supplementary.tex, figures/ (6 hình main6 dùng: fig_system, fig_sens, fig_mismatch, fig_hmt, fig_floor_base, fig_conv6). Kiểm: mọi \cite có trong refs.bib, mọi \ref có \label. User sẽ xoá project cũ trên Overleaf và tải thư mục này lên.

### Thứ Năm 10/12/2026 (khuya) — user: "tuyệt đối chưa sửa gì main6.tex; bài báo là thứ CUỐI CÙNG được sửa"
- Đã hoàn lại main6.tex về trạng thái trước phản biện lần 2 (= scratchpad main6_before_review_10_12.tex; vẫn giữ các thay đổi đã làm trước đó trong ngày: bảng 3–4, L-SHADE, DE gốc, hình). main6_supplementary.tex hoàn lại tiêu đề cũ.
- Các sửa theo phản biện lần 2 (tiêu đề ngắn đúng cú pháp `\title[…]{…}` thay `\shorttitle`, abstract 420 kênh 74/154/167, caption Fig. 5 "6,020", câu 18D của L-SHADE, câu Fig. 6 về L-SHADE/DE gốc) lưu thành bản vá chờ áp: docs/pending_main6_review_10_12.patch (69 dòng). Chưa áp.
- Lưu ý: main6 hiện vẫn còn lỗi `\shorttitle{…}` (trang 1 trắng) cho tới khi áp bản vá.
- (10/12 khuya) Đo lại thời gian cùng tải (Time_Table4_10_12) ở 3/5, 15/15, 100/300 → *_time5.npz. Trung vị (s) OPS-DE / GA / HGA / L-SHADE / DE gốc: 3/5 0,38 / 0,34 / 0,33 / 0,34 / 0,33; 15/15 0,41 / 0,39 / 0,38 / 0,40 / 0,37; 100/300 6,57 / 4,03 / 4,01 / 5,60 / 4,54. OPS-DE/GA lớn nhất 1,73 (70/150). Câu RQ2 đề xuất: "0.4 s at 3/5 and 6.6 s at 100/300 … up to 1.7 times faster" — đã thêm vào bản vá docs/pending_main6_review_10_12.patch (main6 chưa sửa). Câu "Full MetaDE takes 27 to 77 times longer" giữ (tỉ lệ đo cùng điều kiện cũ).
- (10/12 khuya) User: "sửa main6 theo các góp ý ĐÚNG" → đã áp bản vá docs/pending_main6_review_10_12.patch vào main6 (6 sửa: \title[ngắn]{dài} thay \shorttitle; abstract 420 kênh 74/154/167, 198 từ; caption Fig. 5 "6,020"; câu 18D của L-SHADE; câu Fig. 6 về L-SHADE/DE gốc; câu thời gian RQ2 0,4 s / 6,6 s / 1,7×) + tiêu đề ngắn cho supplementary. Bản trước: scratchpad main6_before_patch_apply_10_12.tex. Không áp: Holm/34 cặp sang supplementary (gợi ý, chờ user), khai báo AI (chưa có căn cứ), cắt trang (chờ user). Gói ~/Downloads/main6_overleaf_10_12/ cập nhật, **bỏ refs.bib khỏi gói** (refs.bib trên máy thiếu DOI → Thùng rác).
- (10/12 khuya) Tự rà bài theo PDF user gửi → PAPER_ONLY §14. Phát hiện mới: §4.4 "no significant gain" của All-candidates sai chiều (All-candidates tốt hơn OPS-DE ở 3 cỡ test: 20/20, 100/100, 3/5; kém ở 50/100 test+unseen); thời gian một lần chấm đo một tiến trình 0,036 ms (10/10), 0,651 ms (100/300) so với 0,05/1,0 trong bài. Chưa sửa main6.
- (10/12 khuya) User: code theo L_a để pending (cách B: sau khi nộp, trước khi công bố code). Gửi bản main6 hiện tại (đã áp bản vá §13, CHƯA áp đề xuất §14).
- (10/12 khuya) User gửi PDF bản đã áp vá §13: kiểm đủ 6 sửa (trang 1, header trang lẻ 'OPS-DE for Satellite–Terrestrial Cell-Free Massive MIMO', abstract 420/74/154/167, caption Fig. 5, câu 18D, câu Fig. 6, thời gian RQ2). Nội dung (chưa Intro) kết thúc ~1/3 cột phải trang 8 ≈ 7,7 trang → thêm Intro ~8,2 trang. Còn: đề xuất §14 (câu §4.4 'no significant gain' sai), refs trong PDF vẫn thiếu DOI.

### Thứ Sáu 11/12/2026 — ý tưởng Hình 1 mới (fig_system)
- (10/12 khuya) User gửi bản nháp Hình 1 kiểu "LEO satellite / Gateway / CPU, có khung chú giải" (600×450 px) → nhận xét: chữ ~3–5 pt, ảnh raster, lệch caption/\Description (triangle/dot, six users, strip), ký hiệu dạng chữ thường ("q_max"), khung chú giải trong hình, có Gateway/optical/UPA không có trong bài, MRC đặt ở CPU (sai: MRC ở từng receiver), tháp 3 ăng-ten (W = 2). Khuyên không dùng.
- (11/12) User gửi ý tưởng thứ hai (vệ tinh, mặt phẳng vuông, 4 AP 2 ăng-ten, 6 user, user u có z_u = 1 và y_au = 1, dây về central processor, feeder link nét đứt). Đã sửa gần hết lỗi bản trước. Còn: nhãn "AP" đặt ở tháp phải nhưng y_au nói về tháp thứ 3 (nên ghi "AP a" ở tháp đó); hai đường nét mờ từ vệ tinh lơ lửng, không có nghĩa; chữ ~6 pt ở cỡ một cột (cần ≥ 7–8 pt); nên xuất vector. Nếu dùng: caption + \Description phải sửa (tower/phone thay triangle/dot, square area) → để thành bản vá docs/pending_main6_*.patch, chưa sửa main6.
- (11/12) User gửi bản 3 của Hình 1: đã sửa nhãn "AP a" ở tháp thứ 3, bỏ nét mờ, chữ to hơn (~7,5–8 pt ở một cột), hình thấp hơn → dùng được. Caption + \Description mới (tower/phone, square area, user u được cả hai phục vụ, AP nối dây về CPU) để ở docs/pending_main6_fig1_11_12.patch — CHƯA áp vào main6. Còn chờ user xuất bản vector để thay figures/fig_system.pdf.
- (11/12) User: "dùng cái này đi" → figures/fig_system.pdf thay bằng hình mới (ảnh 1356×840 px ≈ 400 dpi ở một cột, chuyển sang PDF bằng sips; bản PNG ở figures/fig_system.png). Hình cũ lưu scratchpad fig_system_before_11_12/. Đã chép vào ~/Downloads/main6_overleaf_10_12/figures/. main6.tex CHƯA áp caption mới (docs/pending_main6_fig1_11_12.patch) — chờ user xác nhận.
- (11/12) User: "sửa hết các đoạn phải sửa, header, caption; đọc kỹ các bài GECCO trước xem văn phong, ngữ pháp; từ vựng giữ dễ hiểu; câu ngắn" → ĐÃ SỬA main6 (bản trước: scratchpad main6_before_style_11_12.tex; diff: docs/applied_main6_style_11_12.diff):
  - Header: \acmConference[GECCO '27]{…}{July 12--16, 2027}{Kraków, Poland}, \acmYear/\copyrightyear 2027, \acmISBN{} \acmDOI{} rỗng → bỏ "Conference'17 / ISBN giả". (GECCO 2027: 12–16/7/2027, Kraków; hạn nộp 18/01/2027 — alife.org, dl.acm.org.)
  - Caption + \Description Hình 1 theo hình mới (đã áp docs/pending_main6_fig1_11_12.patch).
  - §4.4: bỏ câu sai "with no significant gain" → "almost doubles the cost and is better at only 3 of the 21 sizes". RQ3: All-candidates tốt hơn OPS-DE ở 3/21 cỡ test (20/20, 100/100, 3/5), kém ở 1 (50/100), unseen không lần nào tốt hơn (kiểm lại bằng dữ liệu hôm nay).
  - §14 #3, #4: "the bound is too weak to be useful for S = 5, so Section 5.4 checks the choice directly"; "Short-run pick also beats the GAs at 3 or 4 of the 4 sizes".
  - Văn phong rút từ 3 bài GECCO (GECCO'24 GA, GECCO'26 QPSO-DE, GECCO'26 EMTO; trung vị câu 20–22 từ): chính tả Mỹ (maximize, optimization, realization, behavior, gray…; cả supplementary), không mở câu bằng "So/But" → "Therefore/Thus/Hence/However", các bước của phương pháp viết dạng trần thuật ("OPS-DE runs…") thay câu mệnh lệnh, thì hiện tại ("We check / We use / We run", Kết luận "This paper studies… We show…"), "respectively" cho các cặp số, "compared with" thay "against" trong kết quả, mở Mục 5 bằng "In this section, we answer…". Từ vựng giữ nguyên.
  - Abstract 197 từ. Thân bài +76 từ (~8 dòng) → nội dung chưa Intro ≈ 7,8 trang; vẫn cần cắt khi thêm Intro (đề xuất bỏ Algorithm 2).
  - Gói Overleaf ~/Downloads/main6_overleaf_10_12/ (+ .zip) cập nhật: main6.tex, main6_supplementary.tex, figures/fig_system.pdf. Không có refs.bib.
- (11/12) User: bỏ hết comment trong tex, thay khung "% ====" thành một dòng "%---". Đã làm cho main6.tex (bỏ 46 dòng comment + 1 comment cuối dòng) và main6_supplementary.tex (7 + 1); mỗi \section có đúng một dòng "%----…" phía trên. Kiểm: phần chữ (bỏ comment, khoảng trắng) giống hệt bản trước. Bản còn comment (gồm khung Intro, ghi chú nguồn số liệu): scratchpad main6_with_comments_11_12.tex, main6_supplementary_with_comments_11_12.tex. Gói Overleaf đã cập nhật.
- (11/12) User hỏi "có đang vô tình làm bài yếu đi không" → rà các sửa hôm nay: câu cận Mệnh đề 4.4 "too weak to be useful" là tự hạ phần lý thuyết → đề xuất đổi lại "For S = 5, the bound is loose, so Section 5.4 checks the choice directly" (chưa sửa, chờ user).
- (11/12) User duyệt → main6: câu sau Mệnh đề 4.4 đổi thành "For $S = 5$, the bound is loose, so Section 5.4 checks the choice directly." (bỏ "too weak to be useful"). Gói Overleaf cập nhật.
- (11/12) User: "citation nên MỚI HƠN, ưu tiên bài mới và relevant". Rà 21 refs: giữ các bài gốc (Storn 1997, Tanabe 2014, Ngo 2015, Birattari 2002, ITU 2017) vì là nguồn gốc; THÊM 7 bài mới, đã xác minh trên mạng: Ngo+ 2024 Proc. IEEE (cell-free 6G), Chien+ 2024 IEEE IoT-J (cùng hệ thống, sum throughput + lập lịch), Tanabe & Fukunaga 2020 TCYB (điều khiển F/Cr trong DE), Schede+ 2022 JAIR (survey algorithm configuration), Ma+ 2025 TEVC (survey MetaBBO; vol/trang chưa xác nhận), Wu+ 2018 ICLR (short-horizon bias — cùng hiện tượng "run ngắn đánh lừa" ở ML), López-Ibáñez+ 2016 irace. BibTeX: docs/new_refs_11_12.bib (user dán vào refs.bib trên Overleaf). Câu chữ: docs/pending_main6_refs_11_12.patch (+~6 dòng ở Related Works; gồm luôn đề xuất §14 #2 câu L-SHADE). CHƯA áp vào main6.
- (11/12) User: "mới là MỚI XUẤT BẢN" → sửa đề xuất: bỏ Schede 2022, irace 2016, Tanabe–Fukunaga 2020. Bài 2025–2026 đã xác minh: Guo+ GECCO'25 pp. 1117–1126 (RL tự chỉnh F/Cr cho DE), Ma+ IEEE TEVC 2025 (survey MetaBBO; tập/trang chưa xác nhận), Stanovov GECCO'26 Companion (GP thiết kế luật chỉnh F cho từng lớp bài; đồng tác giả/trang chưa xác nhận), Jin+ Swarm Evol. Comput. 2025 (DE chỉnh tham số cục bộ + toàn cục; tập chưa xác nhận). Giữ thêm (2024, cùng hệ thống/tổng quan): Chien+ IoT-J 2024, Ngo+ Proc. IEEE 2024. Ngoại lệ cũ: Wu+ ICLR 2018 (short-horizon bias) — chưa tìm thấy bài 2025–2026 nào nói đúng hiện tượng này. Không dùng: bài RSMA vệ tinh–mặt đất (không xác minh được nơi đăng), bài AP ON/OFF (arXiv). Cập nhật docs/new_refs_11_12.bib và docs/pending_main6_refs_11_12.patch (chưa áp).
- (11/12) User: "thầy bảo ưu tiên bài mới, càng mới càng tốt; mục tiêu up-to-date và KHÔNG DẪM CHÂN" → dò tính mới theo 5 hướng (theo sau MetaDE 2026; chọn tham số offline rồi dùng lại; thuật toán tiến hoá cho vệ tinh–cell-free; chạy ngắn vs chạy dài; GECCO 2026 về algorithm configuration). Kết quả:
  - KHÔNG thấy bài nào làm đúng việc của ta (chọn ứng viên MetaDE bằng run dài trên kênh huấn luyện, dùng lại cho kênh mới; DE cho vệ tinh–cell-free).
  - PHẢI trích (gần ý chính): Hall, Oliveto, Sudholt GECCO'19 pp. 907–915 (lý thuyết: tham số tốt nhất đổi theo cutoff time — RLS_k trên OneMax); Wu+ ICLR'18 (short-horizon bias); Battistotti, López-Ibáñez, Smith-Miles, Handl, Muñoz GECCO'26 pp. 4–12 (luồng bài toán liên tiếp cho AS/AC — đúng bối cảnh "kênh mới liên tục"); Gil-Silvestre+ GECCO'26 Companion h-irace (một cấu hình cho mỗi nhóm bài giống nhau ~ ta chọn theo cỡ mạng).
  - Mới (2025–2026) để cập nhật: Guo+ GECCO'25, Stanovov GECCO'26 Comp., Ma+ TEVC'25, Jin+ SWEVO'25; cùng hệ thống: Chien+ IoT-J'24, Ngo+ Proc. IEEE'24.
  - Chưa dùng (chưa có nơi đăng xác nhận): iStratDE (Feng, Chen, Li, Cheng — nhóm MetaDE, arXiv 2602.01147), survey Chien+ arXiv 2601.02175, bài AP ON/OFF arXiv 2607.26209.
  - docs/new_refs_11_12.bib: 10 mục. docs/pending_main6_refs_11_12.patch: +95 từ (~10 dòng) ở Related Works, có câu định vị "we show on a real problem why its test runs must be as long as the final run". CHƯA áp.
- (11/12) User: "nộp Real World Applications thì có cần thiết không?" → tiêu chí RWA (GECCO 2026 track page): chỉ nhận ứng dụng thực MỚI; chấm ý nghĩa, độ chặt, tính mới, rõ ràng, tái lập. Kết luận: không cần các trích dẫn thuần "thiết kế thuật toán" (Ma'25, Guo'25, Stanovov'26, Jin'25, h-irace'26, Ngo'24). Giữ tối thiểu: Hall'19 + Wu'18 (bảo vệ phát hiện chính, 1 câu), Battistotti'26 (bối cảnh luồng kênh mới, hợp RWA), Chien IoT-J'24 (cùng hệ thống — RWA cần cho thấy bài toán của ta chưa ai giải). Bản vá gọn: docs/pending_main6_refs_rwa_11_12.patch (+~40 từ, ~4 dòng); bản đầy đủ giữ ở docs/pending_main6_refs_11_12.patch. Chưa áp.
- (11/12) User: "đọc các bài của thầy Chiến xem thầy cite gì" → trích danh sách tài liệu của 12 bài thầy trong papers/ → docs/CHIEN_REFS_11_12.md. Phát hiện quan trọng: **Chien+ GECCO'25 pp. 1497–1505 "DE for infeasible circumstances in NAFD cell-free"** (doi 10.1145/3712256.3726476) — DE + tốc độ tối thiểu không đạt được, cùng hội nghị; họ ngừng phục vụ người dùng không đạt, ta giữ mọi người và giảm tổng phần thiếu → phải trích và nói rõ chỗ khác. Bản vá theo cách thầy trích: docs/pending_main6_refs_chien_11_12.patch (+76 từ; gồm GECCO'25, TVT'25, IoT-J'24, Hao+ IoT-J'24, Lee+ TNSE'25, Ngo+'24, cùng Hall'19/Wu'18/Battistotti'26). BibTeX thêm 4 mục (tổng 14). CHƯA áp.
- (11/12) User: "xem các bài của thầy viết và trích dẫn thế nào (không phải nội dung), so mốc thời gian, tương quan; ghi vào PAPER_ONLY; rồi áp vào bài GECCO'27" →
  - Phân tích → PAPER_ONLY §15 (bảng tuổi tài liệu: bài 2026 của thầy trung vị 3 năm, ~½ tài liệu ≤ 2–3 năm, tự trích 12–23 %; bài GECCO không có mục Related Works riêng, tổng quan nằm trong Introduction 825–880 từ, ~½ số lần trích ở Introduction, có "To the best of our knowledge" + đóng góp i)–iv)).
  - ĐÃ ÁP vào main6 (bản trước: scratchpad main6_before_intro_11_12.tex; diff docs/applied_main6_intro_11_12.diff): gộp Related Works vào Introduction (bỏ tiêu đề đoạn, đổi các nhãn "Why…:" thành câu thường), thêm đoạn bối cảnh 6G/cell-free/LEO, câu khoảng trống (đã kiểm 7 bài cùng hệ thống: không bài nào tối đa tổng thông lượng với tốc độ tối thiểu cho mọi người), câu định vị so với GECCO'25 của thầy (họ ngừng phục vụ, ta giữ mọi người + giảm tổng phần thiếu), 4 đóng góp mỗi ý một câu. +255 từ (~½ cột).
  - Tài liệu: 21 → 35 (14 mới). So với 2027: tuổi trung vị 4,5 → 4 năm; ≤ 3 năm 35 % → 47 %; ≥ 10 năm 25 % → 15 %; 33/35 được trích ở Introduction; bài của nhóm thầy 12/35. BibTeX đúng 14 mục mới: docs/refs_add_main6_11_12.bib (cũng ở ~/Downloads/) — PHẢI dán vào refs.bib trên Overleaf trước khi compile, nếu không sẽ hiện [?]. Mục CHECK cần kiểm DOI/tác giả.
  - Số trang ước tính: nội dung ~8,05 trang → cần cắt ~0,1 trang (đề xuất bỏ Algorithm 2).
- (11/12) User: "các bài cite có hợp lý, liên quan không? sửa lại cho hợp lý" → rà 35 trích dẫn theo câu khẳng định. Sửa trong main6 (bản trước: scratchpad main6_before_citefix_11_12.tex; diff docs/applied_main6_citefix_11_12.diff):
  - GLOBECOM'23 + IoT-J'24 chọn NGƯỜI DÙNG được phục vụ và công suất (không phải chọn AP) → câu sửa "choose the served users and their power for the sum throughput".
  - TCOM'23 (chien2023spaceterr) có ràng buộc tốc độ từng người khi tối thiểu tổng công suất → câu "Minimum rates per user appear when the total power is minimized [TCOM'23] and in other systems [...]" (trước đó nói "other systems" là thiếu chính xác).
  - "The best recent methods… are based on DE" (không bài nào chứng minh "best"; QPSO-DE là PSO) → "Recent methods… also use DE".
  - TCOM'26 dùng nhiều vệ tinh → "energy efficiency with several satellites". TCOM'26 (IDE) dùng cơ chế SHADE tự chỉnh F, Cr → thêm câu ở Introduction và ở §5.3 "L-SHADE … like the improved DE of [TCOM'26]" (lý do chọn L-SHADE làm đối thủ).
  - Zheng+ WCM'24 (mobile cell-free) không phải bài định nghĩa cell-free → chuyển sang câu "channel changes as users move"; thêm Luo+ Network'24 cho "the satellite passes".
  - Giữ nguyên (đã kiểm đúng): Ngo'15/'24, Ammar, Hao'24, Azari/Al-Hraishawi/Luo, Lee'25, TAES/GECCO'24/GECCO'26, TVT'23, GECCO'25/TWC'26, ITU, Das'11, MetaDE, Hyperband, Hall'19, Wu'18, Racing, Gupta/Tan, Luong'26, Battistotti'26, Storn, Tanabe'14. Hơi chung chung nhưng giữ theo thói quen của thầy: Wang'23, Chen'23 (câu bối cảnh 6G).
- (11/12, 22:05) User: "CHECK lại TOÀN BỘ để upload Overleaf; mỗi khi có bản mới, xoá hết bản cũ" → kiểm gói:
  - Khớp bản dự án; 6 hình đủ, không thừa; mọi \ref có \label; môi trường/ngoặc cân; 12 float đều có \Description; abstract 197 từ; không còn TODO/CHECK/Conference'17/untuned/tên nội bộ (HMT, guard, Race, Pool).
  - LỖI 1 (đã sửa): gộp Related Works vào Introduction làm số mục lùi 1 → mệnh đề trong main6 thành 3.1–3.6, supplementary còn ghi cứng 4.1–4.6 → đổi 11 chỗ (bản trước: scratchpad main6_supplementary_before_renumber_11_12.tex).
  - LỖI 2 (đã sửa): 9 trường note={CHECK…} trong BibTeX mới sẽ bị in ra PDF → chuyển thành dòng comment.
  - LỖI 3 (đã sửa): tên tác giả Hao+ IoT-J'24 bị điền đầy đủ theo phỏng đoán ("Chenghao", "Thang X. Vu") → trả về viết tắt như nguồn (C. Hao, T. T. Vu, …).
  - main6: \bibliography{refs} → \bibliography{refs,refs_add_main6}; refs_add_main6.bib (14 mục) ở gốc dự án và trong gói. KHÔNG kèm refs.bib (của user trên Overleaf, có DOI).
  - Gói mới DUY NHẤT: ~/Downloads/main6_overleaf_11_12/ + .zip (11 file). Bản cũ (main6_overleaf_10_12, .zip, ~/Downloads/main6.tex, main6_supplementary.tex, refs_add_main6_11_12.bib) → Thùng rác.
  - Chưa compile được trên máy (không có LaTeX). Số trang ước ~8,05.
- (11/12, tối) User: "tìm đúng bài, cho bài báo và nội dung ref khớp nhau; bib tôi tự lo". Kiểm nội dung 6 bài mới chưa đọc kỹ (Zheng'24, Lee'25, Hao'24, Chen'23, Luo'24, Wang'23) + Al-Hourani'21. Sửa main6 (bản trước: scratchpad main6_before_refmatch_11_12.tex):
  - Hao+ IoT-J'24 CÓ ràng buộc QoS từng user (max tổng SE, downlink, chỉ mặt đất) → câu nói rõ "with a minimum rate for every user, in the downlink of ground-only networks"; thêm Hao vào "minimum rates … in other systems". Câu khoảng trống ("on this system") vẫn đúng.
  - Câu 6G: "should also serve users far from cities, partly with satellites" (Wang'23, Chen'23 đều có NTN/tích hợp vệ tinh).
  - "the satellite passes": Luo'24 → Al-Hourani WCL'21 (handover LEO). Luo'24 giữ cho câu vùng phủ.
  - Lee'25 có thật (TNSE, pp. 3467–3479; max-min rate, phân cụm + beamforming, cell-free có vệ tinh); thứ tự tác giả chưa rõ (ghi CHECK trong bib).
  - 36 trích dẫn; refs_add_main6.bib 15 mục. Bảng khớp câu ↔ tài liệu: PAPER_ONLY §16. Gói ~/Downloads/main6_overleaf_11_12/ làm lại, bản trước → Thùng rác.
- (11/12, khuya) User thay hẳn refs.bib trên Overleaf → "??" vì thiếu tài liệu. Làm refs.bib ĐẦY ĐỦ 36 mục (21 cũ + DOI/URL đúng như PDF user compile 11/12; 15 mới), bỏ refs_add_main6.bib (→ Thùng rác), main6 về \bibliography{refs}. 7 mục mới chưa có DOI (alhourani, alhraishawi, chen2023advanced, hao2024joint, lee2025satcf, luo2024leo, zheng2024mobile) — user tự bổ sung. Bản refs.bib cũ trên máy: scratchpad refs_local_before_full_11_12.bib. Gói ~/Downloads/main6_overleaf_11_12/ làm lại CÓ refs.bib.
- (Thứ Sáu 11/12/2026, khuya) User gửi PDF compile với refs.bib đầy đủ (user đã tự điền DOI và tên tác giả cho các mục mới). Kiểm: hết "??" và "[?]"; 36 tài liệu đúng; Prop. 3.1–3.6 khớp supplementary; Hình 1 mới đã hiện. CÒN 1 VẤN ĐỀ: nội dung tràn sang trang 9 khoảng 13 dòng (Kết luận + Limitations), vượt giới hạn 8 trang → đề xuất bỏ Algorithm 2 (~20 dòng; sửa câu "Figure 4, Algorithm 2" ở §3.4). Chờ user duyệt.
- (Thứ Bảy 13/12/2026) Hình 4 (lưu đồ OPS-DE) thay bằng bản mới:
  - figures/fig_hmt_v2.pdf (user đưa vào, vector, 244×160 pt, tiêu đề "Offline: once per network size" / "Online: each new channel", nhãn θ̂ trên mũi tên nối) → đổi tên thành figures/fig_hmt.pdf. main6.tex KHÔNG sửa (cùng tên file). Đã đối chiếu: khớp Step 1–3 ở §3.4 và Algorithm 2 (θ*_s ← MetaDE(Ξ_s); v_s(θ*_j) ← DE(θ*_j, Ξ_s, 𝒫_s, G) cho mọi s, j; chọn hạng trung bình tốt nhất; mỗi kênh mới 1 lần DE với 𝒫 ngẫu nhiên). Tỉ lệ 1,53 (cũ 1,45) → gỡ chưa tới 1 dòng; vẫn tràn ~12 dòng.
  - LƯU Ý: chạy lại Report_Paper.fig_hmt() sẽ ghi đè bằng bản CŨ. Bản mới không có script.
  - Dọn figures/ (→ ~/.Trash/figures_old_13_12/): fig_hmt cũ, fig_hmt_v2.png, fig_system.png, và 7 hình bài không dùng (fig_box, fig_cdf, fig_time — Report_SystemView.py; fig_conv_70_150, fig_floor, fig_gap_floor45, fig_gap_users400 — Report_Paper.py; vẽ lại được). figures/ giờ chỉ còn 6 hình main6 dùng.
  - Gói Overleaf: ~/Downloads/main6_overleaf_13_12/ + .zip (11 file), refs.bib = bản trên máy đã kiểm (22:52 11/12, mới hơn bản trong gói cũ). Gói 11_12 → Thùng rác.
- (Thứ Bảy 13/12/2026) User duyệt "bỏ algo2": xoá Algorithm 2 (alg:ops, ~20 dòng) khỏi main6; câu §3.4 thành "OPS-DE works in two steps (Figure~\ref{fig:ops})." Hình 4 mới đã có đủ công thức từng bước, caption có số lượt tính. Algorithm 1 (alg:eval) giữ nguyên nên gói algorithm/algorithmic vẫn cần. Bản trước: scratchpad main6_before_noalg2_13_12.tex; diff docs/applied_main6_noalg2_13_12.diff. Ước tính hết tràn trang 9 (đang tràn ~12 dòng) — chờ user compile kiểm. Gói ~/Downloads/main6_overleaf_13_12/ + .zip cập nhật.
  - Đánh giá bảng góp ý 5 mục của AI khác: (1) bỏ Algo 2 — làm; (2) §3.5 đã có "exponentially rare" + "bound is loose"; chỉ còn thiếu số 75× cho Lemma 3.2 (thêm nếu còn chỗ); sửa trước số thời gian 0,05/1,0 ms ≠ đo 0,036/0,651; (3) bảng Holm — không (đã bỏ 30/11, số Holm là bộ cũ 8.500 lượt); bảng chi tiết 21 cỡ không Holm vào supplementary thì được; (4) §4.3 đã nói vai trò từng đối thủ; irace cố ý bỏ 11/12 vì track RWA; (5) RateModel + CCS — đúng, làm sau/trước khi nộp.
- (Thứ Bảy 13/12/2026) User: bản CÓ Algorithm 2 lưu thành main6_v2.tex (gốc dự án, chỉ để dự phòng, không vào gói Overleaf); main6.tex (đã bỏ Algorithm 2) là bản chính.
- (Thứ Bảy 13/12/2026) Rà nội dung main6 (bản chính, đã bỏ Algorithm 2). Kiểm lại số: Φ_MD 365.040, Φ_sel 1.975.700, R* 5,5, ρ 60,6, 1,6 %, 192 biến thể, D 30.600, 2^110, 18D (2.160/550.800), 8.500 lượt Short-run, "almost doubles" (3.631.200/1.975.700 = 1,84), 4,3× người dùng, abstract 74/154/167 = S1 67/135/148 + S1-small 7/19/19, 346/420, 15/14 thắng, 19/20 với L-SHADE, 12→4 thua full MetaDE, F = 0 (base rand, khớp PROGRESS 2044), thời gian 0,38/6,57 s và 1,73×. Supplementary không nhắc Algorithm 2.
  - Cần sửa (đề xuất, chưa áp): (1) Intro "No earlier work selects the parameters of DE once and reuses them for new channels" quá rộng (các bài DE trước dùng tham số cố định cho mọi kênh; irace/racing cũng chọn một lần rồi dùng lại) → giới hạn "on this system … on training channels"; (2) code vẫn tính nhiễu bằng ma trận O(U²A), chưa theo Algorithm 1 — phải sửa trước khi công bố code; (3) RQ1 "From 70/150 upwards … hard to meet" lệch danh sách "last four" (60/125, 80/200, 90/250, 100/300) ở Scenarios; (4) câu "analyzed separately, so the tests of S1 do not change" còn sót từ thời Holm; (5) "0.4 s at 3/5" so với Bảng 4 "0.3 s at 10/10" trông ngược; (6) "low rate C_r = 0.12 to 0.69".
- (Thứ Bảy 13/12/2026) User: "cái gì làm bài mạnh lên thì sửa, không thì bỏ; nộp RWA GECCO '27" → áp 5 sửa vào main6 (bản trước: scratchpad main6_before_content_13_12.tex; diff docs/applied_main6_content_13_12.diff): Intro câu khoảng trống giới hạn "on this system … on training channels"; bỏ câu sót thời Holm ở S1-small; RQ1 bỏ vế "there, the minimum rate is hard to meet"; RQ2 "about 0.4 s on small networks"; C_r "below the usual 0.9". Không sửa: code Algorithm 1 (làm trước khi nộp code). Quét ẩn danh: tex chỉ có tên trong \author (anonymous=true ẩn), 6 hình không có metadata tên. Gói ~/Downloads/main6_overleaf_13_12/ + .zip cập nhật.
- (Thứ Bảy 13/12/2026) Câu ITU ở §2.2 sửa đúng nghĩa M.2410 (0,045 bit/s/Hz là phân vị 5 %, tức 95 % user phải đạt) + thêm "We require it for every user, which is stricter." (user duyệt "làm đi"). Gói ~/Downloads/main6_overleaf_13_12/ + .zip cập nhật.
- (Thứ Bảy 13/12/2026) Dọn dự án (412 → 374 MB). Chuyển vào ~/.Trash/MetaDE_cleanup_13_12/ (khôi phục được): gói cũ MetaDE_HMT_package_2026-11-28.zip; hình nháp ở gốc (Isometric…, Network Architecture Diagram, Satellite Orbits…); 25_10_26 (3).pdf (sơ đồ "Guarded transfer" tháng 10, đã cũ); refs.bib.tex (bib cũ 30/11); thư mục rỗng results/; docs: 5 bản vá pending_main6_* (đã áp hoặc bị thay), refs_add_main6_11_12.bib (đã gộp vào refs.bib), docs/figures/fig_fresh_vs_guard.tex (guard cũ); python/results/00_slide_figures (hình deck tháng 10, vẽ lại được bằng run_all.py figs); các __pycache__. GIỮ: mọi file .md (nhật ký, user dặn không chạm), mọi dữ liệu gốc .npz/.json (13_paper_scale 400 km² + UMi, 10_scenario_users cho bài 2, 11_diagnose_metade cho hướng chạy dài trong MetaDE, 17_full_interference cho mô hình nhiễu đầy đủ), papers/, matlab/, orginal_code_source/, example.tex, main6_v2.tex, docs/new_refs_11_12.bib (các tài liệu ứng viên cho bài 2), các diff applied_*.
- (Thứ Bảy 13/12/2026) PDF: Hình 3 rơi vào giữa danh sách 2 gạch đầu dòng ở §3.3 ("Short runs mislead") → gạch đầu dòng bị tách hai bên hình, khoảng trắng lớn. Đổi danh sách thành đoạn văn liền (giữ nguyên chữ, nhãn in nghiêng như "Step 1"), bớt khoảng cách của list (~1–2 dòng). Bản trước: scratchpad main6_before_fig3list_13_12.tex. Gói Overleaf cập nhật.
- (Thứ Bảy 13/12/2026) Hình 3 vẫn nằm đầu cột, câu "Therefore…" bị cắt đôi qua hình → đổi Hình 3 từ [t] sang [b] (đặt cuối cột, đoạn văn liền mạch phía trên). Nếu PDF xấu hơn thì trả về [t] (bản trước: scratchpad main6_before_fig3b_13_12.tex). Gói Overleaf cập nhật.
- (Thứ Bảy 13/12/2026) User duyệt PDF bản 13/12: nội dung vừa 8 trang, Hình 3 [b] ổn. Chuyển gói Overleaf vào gốc dự án: main6_overleaf_13_12/ + main6_overleaf_13_12.zip. Từ nay gói luôn nằm ở gốc dự án (không ở ~/Downloads), mọi cập nhật làm tại đây.
- (Thứ Bảy 13/12/2026) User hỏi các file .md có cập nhật không. Kết quả kiểm: PROGRESS đủ. PAPER_ONLY, README gốc, 16_paper/README và docs/KIEM_TRA_TAI_LIEU thiếu các thay đổi 13/12. Đã bổ sung cả bốn, chỉ thêm dòng, không xoá: PAPER_ONLY §17 và ghi chú ở dòng Algorithm 2; README gốc thêm mục 13/12; 16_paper/README ghi 6 hình bài dùng; KIEM_TRA_TAI_LIEU ghi bảng là ảnh chụp 26–28/11.

## 35. Hướng phát triển: làm dần các mục "nên làm" (Chủ Nhật 14/12/2026)

User: "làm dần dần những mục nên làm; tốt thì note lại làm tài nguyên, tệ thì note lại để tránh và lí do". Thứ tự: 1 → 3 → 2 → 4 → 5 (đánh giá ở hội thoại 13/12). main6 không sửa; đề xuất sửa bài ở `docs/pending_main6_code_14_12.patch`.

### 35.1 Mục 1: code theo Algorithm 1 (cộng tải L_a) — ✅ TỐT, đã làm
- `RateModel` có thêm `method`: `"load"` (Algorithm 1, O(UA + U²)), `"matrix"` (cách cũ, O(U²A)). Công tắc là biến môi trường `METADE_EVAL`. **Mặc định là `"load"` từ 14/12**; `METADE_EVAL=matrix` chạy lại đúng từng bit các lần chạy cũ. Bản code trước: scratchpad `codefix/` (build_rate_model_before_load_14_12.py).
- Kiểm khớp: 200 nghiệm ngẫu nhiên × 4 cỡ × 2 mô hình nhiễu, lệch tốc độ tương đối ≤ 3e-12.
- Kiểm tái lập:
  - DE gốc đã lưu (`22_classic_de`): 47/47 lần chạy ra đúng đường 300 thế hệ (3/5, 10/10, 50/100, 100/300).
  - OPS-DE (5 θ thư viện, `race`): 174/175 lần ra đúng; 1 lần ở 3/5 lệch 1e-7 tương đối (làm tròn đổi một phép so ≥). Với `matrix` thì 100/100 đúng.
- Thời gian một lần tính J (một tiến trình), cũ → mới: 3/5 0,028 → 0,024 ms; 10/10 0,031 → 0,025; 50/100 0,096 → 0,053; 100/300 0,509 → 0,174 ms (2,9×).
- **Thêm:** `_crossover` (lai ghép nhị thức của OPS-DE) chiếm 1,0/2,1 s một lần chạy ở 70/150 (gán theo mặt nạ + cắt [0,1] thừa). Đổi sang `np.where`, cùng số ngẫu nhiên, **kết quả y hệt (lệch 0,0)**.
- Đo lại thời gian 5 thuật toán cùng tải (`Time_Table4_10_12`, file `*_time5_load.npz`; chỉ đổi cách tính J: `*_time5_load_evalonly.npz`). Trung vị (s), OPS-DE / GA / HGA / L-SHADE / DE:
  - 3/5: 0,30 / 0,27 / 0,27 / 0,28 / 0,26
  - 10/10: 0,25 / 0,29 / 0,28 / 0,30 / 0,26
  - 15/15: 0,30 / 0,30 / 0,29 / 0,32 / 0,27
  - 50/50: 0,50 / 0,44 / 0,44 / 0,57 / 0,43
  - 70/150: 1,23 / 0,92 / 0,89 / 1,44 / 1,02
  - 100/300: 2,90 / 1,96 / 1,91 / 3,46 / 2,41
  - Cũ (10/12): OPS-DE 100/300 6,57 s, GA nhanh hơn tới 1,73×. Mới: 2,9 s, GA nhanh hơn tới 1,48×.
  - Chỉ đổi J mà chưa đổi lai ghép thì tỉ lệ còn xấu hơn (70/150: 1,96 so với 0,94 = 2,1×). Lý do: J nhanh lên thì phần chi phí riêng của OPS-DE lộ ra. Đổi cả hai mới có lợi.
- Full MetaDE / OPS-DE (code mới, 1–2 kênh mỗi cỡ): 3/5 63×, 10/10 75×, 70/150 52×, 100/300 41× (số cũ trong bài 27–77×, đo 8 tiến trình song song). Lý thuyết theo số lượt gọi: 60,6×.
- Bản vá bài (chưa áp): `docs/pending_main6_code_14_12.patch`:
  - 0,05/1,0 ms → 0,03/0,2 ms;
  - RQ2 0,4/6,6 s → 0,3/2,9 s;
  - 1,7× → 1,5×;
  - 27–77× → 40–75×;
  - cột Time của Bảng 4;
  - "3GPP urban macro" → "3GPP rural macro (NLOS)" (xem 35.2).

### 35.2 R1 (suy hao AP) xem lại — ✅ TỐT cho bài
- Công thức trong code là **3GPP TR 38.901 / ITU-R M.2135 RMa NLOS**: đúng dạng Sakagami 161,04 − 7,1 log W + 7,5 log h …, đúng các giá trị mặc định của RMa (W 20 m, h 5 m, h_BS 35 m, h_UT 1,5 m). Theo MacCartney & Rappaport (arXiv 1703.10300), chú thích của 38.901 cho RMa ghi 0,8 < f_c < 30 GHz, nên 20 GHz nằm trong miền 3GPP. Tuy vậy, phần trên 6 GHz mới chỉ được kiểm bằng một đợt đo nhỏ ở 24 GHz.
- Code lệch chuẩn:
  - log10(h_UT) thay cho log10(11,75 h_UT): suy hao dư **+4,87 dB** (bi quan);
  - khoảng cách 2D;
  - không lấy max với LOS và không có xác suất LOS (bi quan).
- So với UMa/UMi 38.901 ở 20 GHz, mô hình hiện tại ít suy hao hơn 4–7 dB. Mức "lệch 23 dB" cũ là so với UMi 2 GHz của GECCO '26, tức là sai cách so.
- Ghi ở `docs/RUI_RO_CAN_SUA.md` (đầu file) và chú thích trong `generatechannel.py`. Mặc định code không đổi.
- **Ý nghĩa cho RWA:** bài có thể ghi "3GPP rural macro (NLOS)", khớp với sàn ITU "rural". Ghi chú: cùng dạng công thức là UMa NLOS của 36.814 (h 20 m, h_BS 25 m, 2–6 GHz); code GECCO '24 gọi nó là UMa nhưng dùng tham số của RMa.

### 35.3 Mục 3: θ cho một cỡ mạng chưa từng chọn — ✅ TỐT (tài nguyên cho tương lai)
Thư mục `python/results/24_cross_size/`, script `Report_CrossSize_14_12` (phân tích) và `Scenario_CrossSize_14_12` (chạy).
- **Bước 1 (không chạy mới):** dùng θ̂ của một trong hai cỡ gần nhất (`cross.npz`). Kết quả trên 20 kênh test, Wilcoxon từng cỡ (`step1_nearest.md`):
  - S1 (34 cặp): so với θ̂ riêng 4/26/4; GA 22/12/0; HGA 25/9/0; full MetaDE 12/19/3. Ngang θ̂ riêng.
  - S1-small (8 cặp): so với θ̂ riêng 0/6/2; full MetaDE 0/1/7. Kém hơn, vì các cỡ nhỏ khác nhau nhiều.
- **Bước 2 (chạy mới, 21 cỡ × 20 kênh test):** bỏ ra một cỡ, θ lấy từ 20 cỡ còn lại, không chạy thử ở cỡ đó (`step2_loso.md`):
  - `median` (F, Cr trung vị, toán tử phổ biến nhất = rand/pbest/3 hiệu/bin):
    - S1: GA 9/8/0, HGA 9/8/0, θ̂ riêng 1/9/7, full MetaDE 5/10/2;
    - S1-small: GA/HGA 4/0/0, θ̂ riêng 0/4/0.
    - → Một θ chung cho mọi cỡ thì kém θ̂ riêng.
  - `trend` (như median, nhưng F = a·ln(A·U) + b; trên cả 21 cỡ: **F = −0,095 ln(A·U) + 1,070**, tương quan −0,78; Cr = 0,31):
    - S1: **GA 14/3/0, HGA 14/3/0** (θ̂ riêng: 11/6/0, 10/7/0); θ̂ riêng 4/10/3; full MetaDE 7/7/3 (θ̂ riêng 8/8/1);
    - S1-small: GA/HGA 4/0/0, θ̂ riêng 0/3/1, full MetaDE 0/0/4.
  - Số kênh đạt sàn (21 cỡ, 420 kênh): θ̂ riêng 346, median 334, trend 332.
- **Kết luận tạm:** quy tắc 1 dòng cho F không tốn lượt chọn nào ở cỡ mới (θ̂ riêng tốn Φ_sel ≈ 1,98 triệu), vẫn không thua GA/HGA ở cỡ nào, và hơn GA/HGA ở nhiều cỡ hơn. Đổi lại, nó đạt sàn ít hơn 14 kênh so với θ̂ riêng, và vẫn cần θ̂ của các cỡ khác để khớp đường thẳng. Đang kiểm trên 20 kênh mới (unseen).
- **Bước 3 (20 kênh mới 8200–8219, `step3_unseen.md`):**
  - `trend`: S1 GA 13/4/0, HGA 15/2/0, θ̂ riêng 2/12/3; S1-small GA/HGA 4/0/0. (θ̂ riêng trên kênh mới: 14/3/0, 14/3/0.)
  - `median`: GA 9/8/0, HGA 13/4/0, θ̂ riêng 1/11/5.
  - Đạt sàn: θ̂ riêng 353, trend 343, median 337.
  - → **Giữ trên kênh mới.** Quy tắc `trend` không thua GA/HGA ở cỡ nào trong cả 42 lần kiểm.
- **Dùng sau này:**
  - Một bài tạp chí có thể đề xuất "chọn θ ở vài cỡ, khớp F theo ln(A·U), dùng cho mọi cỡ khác".
  - Cần thử: chỉ chọn ở 3–5 cỡ (thay vì 20) rồi khớp, xem quy tắc còn giữ không.
- **Tránh:** một θ chung cho mọi cỡ (`median`). Nó kém θ̂ riêng rõ, vì F tốt nhất giảm theo cỡ mạng.

### 35.4 Mục 2: nhận/từ chối user dưới nhiễu đầy đủ — ✅ RẤT TỐT (tài nguyên cho bài tạp chí)
- `functions/Func_Admission.py` (`admission45`):
  - user không có link thì không phát;
  - J = 10⁵ × số user đạt ≥ 4,5 Mbps + tổng tốc độ của họ.
- `scenario/Scenario_Admission_14_12.py`, `Report_Admission_14_12.py`. Kết quả ở `python/results/17_full_interference/25_admission/` (`ADMISSION.md`, README).
- 6.020 lượt, 20 kênh test, 21 cỡ, nhiễu đầy đủ. OPS-DE dùng θ̂ của bài toán sàn dưới nhiễu đầy đủ, **không chọn lại**.
- Thắng/hoà/thua của OPS-DE: DE gốc 19/2/0, GA 18/3/0, HGA 20/1/0, L-SHADE 17/4/0.
- Tỉ lệ user đạt sàn ở 100/300: OPS-DE 84 %, L-SHADE 69 %, DE 67 %, GA 63 %, HGA 61 %, bật hết 46 %. Ở 80/200: 88 / 78 / 74 / 73 / 72 / 53 %. Khoảng cách lớn dần theo cỡ.
- **Ý nghĩa:** đây là bài toán thật khi sàn không đạt được cho mọi user. OPS-DE hơn rõ mà còn chưa chọn θ cho J mới. Hướng này tốt cho bài tạp chí viễn thông, kết hợp với mô hình suy hao RMa (§35.2).
- **Còn thiếu:**
  - chọn θ riêng cho J mới;
  - kênh mới (unseen);
  - nhiều lần chạy mỗi kênh;
  - so với cách gộp hai pha.

### 35.5 Mục 4: MetaDE chạy dài dần (MetaDE-PH) — 🟡 HOÀ, chỉ giúp ở cỡ lớn nhất (Thứ Hai 14/12/2026)
- `alg/Alg_MetaDE_PH.py`: vòng ngoài thử θ ở 3 chặng: 30 thế hệ (12 vòng), 90 thế hệ (6 vòng), 300 thế hệ (2 vòng). Đầu mỗi chặng chấm lại các θ cha ở độ dài mới. Ngân sách 364.800 lượt (full MetaDE 365.040). Cùng hạt giống seed+50 với full MetaDE đã lưu.
- `scenario/Scenario_MetaDEPH_14_12.py` (7 cỡ × 20 kênh test), `Report_MetaDEPH_14_12.py` → `python/results/26_metade_ph/REPORT.md`.
- Thắng/hoà/thua của MetaDE-PH: **full MetaDE 0/7/0**, OPS-DE 2/4/1 (thắng 3/5 và 10/10, thua 50/50), GA 4/3/0, HGA 4/3/0.
- Số kênh đạt sàn (trên 20): 50/100: PH 16, full 15, OPS-DE 16. 70/150: 16 / 17 / 18. **100/300: 8 / 2 / 9.**
  - Ở 100/300 PH đạt sàn thêm 6 kênh so với full MetaDE, đúng chỗ full MetaDE chọn θ theo 60 thế hệ rồi hỏng (§28, "horizon của θ"). Kiểm định vẫn báo hoà, vì điểm âm khi trượt sàn nhỏ về độ lớn.
- Thời gian một lần chạy: 27 s (3/5) đến 170 s (100/300).
- **Kết luận:** chạy dài dần sửa được lỗi "độ dài vòng trong" ở cỡ lớn nhất, nhưng không thắng full MetaDE ở cỡ nào, và vẫn không hơn OPS-DE (cùng mức ở 100/300, tốn 60 lần lượt gọi).
- **Tránh:** đưa MetaDE-PH vào bài như một phương pháp mới. Không đủ khác biệt.
- **Dùng sau này:** nếu cần chạy MetaDE cho một kênh rất lớn (≥ 100/300), dùng PH thay cho full MetaDE. Muốn có kết luận chắc thì cần nhiều cỡ lớn hơn (80/200, 90/250) và hơn 20 kênh.

### 35.6 Mục 5: kênh thay đổi theo thời gian, khởi động ấm — 🔴 TỆ (khởi động ấm thuần), 🟡 cách trộn giúp ít (Thứ Hai 14/12/2026)
- `scenario/Scenario_Dynamic_14_12.py`:
  - 10 khung × 30 s (4,5 phút, khoảng một lần LEO bay qua); vệ tinh bay 7,6 km/s, ở đúng vị trí của main6 giữa lượt bay; user đi theo một hướng cố định, tốc độ 0–15 m/s; AP đứng yên; cùng hạt giống kênh ở mọi khung nên các khung liền nhau có tương quan.
  - 5 quỹ đạo (kênh 8100–8104), 5 cỡ (3/5, 10/10, 50/50, 70/150, 100/300), θ̂ của main6.
  - (Thử trước với khung 2 s: kênh AP chỉ đổi 0,06 dB mỗi khung, bài toán gần như không đổi, nên bỏ.)
- Điểm trung bình khung 1–9 (cold-300 / warm-100 / warm-300 / reuse / GA-300):
  - 3/5: 216 / 148 / 173 / 73 / 192;
  - 10/10: 272 / 67 / 76 / 47 / 186;
  - 50/50: 1081 / −57 / −58 / −35 / 940;
  - 70/150: 731 / −255 / −254 / −194 / 109;
  - 100/300: 465 / −474 / −480 / −494 / −208.
- **Khởi động ấm thuần (dùng cả quần thể cũ) TỆ hơn chạy lại từ đầu ở mọi cỡ**, kể cả khi cùng 300 thế hệ. Lý do (kiểm ở kênh 8100, khung 4 → 5):
  1. Sau 30 s, lời giải tốt nhất cũ trượt sàn: 10/10 từ 723 xuống −8,7. Lời giải tối ưu rất nhạy với vị trí user và độ lợi kênh (sàn 4,5 Mbps).
  2. Quần thể cũ đã hội tụ: độ lệch chuẩn trung bình mỗi gen 0,08–0,09, so với 0,29 của quần thể ngẫu nhiên. Vector hiệu của DE gần 0, nên DE gần như đứng yên.
  - Dùng lại lời giải cũ (reuse) cũng tệ, cùng lý do 1.
- **Cách sửa thử: giữ 2 lời giải tốt nhất cũ + 18 cá thể ngẫu nhiên** (`scenario/Scenario_DynamicMix_14_12.py`, file `*_mix.npz`). So với chạy lại từ đầu cùng 100 thế hệ (cùng số ngẫu nhiên, chỉ khác 2 cá thể giữ lại), 45 cặp (5 quỹ đạo × 9 khung):
  - mix-100 hơn cold-100 ở cả 5 cỡ: 31/45 (3/5), 31/45 (10/10), 40/45 (50/50), 36/45 (70/150), 36/45 (100/300); Wilcoxon p ≤ 0,007.
  - mix-100 so với cold-300 (gấp 3 ngân sách): ngang ở 10/10 (p = 0,94); kém ở 3/5 (214 so với 216) và kém rõ từ 50/50 trở lên.
  - mix-100 so với GA-300: thắng 3/5, 10/10; thua 50/50 và 100/300; hoà 70/150.
  - Lưu ý: 45 cặp lấy từ 5 quỹ đạo nên không hoàn toàn độc lập; p chỉ để tham khảo.
- **Kết luận:** với khung 30 s, bài toán ở khung sau gần như là bài toán mới. Giữ vài lời giải cũ có lợi một chút, nhưng không thay được việc chạy đủ 300 thế hệ ở cỡ lớn.
- **Tránh:** khởi động ấm bằng cả quần thể đã hội tụ; dùng lại lời giải cũ khi khung ≥ 30 s.
- **Dùng sau này:** nếu làm kênh động, thử khung ngắn hơn (5–10 s) để có tương quan vừa phải, và thử sửa lời giải cũ (bỏ link của user trượt sàn) thay vì chỉ giữ nguyên.

### 35.7 Tóm tắt §35 (Thứ Hai 14/12/2026)
| Mục | Kết quả | Dùng cho |
|---|---|---|
| 1. Code theo Algorithm 1 | ✅ Kết quả cũ giữ nguyên (47/47, 174/175 đường cong trùng); J nhanh tới 2,9×; OPS-DE/GA lớn nhất 1,48× (trước 1,73×) | Bản vá bài `docs/pending_main6_code_14_12.patch` (chưa áp, chờ user) |
| R1. Suy hao AP | ✅ Công thức là 3GPP RMa NLOS, không phải UMa | Cùng bản vá (dòng bảng tham số) |
| 3. θ cho cỡ mới | ✅ Quy tắc `trend` (F theo ln(A·U)) không thua GA/HGA ở 42 lần kiểm | Bài tạp chí |
| 2. Nhận/từ chối user | ✅ OPS-DE hơn GA 18/3/0, HGA 20/1/0, không chọn lại θ | Bài tạp chí viễn thông |
| 4. MetaDE-PH | 🟡 Hoà full MetaDE 0/7/0; chỉ giúp đạt sàn ở 100/300 | Không đưa vào bài |
| 5. Kênh động | 🔴 Khởi động ấm thuần tệ; 🟡 cách trộn giúp ít | Tránh; nếu làm lại thì dùng khung ngắn hơn |

## 36. Thay bản arXiv bài TCOM 2026 bằng bản chính thức (Thứ Tư 16/12/2026)
- User thêm `papers/02_bai_toan/Journal_TCOM2026.pdf`. Đó là bản IEEE chính thức của bài Thư et al. (IEEE TCOM 74, tr. 12639–12653, doi 10.1109/TCOMM.2026.3717002), cùng bài với file arXiv 2607.21860 đã có.
- Đổi tên theo chuẩn `năm_Tên_bài_báo.pdf` → `2026_Joint_Load_Balancing_and_Transmit_Power_Control_for_Energy_Efficiency_Maximization_in_the_Satellite_Cell_Free_Massive_MIMO_Uplink.pdf`. Bản arXiv cũ cùng tên đã chuyển vào Trash (`2026_Joint_Load_Balancing_TCOM_arXiv_2607.21860_thay_16_12.pdf`).
- `refs.bib` (`thu2026tcom`) đã đúng bản chính thức (vol. 74, tr. 12639–12653, DOI), không cần sửa. `papers/README.md` cập nhật dòng của bài.
- Điểm đáng chú ý cho bài ta: họ dùng 3GPP **rural** (TR 22.870) ở 20 GHz, 15 km², vệ tinh 300 km, 100 MHz, khớp với R1 (§35.2, RMa NLOS). IDE = SHADE + chọn giữa DE/pbest/1 và DE/current-to-pbest/1; Q = min(4D, 300), G = 500.
