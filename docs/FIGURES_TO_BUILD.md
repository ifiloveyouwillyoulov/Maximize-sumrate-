 # Hình cần dựng cho mục kết quả

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Thứ Tư 18/11/2026; nội dung là trạng thái 12/10/2026. Các hình A/B/C ở đây là cho guard k = 5 (đã dựng, PROGRESS §17). Hình hiện hành của V1 (hội tụ, sơ đồ, lưu đồ) nằm ở `python/results/15_guard_variants/`. `RUN_FOR_SLIDES.md` nhắc ở dưới đã bị xoá Thứ Năm 26/11/2026. Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

Trạng thái 12/10/2026. Narrative hiện tại: **chỉ sum-rate**, không báo cáo EE.

Ba hình dưới đây **dựng được ngay từ dữ liệu đã có** — không cần chạy lại thí
nghiệm nào. Mỗi mục ghi đủ: nguồn dữ liệu, cách nạp, vẽ gì, và **số để đối
chiếu** sau khi vẽ xong.

Nơi đặt code: `python/metade/demo/Demo_SlideFigures.py`, thêm hàm mới rồi gọi
trong `__main__` và trong `run_all.py figs`.



## 0. Quy ước chung — copy nguyên từ `Demo_SlideFigures.py`

```python
rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
    "font.size": 16, "axes.labelsize": 17, "axes.titlesize": 18,
    "xtick.labelsize": 15, "ytick.labelsize": 15, "legend.fontsize": 15,
    "axes.linewidth": 0.9,
})

NAVY, RED, GREY, LGREY = "#0A2D5E", "#C8102E", "#6B7583", "#A9B2BC"

def _frame(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#DCE2E8", lw=0.8)
    ax.set_axisbelow(True)
```

Và khi lưu:

```python
f.tight_layout(pad=1.5)
f.savefig(out, dpi=260, transparent=True)
```

**Khổ hình:** `figsize=(13.2, 4.3)` cho hình hai panel, `figsize=(7.5, 4.3)` cho
hình một panel. Slide chứa hình trong khung rộng 12,09" × cao 3,60".

**Màu gán theo vai trò, giữ nhất quán với hai hình đã có:**

| Vai trò | Màu |
|---|---|
| Fresh Evolver / mốc chuẩn | `NAVY` |
| Guarded transfer (đóng góp) | `RED` |
| GA | `GREY` |
| HGA | `LGREY` |
| Blind transfer | `"#1A2B33"` nét chấm |

---

## ★ Hình A — Chi phí tích luỹ theo số bài toán phải giải

**Vì sao cần.** Hiện **không slide nào** trả lời câu *"thư viện 5 lần chạy
Evolver kia có đáng không"*. Đây là câu chắc chắn bị hỏi. Hình này trả lời bằng
một đường cắt nhau.

**Đặt ở:** slide mới, sau slide hard floor. Đây là hình quan trọng nhất trong ba
hình.

### Dữ liệu — không nạp file, thuần số học

```python
A   = 365_040     # một lần chạy MetaDE đầy đủ (Alg_MetaDE_Paper.paper_budget)
Cg  = 8_500       # một lần chạy có guard k=5 (Demo_FullPipeline.paper_guard_calls)
Cb  = 6_020       # một lần chạy blind      (evaluation_budget stage2)
L   = 5           # số kênh nguồn xây thư viện

R = np.arange(1, 21)
C0 = A * R                    # MetaDE gốc: chạy đầy đủ mỗi lần
C2 = L * A + Cg * R           # guard k=5: thư viện một lần + mỗi lần rẻ
C1 = A + (R - 1) * Cb         # blind: Evolver một lần rồi tái dùng  [tuỳ chọn]
```

### Vẽ gì

- Một panel, trục hoành $R$ = số bài toán (mẫu kênh) phải giải, 1 → 20.
- Trục tung = tổng số lần đánh giá hàm mục tiêu, **thang log**.
- Ba đường:
  - `C0` — `NAVY`, nét liền, nhãn `MetaDE gốc (chạy đầy đủ mỗi lần)`
  - `C2` — `RED`, nét liền dày 2.6, nhãn `Guard k=5 (thư viện + 8.500/lần)`
  - `C1` — `GREY`, nét đứt, nhãn `Blind (tái dùng mù)` *(tuỳ chọn, xem ghi chú)*
