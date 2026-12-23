# Sổ rủi ro — toàn bộ

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Chủ Nhật 08/11/2026. Trạng thái mới của từng rủi ro (phần chữ bên dưới chưa sửa):
> - **R1:** câu "kết luận không phụ thuộc mô hình kênh" là **sai**, theo PROGRESS §31 kết luận 4 (user duyệt Thứ Năm 19/11/2026). Phải sửa.
> - **R2:** đã có dữ liệu trả lời: §31 (quy mô bài báo) và §32 (15 km², K tới 300).
> - **R5, R8:** §33 thay vòng đua bằng chọn θ offline ở 300 thế hệ (V1). V1 không thua GA/HGA mặc định ở ô nào, nhưng chưa so với GA tune. Kết luận chờ duyệt.
> - **R6:** sàn 4,5 Mbps dùng xuyên suốt §29–§33.
> - **R7** (một seed mỗi kênh): vẫn mở.
>
> **Chủ Nhật 14/12/2026 — R1 xem lại (đối chiếu 3GPP TR 38.901 qua MacCartney & Rappaport, arXiv 1703.10300):**
> - Công thức suy hao AP trong code (161,04 − 7,1 log W + 7,5 log h …, W = 20 m, h = 5 m, h_BS = 35 m, h_UT = 1,5 m) **là RMa NLOS (nông thôn) của 38.901 / ITU-R M.2135**, không phải UMa 36.814 như chú thích cũ trong code.
> - Chú thích 3GPP cho RMa ghi miền tần số 0,8 GHz < f_c < 30 GHz. Như vậy 20 GHz **nằm trong miền 3GPP cho phép**. Lưu ý: bài báo trên cho rằng phần trên 6 GHz mới chỉ được kiểm bằng một đợt đo nhỏ ở 24 GHz.
> - Code lệch chuẩn 3 chỗ:
>   (a) số hạng chiều cao user dùng log10(h_UT) thay cho log10(11,75 h_UT), nên suy hao dư **+4,87 dB**, tức là bi quan hơn chuẩn;
>   (b) dùng khoảng cách 2D thay cho 3D, lệch không đáng kể khi d ≫ 35 m;
>   (c) không lấy max với đường LOS và không có xác suất LOS (coi mọi link là NLOS), cũng là bi quan.
> - So với UMa/UMi của 38.901 ở 20 GHz, mô hình hiện tại còn **ít** suy hao hơn 4–7 dB. Mức "lệch 23 dB" ở dưới là so với UMi 2 GHz của GECCO '26 (một tần số khác), không phải so với một mô hình hợp lệ ở 20 GHz.
> - **Kết luận:** R1 hạ từ 🔴 xuống 🟡. Mô hình là chuẩn 3GPP cho vùng nông thôn ở 20 GHz, chỉ bi quan khoảng 5 dB vì lỗi (a). Có thể viết trong bài: "3GPP RMa NLOS [38.901]". Chưa sửa (a) trong code, vì mọi kết quả đã lưu dựa trên nó. Nếu sửa, thêm tuỳ chọn mới, giữ mặc định cũ.
>
> Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

Lập 08/11/2026 sau khi đối chiếu với 25 bài trong `papers/` và các bài 2025–2026 của
nhóm thầy Trịnh Văn Chiến. So sánh mô hình đầy đủ: `docs/SO_SANH_MO_HINH.md`.

**Cách dùng:** cột *Loại* cho biết sửa bằng gì — `CODE` phải viết/chạy code,
`VIẾT` chỉ cần một đoạn văn trong luận văn, `ĐỌC` phải đọc một bài rồi mới kết luận
được, `DỌN` là dữ liệu/tài liệu đã lệch nhau phải đồng bộ.