- **Đánh dấu điểm hoà vốn**: đường dọc đứt mảnh tại $R = 5{,}12$, kèm nhãn
  `hoà vốn: R ≈ 6`. Đặt nhãn ở khoảng trống phía trên, không chồng lên đường.
- Chú thích ở $R = 20$: mũi tên hoặc text ghi `rẻ hơn 3,7×`.

### Số để đối chiếu

| $R$ | MetaDE gốc | Guard k=5 | Blind |
|---|---|---|---|
| 1 | 365.040 | 1.833.700 | 365.040 |
| 5 | 1.825.200 | 1.867.700 | 389.120 |
| **6** | **2.190.240** | **1.876.200** | 395.140 |
| 10 | 3.650.400 | 1.910.200 | 419.220 |
| 20 | **7.300.800** | **1.995.200** | 479.420 |

Điểm hoà vốn chính xác: $R^\star = \dfrac{LA}{A - C_g} = \dfrac{1.825.200}{356.540} = 5{,}12$

Tỉ số tại $R = 20$: $7.300.800 / 1.995.200 = 3{,}66$

### ⚠️ Ghi chú về đường blind

Đường `C1` luôn nằm **thấp nhất** — blind rẻ hơn guard ở mọi $R$. Nếu vẽ nó mà
không chú thích, người xem sẽ hỏi *"vậy sao không dùng blind?"*.

Hai lựa chọn:

- **Bỏ đường blind**, chỉ vẽ hai đường. Hình sạch, một thông điệp.
- **Giữ nó** nhưng ghi nhãn `Blind — rẻ hơn, nhưng 3 % số lần mất 10 %` ngay
  cạnh đường. Khi đó hình nói được cả hai vế: guard đắt hơn blind 41 % và đó là
  giá của việc không bao giờ hỏng.

Tôi nghiêng về **giữ**, vì nó nối thẳng sang hình B.

---

## ★ Hình B — Phân phối tổn thất của blind transfer

**Vì sao cần.** Bảng slide 13 có bốn con số (trung vị, p90, tệ nhất, tỉ lệ >5%).
Bốn con số đó mô tả một phân phối mà **mắt không thấy được**. Và hình dạng thật
của nó mạnh hơn bảng rất nhiều.

**Đặt ở:** slide 13, thay cho bảng hoặc đặt cạnh bảng.

### Dữ liệu

```python
d = np.load("results/06_full_pipeline_new_channels/full_pipeline_sumrate.npz")
conv, fresh = d["conv"], d["fresh"]          # conv: (5 nguồn, 20 đích, 300 thế hệ)
loss = 100 * (fresh[None, :] - conv[:, :, -1]) / fresh[None, :]
b = loss.ravel()                              # 100 cặp (nguồn, đích)
```

### Phát hiện quan trọng — hình dạng là **vách đá**, không phải đuôi

| Khoảng | Số cặp |
|---|---|
| < 0,01 % | **90** |
| 0,01 – 1 % | 7 |
| 1 – 10 % | **0** |
| ~10,26 % | **3** |

Ba giá trị ngoại lệ, chính xác: `10,27 · 10,26 · 10,26`.

**Khoảng giữa 1 % và 10 % trống hoàn toàn.** Tái dùng θ* **hoặc miễn phí, hoặc
mất 10 % — không có ở giữa.**

→ **Đừng vẽ histogram.** Histogram của phân phối này là một cột khổng lồ ở 0 và
một cột tí xíu ở 10, trông như lỗi vẽ.

### Vẽ gì — hai phương án, chọn một

**B1 — strip plot (khuyên dùng).** Một trục hoành duy nhất = loss (%), 0 → 11.
Mỗi cặp là một chấm, thêm nhiễu dọc nhỏ (jitter) để chúng không đè nhau.

- 97 chấm màu `GREY`, bán trong suốt (`alpha=0.45`), dồn cục ở 0
- 3 chấm màu `RED`, to hơn, ở 10,26
- Nhãn trực tiếp: `90 trong 100 cặp mất dưới 0,01 %` ở bên trái,
  `3 cặp mất 10,3 %` cạnh cụm đỏ
- Vùng 1–10 % tô nền nhạt hoặc ghi `không có cặp nào trong khoảng này`
- Cao 2,2–2,6 inch là đủ; không cần trục tung

**B2 — ECDF.** Trục hoành loss (%) thang log từ 0,001 đến 20; trục tung tỉ lệ
tích luỹ. Đường sẽ dựng đứng ở 0, phẳng tuyệt đối từ 1 % đến 10 %, rồi nhảy nốt
3 % cuối. Bậc thang phẳng đó **chính là vách đá**.

ECDF chính xác hơn về mặt thống kê; strip plot dễ hiểu hơn cho người nghe. Nếu
chỉ chọn một, chọn **B1**.

### Số để đối chiếu

```
n = 100
median = 0,0000    mean = 0,3554    p90 = 0,0332    max = 10,2654
P[loss > 0,01%] = 0,10      P[loss > 1%] = 0,03
P[loss >    5%] = 0,03      P[loss > 10%] = 0,03
```

Chú ý: `P[>1%]`, `P[>5%]`, `P[>10%]` **bằng nhau** — bằng chứng số học cho khoảng
trống.

---

## Hình C — Hối tiếc của vòng đua  *(phụ lục, không vào mạch chính)*

**Vì sao cần.** Nó sửa một phát biểu sai mà ta suýt đưa lên slide: *"ai dẫn ở thế
hệ 30 cũng dẫn ở thế hệ 300"*. **Sai** — chỉ đúng 20 % số lần. Nhưng chọn nhầm
không tốn gì.

**Đặt ở:** phụ lục, hoặc slide dự phòng cho Q&A.

### Dữ liệu

```python
d = np.load("results/06_full_pipeline_new_channels/full_pipeline_sumrate.npz")
conv, fresh = d["conv"], d["fresh"]
PROBE = 30
pick  = np.argmax(conv[:, :, PROBE - 1], axis=0)   # guard chọn ai
final = conv[:, :, -1]                              # (5, 20)
sel   = final[pick, np.arange(20)]                  # guard nhận được gì
best  = final.max(axis=0)                           # oracle
regret = 100 * (best - sel) / best
```

### Vẽ gì

Một panel, trục hoành = 20 kênh, trục tung = hối tiếc (%), **thang log** từ
$10^{-5}$ đến $10^{1}$.

- 20 chấm `RED` = hối tiếc thật của guard
- Đường ngang `GREY` đứt ở mức **10,27 %** = hối tiếc nếu chọn phải ứng viên tệ
  nhất, kèm nhãn `nếu chọn phải ứng viên xấu nhất`
- Chú thích trong hình: `chọn sai ứng viên tốt nhất ở 16/20 kênh — nhưng tệ nhất chỉ mất 0,001 %`

Khoảng cách giữa cụm chấm đỏ và đường đứt — **bốn bậc độ lớn** — là toàn bộ
thông điệp.

### Số để đối chiếu

```
q = P[chọn đúng ứng viên tốt nhất] = 0,20   (4/20 kênh)
hối tiếc: trung bình 0,00008 %   tệ nhất 0,00102 %
số kênh có hối tiếc > 0: 16/20
hối tiếc theo kênh:
[0, 0.0004, 0, 0, 0, 0, 0, 0, 0.0001, 0,
 0.0010, 0.0001, 0, 0, 0, 0.0001, 0, 0, 0, 0]
```

---

## Việc kèm theo — không phải hình, nhưng phải sửa cùng lúc

### Bullet slide 19 đang mô tả hình cũ

`fig_sumrate.png` đã được dựng lại từ `equal_channels_sumrate.npz`: panel trái
giờ vẽ **GA · HGA · Guarded transfer** trên **cùng 20 kênh** với panel phải, kèm
đường chấm mốc Fresh Evolver. Không còn đường MetaDE nào, và chi phí Evolver
**đã có mặt** trên hình.

Ba bullet hiện tại viết cho hình cũ và nay sai:

| Bullet hiện tại | Vấn đề |
|---|---|
| *"MetaDE reaches its plateau by generation 30…"* | hình không còn đường MetaDE |
| *"…the Evolver, which the left axis does not charge for"* | đường chấm chính là chi phí đó |
| *"Charge it, and guarded transfer still matches…"* | không còn tương phản để nói |

Nội dung thay thế, bám đúng hình mới:

- Guarded transfer chạm mốc Fresh Evolver ở khoảng thế hệ 25, rồi nằm trên nó.
- GA và HGA dùng cùng ngân sách nhưng dừng thấp hơn 0,78 % và 1,45 %.
- Cả ba đường, và cả bốn cột bên phải, đến từ **cùng 20 mẫu kênh**.

### Trạng thái đã đổi trong `RUN_FOR_SLIDES.md`

§2 ghi *"panel mismatch — việc duy nhất đang chặn slide 19/20"*. **Việc đó đã
xong** — `equal_channels_sumrate.npz` tồn tại và hình đã dùng nó. Cần cập nhật
mục đó.

---

## Trạng thái — 14/10/2026

Đã dựng xong cả ba hình, bằng `build_cost`, `build_blind_loss` và `build_race_regret`
trong `Demo_SlideFigures.py` (chạy qua `run_all.py figs`). Tất cả nền trắng.

* **A** — `fig_cost.png`: vạch hoà vốn ở 5.12, nhãn "R = 5.12 → profitable from the 6th".
  Đầu mút R = 20 ghi 7.30M (MetaDE) và 2.00M (guard).
* **B** — `fig_blind_loss.png`: chọn phương án B1. Dải xám chạy từ 1.05 đến 10, nhãn
  "nothing between 1% and 10%".
* **C** — `fig_race_regret.png`: trục log; các kênh có hối tiếc bằng 0 vẽ chấm rỗng ở đáy.

Mọi con số đối chiếu trong file này đều khớp dữ liệu.

Hình làm thêm (xem `RUN_FOR_SLIDES.md` §2b): `fig_guard_budget.png`,
`convergence_sumrate_guard5.png`, `fig_compute_cost.png`.

**Còn lại (làm tay):** dán các hình vào deck và thay ba bullet của slide 19 như mục
"Việc kèm theo" ở trên.


---

## Hình còn thiếu — ưu tiên cao (08/11/2026)

Lý do: `docs/RUI_RO_CAN_SUA.md`.

### `fig_scale.png` — sum-rate theo số user

Trả lời thẳng phản biện "K=10 là toy problem".

- **Nguồn:** `results/10_scenario_users/S1_M10_K*/` và `S1_M15_K*/` (12 cấu hình, đã chạy)
- **Trục x:** K = 10, 25, 50, 100, 150, 200
- **Trục y:** sum-rate trung bình (Mbps)
- **Đường:** MetaDE fresh, Guard k=5, GA, HGA — theo `docs/FIGURE_STYLE.md`
  (một panel, ★ / ▲ / ○, không chữ trong vùng vẽ)
- **Hai hình riêng** cho M=10 và M=15, hoặc một hình hai đường nét cho mỗi arm — chọn
  cái đọc được hơn khi in đen trắng
- Hàm mới trong `Demo_SlideFigures.py`: `build_scale()`

### `fig_theta_horizon.png` — vì sao Guard yếu ở K lớn

Phát hiện §28, hiện chưa có hình nào.

- **Nguồn:** `results/11_diagnose_metade/S1_M10_K{50,100,200}/`
- **Nội dung đề xuất:** scatter hạng-tại-thế-hệ-60 so với hạng-cuối, một điểm mỗi
  (kênh, θ). Spearman âm (−0,21 / −0,18 / −0,15) phải nhìn thấy được.
- Hoặc bar chart: Guard gốc / short4 / long, theo K — cho thấy `long` ở K=200 hơn 8,7 %

### `fig_pathloss_check.png` — đối chứng mô hình kênh (sau khi code R1)

- **Nguồn:** `results/13_pathloss_check/` (chưa có, xem `RUI_RO_CAN_SUA.md` R1 bước 3)
- Hai nhóm cột: `uma_r14` và `umi_2ghz`; bốn arm mỗi nhóm
- Thông điệp: giá trị tuyệt đối đổi, **tỉ lệ giữa các arm không đổi**