| | Rủi ro | Mức | Loại | Chi phí |
|---|---|---|---|---|
| **R1** | Path loss link AP ngoài miền hợp lệ (~23 dB) | 🔴 Cao | CODE | 1 ngày |
| **R2** | Quy mô K=10/M=10 quá nhỏ | 🔴 Cao | CODE (dữ liệu đã có) | 1 ngày |
| **R3** | Baseline GA/HGA là mốc 2024, không phải SOTA | 🔴 Cao | VIẾT | 1 giờ |
| **R4** | Không được dùng chữ "first" — chưa đọc GECCO '26 multitask | 🔴 Cao | ĐỌC | 2 giờ |
| **R5** | Guard **không** hơn GA tune ở sum-rate (p ≈ 1) | 🟠 Vừa | VIẾT | 1 giờ |
| **R6** | §25 đã bị §29 đính chính, tài liệu/slide còn claim cũ | 🟠 Vừa | DỌN | 2 giờ |
| **R7** | Mỗi kênh chạy **một lần**, chưa lặp seed thuật toán | 🟠 Vừa | CODE | nửa ngày |
| **R8** | Race probe P=30 chỉ đúng 4–8/20; Spearman **âm** | 🟠 Vừa | VIẾT + CODE | 1 ngày |
| **R9** | Phương trình (10) §4.3.2 **không có nguồn** trong repo | 🟠 Vừa | CODE | 30 phút |
| **R10** | Target 99,9 % là **tương đối** theo tập arm (COCO khuyên tuyệt đối) | 🟡 Thấp | VIẾT | 30 phút |
| **R11** | $R_{\min}$ đồng nhất mọi user, 3GPP cho GFBR theo 5QI | 🟡 Thấp | VIẾT | 15 phút |
| **R12** | Lệch tham số nhỏ: độ cao, anten/AP, noise figure | 🟡 Thấp | VIẾT | 15 phút |
| **R13** | EE đã bỏ, nhưng TCOM 2026 của nhóm làm EE | 🟡 Thấp | VIẾT | 15 phút |
| **R14** | Dạng đột biến PDE là **tái dựng**, không phải thu hồi | 🟡 Thấp | VIẾT | 15 phút |
| **R15** | Deck v12 lệch so với §29 | 🟡 Thấp | DỌN | 3 giờ |
| **R16** | "same answer / −0,001 %" chỉ đúng cho sum-rate | 🟡 Thấp | DỌN | 15 phút |

---

# 🔴 R1 — Path loss link AP

## Hiện trạng

`functions/generatechannel.py:86` (đã có comment WARNING ngay trên)

```python
betadB = (-L1 - 20 * np.log10(fc)
          - (43.42 - 3.1 * np.log10(hbs)) * np.log10(d))
```

`fc = 20` GHz, `d` mét. Đây là **3GPP UMa NLOS, TR 36.814 (Release 14)**.
Port đúng nguyên văn từ `SourceCode-gecco/EAs/Rate.m:76` — **không phải lỗi của ta**.

## Vấn đề

**TR 36.814 UMa chỉ hợp lệ 2–6 GHz.** Tính ở 20 GHz là ngoài miền hợp lệ. Mô hình đúng
cho 20 GHz mặt đất là **3GPP TR 38.901** (0,5–100 GHz).

GECCO '26 (QPSO-DE) của chính nhóm đã đổi sang:

> *"for terrestrial links, we adopt the 3GPP Urban Micro (UMi) path loss model given by
> $PL_{terr} = 128.1 + 37.6\log_{10}(d_{km})$"*

— **không chứa tần số**, hiệu chuẩn ở 2 GHz.

| $d$ | Ta @ 20 GHz | UMi GECCO '26 | Chênh |
|---|---|---|---|
| 0,5 km | 138,8 dB | 116,8 | +22,0 |
| 1 km | 150,4 | 128,1 | +22,3 |
| **3,4 km** (trung vị) | **171,0** | **148,1** | **+22,9** |
| 10 km | 189,1 | 165,7 | +23,4 |

→ Đây chính là nguyên nhân SNR link AP trung vị **−36 dB** ở §29.

## Code

**Bước 1** — thêm tham số, giữ mặc định cũ:

```python
def generate_channel(..., power_fmax, rng=None, ap_pathloss="uma_r14"):
```

```python
if ap_pathloss == "uma_r14":          # hiện tại, = SourceCode-gecco
    betadB = (-L1 - 20 * np.log10(fc)
              - (43.42 - 3.1 * np.log10(hbs)) * np.log10(d))
elif ap_pathloss == "umi_2ghz":       # GECCO '26
    betadB = -(128.1 + 37.6 * np.log10(d / 1000.0))
else:
    raise ValueError(ap_pathloss)
```

**Mặc định phải là `"uma_r14"`.** Thêm test so `BETAA` trước/sau để chắc không đổi.

**Bước 2** — cho tham số đi xuyên: `demo/common.py:63` `build_channel(seed, ap_pathloss=...)`,
`scenario/Scenario_Grid.py:67`, `scenario/Scenario_UserSweep.py:58`.

**Bước 3** — chạy **một** kịch bản đối chứng:

```bash
python3 -m metade.demo.Demo_FullPipeline sumrate            # uma_r14, đã có
python3 -m metade.demo.Demo_FullPipeline sumrate --umi      # thêm cờ
```

Ghi ra `results/13_pathloss_check/`. **Dự đoán: tỉ lệ giữa các arm không đổi**; giá trị
Mbps tăng mạnh và **tỉ lệ user nối vào AP tăng** — đó mới là cái đáng báo cáo.

**Bước 4 (tuỳ)** — thêm `"uma_38901"` (TR 38.901 UMa NLOS). Chỉ làm nếu xong R2.

## Nếu không kịp

> *Mô hình suy hao link AP được kế thừa nguyên văn từ mã nguồn của [GECCO '24] để bảo
> đảm khả năng so sánh. Ở $f_c = 20$ GHz, mô hình UMa Release 14 nằm ngoài miền hợp lệ
> 2–6 GHz của nó, khiến link AP bị thiệt khoảng 23 dB so với mô hình UMi mà [GECCO '26]
> sử dụng; hệ quả là lời giải tối ưu nghiêng mạnh về vệ tinh. Vì mọi thuật toán được so
> sánh trên cùng một mô hình kênh, kết luận về chi phí và chất lượng tương đối không
> phụ thuộc vào lựa chọn này.*

---

# 🔴 R2 — Quy mô

Luận văn: **K = 10, M = 10**. Các bài cùng chủ đề:

| Bài | Quy mô |
|---|---|
| GECCO '24 | 5U/3–5AP (vét cạn), **24U/30AP**, **70U/50AP** |
| GECCO '26 QPSO-DE | **tới 60U/30AP**, 2–4 anten/AP |
| TCOM 2026 | nhiều LEO, $N$ AP × $P$ anten |

→ sẽ bị gọi là **toy problem**.

## Dữ liệu đã có sẵn

`results/10_scenario_users/` — **12 cấu hình đã chạy xong**:
`S1_M{10,15}_K{10,25,50,100,150,200}`.
`results/11_diagnose_metade/` — chẩn đoán θ-horizon ở K = 50/100/200.
Code: `scenario/Scenario_Grid.py`, `Scenario_GridScaled.py`, `Scenario_UserSweep.py`,
`Scenario_Diagnose.py`.

**Không thiếu kết quả — thiếu hình và bảng.**

## Code

1. `Demo_SlideFigures.build_scale()` — đọc `results/10_scenario_users/`, trục x = K,
   bốn đường theo `docs/FIGURE_STYLE.md`. Spec: `docs/FIGURES_TO_BUILD.md`.
2. Bảng Wilcoxon guard vs GA/HGA tune theo từng K (§28 đã có cho K=50/100/200).
3. **Quyết định kể chuyện nào** — xem R8.

---

# 🔴 R3 — Baseline lỗi thời

Baseline của ta là **GA/HGA**, tức mốc **2024**. Dòng thời gian thuật giải của nhóm:

| 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|
| IDE (RIS, WCL) | F-ICGA / P-ICGA (GECCO) | GA+HGA (TAES), DE (TWC) | **IDE** (TCOM), **QPSO-DE** (GECCO) |

## Xử lý

**Bắt buộc** — viết rõ trong luận văn:

> *GA and HGA are the baselines **of [GECCO '24]**, whose system model this work adopts.
> We note that more recent work by the same group employs improved DE [TCOM 2026] and
> quantum-behaved PSO-DE [GECCO '26]; comparing against those is left for future work.*

**Tuỳ chọn** — repo **đã có `alg/Alg_IDE.py`**. Thêm IDE vào bảng baseline sẽ mạnh hơn
hẳn, nếu còn thời gian.

**Khung lập luận đúng:** guarded transfer **không cạnh tranh** với QPSO-DE. Nó là cơ chế
tái dùng θ, **dùng được với bất kỳ executor nào** — kể cả QPSO-DE. Viết theo hướng
*orthogonal contribution*, đừng viết theo hướng "thuật toán của tôi tốt hơn".

---

# 🔴 R4 — Tính mới

**Không được dùng chữ "first" không điều kiện.**

- **Gupta & Ong, TETCI 2018, §III-A** đã đề xuất tái dùng tri thức tuning siêu tham số,
  liệt kê cả phương pháp tương đồng theo hạng Spearman (= chính Landscape_LCI ta đã bỏ).
- **GECCO '26 [C60]** *"Evolutionary Multitask Optimization … GPU-Accelerated
  Pre-optimization"* — gần ý tưởng nhất: multitask = chia sẻ tri thức giữa bài toán,
  pre-optimization = tính trước rồi tái dùng. Khác ta ở chỗ chia sẻ **nghiệm**, ta chia
  sẻ **siêu tham số θ**. **Đã tải, CHƯA ĐỌC.**

## Phát biểu an toàn

> *To the best of our knowledge, transfer at the **hyper-parameter level** of an
> evolutionary algorithm has not been applied to space-ground user association.*

Không nói "first". Nói "chưa thấy trong tài liệu, theo hiểu biết của chúng tôi", và
**phải đọc [C60] trước** để câu đó không bị bác ngay.

---

# 🟠 R5 — Guard không hơn GA tune ở sum-rate

| | Cuối (Mbps) | Wilcoxon |
|---|---|---|
| GA tuned | 316,20 | p ≈ 1,0 |
| Guard k=5 | 316,40 | — |

Và **GA tune còn rẻ hơn** nếu tính cả chi phí tune: 50 s vs 123 s CPU cho 20 kênh
(632k vs 1,83M calls một lần).

## Xử lý — đừng giấu, đổi khung

Claim **không** phải "guard tốt hơn GA". Claim đúng là:

1. **Guard ≡ fresh MetaDE** về chất lượng (20/20, tệ nhất 0,003 %) với **43× ít calls**
   — đây là đóng góp chính, và GA không liên quan.
2. Ở **sàn 4,5 Mbps**, guard hơn GA tune **+4,92 %, p = 0,017** — đây là chỗ guard thắng.
3. Guard hơn **HGA tune** có ý nghĩa ở mọi kịch bản.

Nói thẳng rằng ở sum-rate không ràng buộc thì GA tune ngang guard. Hội đồng sẽ tôn
trọng điều đó hơn là một bảng toàn thắng.

---

# 🟠 R6 — §25 đã bị đính chính

§29 chạy lại ở sàn 3 Mbps với GA/HGA **cùng 8.500 calls**: Guard hơn GA tune +4,97 %
nhưng **p = 0,076 — không có ý nghĩa**. Kết luận "p ≤ 0,02" của §25 có được một phần
nhờ chênh budget (6.020 vs 8.500).

**Claim dùng từ nay:** *ở sàn 4,5 Mbps theo chuẩn, cùng budget, Guard hơn GA/HGA đã tune
với p ≤ 0,017.*

## Phải dọn

- `GIAI_THICH_SLIDE_v12.md`, `SCRIPT_THUYET_TRINH_v12.md` — còn số của §25
- Deck v12 slide 25 và slide Summary (xem R15)
- Mọi chỗ viết "p ≤ 0,02" cho sàn 3 Mbps

---

# 🟠 R7 — Một lần chạy mỗi kênh

Mỗi kênh chạy **một seed thuật toán duy nhất**. Chuẩn thực nghiệm EA đòi lặp
(COCO khuyên ≥ 15 lần độc lập). Hiện ta chỉ có biến thiên **theo kênh**, không có biến
thiên **theo seed**.

## Code

Rẻ: Guard là 8.500 calls, chạy 10 seed × 20 kênh = 1,7M calls ≈ vài phút CPU.
Fresh thì đắt (365.040 × 10 × 20) — có thể chỉ lặp seed cho guard/GA/HGA và giữ fresh
một seed, nói rõ trong luận văn.

Nếu không làm: ghi vào phần hạn chế. §22 mục 4 đã ghi nhận.

---

# 🟠 R8 — Race probe không đáng tin, và θ-horizon

Phát hiện §28, **đây là kết quả tốt nhất của cả dự án**:

- Spearman giữa hạng ở thế hệ 60 và hạng ở $G$: **−0,21 / −0,18 / −0,15** — **âm**.
- Leader của race đúng chỉ **4 / 8 / 5 trên 20 kênh**.
- Race tốn **36 % budget** ở K = 200.
- Nguyên nhân: θ được chấm ở horizon 60 nhưng triển khai ở 300 — **vi phạm giả định
  ngầm của MetaDE**.
- Học lại thư viện ở đúng horizon (`long`): K=200 **+8,7 %**, lần đầu hơn cả GA lẫn HGA
  có ý nghĩa (p = 0,009 / 0,007).

## Hệ quả chưa xử lý

**Lựa chọn P = 30 hiện không có cơ sở.** Nếu hạng ở thế hệ 30 không tiên đoán được hạng
cuối, thì tại sao lại đua 30 thế hệ? Phải trả lời, bằng một trong hai cách:

**(a)** Chấp nhận và giải thích: race không cần chọn **đúng nhất**, chỉ cần **loại trừ
θ hỏng** (hình `fig_blind_loss` cho thấy 3/100 cặp hỏng 10,3 %). Vai trò của nó là
*bảo hiểm*, không phải *tuyển chọn*. → Đây là cách giải thích đúng với dữ liệu, nên
dùng.

**(b)** Chạy quét P ∈ {10, 20, 30, 50} để biện minh con số 30.

## Quyết định kể chuyện

**Khuyến nghị: báo cáo đầy đủ** — Guard gốc yếu ở K lớn, kèm chẩn đoán, kèm cách sửa
(`long`). Một phát hiện "hỏng ở đâu, vì sao, sửa thế nào" mạnh hơn một bảng toàn thắng
ở K=10.

---

# 🟠 R9 — Phương trình (10) không có nguồn

Luận văn §4.3.2 ghi $\tau_{ctrl} = 20\,875$ ns và $T_{guard} = 2{,}05$ s.

**Không artefact nào trong repo sinh ra hai số đó.** Và 2,05 s mâu thuẫn với 0,50 s/kênh
ở bảng ngay trên nó. Thêm nữa, `Demo_ComputeCost.py:102` gộp
$\tau_{op}\!\cdot\!{\rm FE} + \tau_{ctrl}$ thành một cục nên **không tách được**
$\tau_{ctrl}$.

Tương tự: `results/08_cost_and_resource/op_cost_grid.json` có trong repo nhưng
**không script nào tạo ra nó**.

## Code — đã viết sẵn

```bash
python3 -m metade.demo.Demo_CtrlCost     # ~30 s
python3 run_all.py figs                  # fig_percall.png tự điền hàng γ
```

`Demo_CtrlCost.py` sinh lại `op_cost_grid.json` **và** đo riêng $\tau_{ctrl}$.
Chạy rồi thay số thật vào (10), hoặc **bỏ (10)** — lập luận không cần nó.

---

# 🟡 R10 — Target tương đối

Runtime đo tới $(1-\varepsilon)f^*$ với $f^*$ = tốt nhất **mọi arm**. COCO khuyên dùng
target **tuyệt đối**, độc lập với tập thuật toán đang so. §22 mục 5 đã ghi nhận.

Xử lý: một câu trong phần phương pháp, nói rõ target là tương đối và vì sao (không biết
tối ưu toàn cục cho K=10 ở không gian $2^{110}$).

---

# 🟡 R11 — $R_{\min}$ đồng nhất

3GPP TS 23.501 cho **GFBR khác nhau theo 5QI** (thoại, video, IoT khác nhau). Ta dùng
**một** $R_{\min} = 4{,}5$ Mbps cho mọi user.

Xử lý: nhận là giả định đơn giản hoá, để future work. Nhận trước thì không bị hỏi.

---

# 🟡 R12 — Lệch tham số nhỏ

| | Họ | Ta |
|---|---|---|
| Độ cao vệ tinh | 300 km (TCOM 2026, GECCO '26) | **400 km** (theo TCOM 2023) |
| Anten/AP | **1** (GECCO '24, TAES 2025) | **2** |
| Noise figure AP/sat | 6 / 1,3 dB (TAES 2025) | **7 / 1,2** |
| Gain AP | 10 dBi (ground devices) | **5 dBi** |

Đều hợp lệ, đều kế thừa từ mã GECCO. Chỉ cần **một bảng tham số trong luận văn** ghi rõ
nguồn từng giá trị. TAES 2025 ghi *"framework to support multi-antennas APs is
straightforward"* — trích câu này để biện minh P = 2.

---

# 🟡 R13 — Đã bỏ EE

Ta bỏ EE hoàn toàn. **TCOM 2026 của nhóm làm đúng EE** trên hệ này.

Xử lý: một câu phạm vi — *"energy efficiency is outside the scope of this work; see
[TCOM 2026] for an EE formulation of the same system."* Trung thực là đủ; đừng nói EE
không quan trọng.

---

# 🟡 R14 — Dạng đột biến PDE là tái dựng

`README.md` đã ghi: `Alg_PDE.m` **không thu hồi được**; dạng
$v = x_{b_l} + F(x_{b_r} - x_{b_l} + \sum_{j=1}^{d_n}(x_{r_1}-x_{r_2}))$
là **tái dựng**, tuy nó tái tạo chính xác cả hai toán tử đã thu hồi.

Xử lý: một dòng chân trang trong luận văn. Đây là điểm trung thực, không phải điểm yếu —
nhưng nếu giấu mà bị phát hiện thì thành điểm yếu.

---

# 🟡 R15 — Deck v12 lệch

| Slide | Hiện | Nên |
|---|---|---|
| 25 | sàn 3 Mbps, Guard −1,63 % | **minrate45**; ở sàn 4,5 Guard thua fresh 3,63 % |
| 22 | hình 2 panel kiểu cũ | `fig_sumrate_convergence_gen.png` kiểu mới |
| Summary | claim theo §25 | theo §29 (xem R6) |
| 27 CLAIM 2 | chữ tràn khỏi thẻ | sửa layout |

Thiếu hẳn: slide quy mô (R2), slide θ-horizon (R8), slide per-call `fig_percall.png`
(đã có file `deck/Slide_PerCall.pptx` rời).

---

# 🟡 R16 — "Same answer" chỉ đúng cho sum-rate

Hình `fig_fresh_vs_guard` (và `25_10_26 (3).pdf`) ghi *"✓ same answer, worst channel
−0,001 %"*. Đúng cho **sum-rate không ràng buộc**. Ở **sàn 4,5 Mbps** Guard thua fresh
**3,63 %** (trung vị 2,23 %).

Xử lý: thêm chữ "sum-rate" vào nhãn đó, hoặc bỏ dòng "same answer".

---

# Thứ tự đề xuất

| | Việc | Rủi ro | Thời gian |
|---|---|---|---|
| 1 | Hình + bảng theo K (dữ liệu đã có) | R2 | 1 ngày |
| 2 | Đọc GECCO '26 [C60], chốt câu phát biểu tính mới | R4 | 2 giờ |
| 3 | `Demo_CtrlCost` → sửa/bỏ phương trình (10) | R9 | 30 phút |
| 4 | Thêm `ap_pathloss`, chạy đối chứng sum-rate | R1 | 1 ngày |
| 5 | Dọn claim §25 → §29 trong mọi tài liệu | R6, R16 | 2 giờ |
| 6 | Viết: baseline, phạm vi, hạn chế (R3, R10–R14) | nhiều | 1 ngày |
| 7 | Viết phần θ-horizon vào luận văn | R8 | 1 ngày |
| 8 | Dựng lại deck | R15 | 3 giờ |
| 9 | Lặp seed cho guard/GA/HGA | R7 | nửa ngày |
| 10 | Thêm IDE vào baseline · TR 38.901 | R3, R1 | nếu dư |

**Nguyên tắc xuyên suốt:** không chạy lại toàn bộ trước ngày bảo vệ. Mọi thay đổi mô
hình đều **thêm** một kịch bản, giữ nguyên mặc định.
