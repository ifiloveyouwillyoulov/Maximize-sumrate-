# So sánh mô hình bài toán: luận văn này so với các bài của nhóm

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Chủ Nhật 08/11/2026.
> - §2b ("kết luận không phụ thuộc mô hình kênh") là **sai**, theo PROGRESS §31 kết luận 4 (duyệt Thứ Năm 19/11/2026); chưa sửa.
> - Diện tích: các bài dùng 15 km². Kết quả ở 15 km² nằm trong PROGRESS §32–§33.
>
> Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

Đọc trực tiếp từ PDF trong `papers/02_bai_toan/`, 07/11/2026.
Trả lời luôn câu hỏi §29 PROGRESS: **tần số 20 GHz cho link AP có sai không?**

---

## 1. Bảng so sánh mô hình

| | GECCO '24 | TAES 2025 | TCOM 2026 (EE) | GECCO '26 (QPSO-DE) | **Luận văn này** |
|---|---|---|---|---|---|
| Số vệ tinh | 1 LEO | 1 LEO | **$L$ LEO** | 1 LEO | 1 LEO |
| Độ cao | — | — | **300 km** | **300 km** | **400 km** |
| Anten vệ tinh | $M$ | $M$ | $M$ mỗi vệ tinh, tới 100 | tới 100 | 100 (10×10) |
| Gain vệ tinh | — | 26,9 dBi | 26,9 dBi | 26,9 dBi | 26,9 dBi |
| Số AP | $N$ | $N$ | $N$ | **30** | **10** |
| Anten mỗi AP | **1** | **1** | $P$ | **2–4** | **2** |
| Số user | 5 / 24 / 70 | — | — | **tới 60** | **10** |
| Băng thông | — | — | 100 MHz | 100 MHz | 100 MHz |
| Sóng mang | — | — | 20 GHz | 20 GHz | 20 GHz |
| Kênh vệ tinh | Rician + tương quan | Rician + tương quan | Rician + tương quan | **3GPP TR 38.811** | Rician κ=6,8 + tương quan |
| **Path loss AP** | 3GPP (R14) | 3GPP | 3GPP (R20) | **UMi: $128{,}1+37{,}6\log_{10} d_{km}$** | **UMa @ 20 GHz** |
| Biến quyết định | liên kết | liên kết **+ công suất $\xi_k$** | liên kết + công suất | liên kết + công suất | liên kết + công suất $\xi_k$ |
| Hàm mục tiêu | **nhân** (geometric) | nhân / **tổng** / max-min | **EE** | — | **tổng + sàn cứng** |
| Ràng buộc mỗi user | không | không | không | không | **$R_k\ge R_{\min}$** |
| Thuật giải | F-ICGA, P-ICGA | GA, HGA | **IDE** | **QPSO-DE** | MetaDE + guarded transfer |

### Đọc bảng

**Giống:** băng 20 GHz, 100 MHz, Rician tương quan cho vệ tinh, CSI không hoàn hảo,
MRC, gain 26,9 dBi, và **đúng cách mã hoá công suất $p_k=\xi_k P_{\max}$** của TAES 2025.

**Khác, theo thứ tự quan trọng:**

1. **Hàm mục tiêu + sàn cứng** — không bài nào trong nhóm có ràng buộc $R_k\ge R_{\min}$.
   Đây là đóng góp về mô hình. (Bài duy nhất có là TWC 2026, nhưng ở hệ full-duplex
   mặt đất.)
2. **Quy mô nhỏ hơn nhiều.** GECCO '24 báo cáo 24 user/30 AP và 70 user/50 AP;
   GECCO '26 tới 60 user/30 AP. Ta chỉ **K=10, M=10**. Đây là điểm yếu dễ bị hỏi
   nhất về mặt mô hình — §27/§28 đã chạy tới K=200 nhưng chưa đưa vào luận văn.
3. **Độ cao 400 km** (theo TCOM 2023) trong khi hai bài 2026 dùng **300 km**.
4. **AP có 2 anten** — GECCO '24 và TAES 2025 dùng AP **một anten**; TAES 2025 ghi rõ
   *"framework to support multi-antennas APs is straightforward"*. Ta đã mở rộng,
   hợp lệ, nhưng nên nói ra.
5. Noise figure: TAES 2025 dùng **6 dB / 1,3 dB** (AP / vệ tinh); ta dùng **7 / 1,2**
   (kế thừa từ mã MATLAB GECCO). Chênh nhỏ, nên thống nhất hoặc ghi chú.

---

## 2. Vụ 20 GHz — kết luận

### Code của ta làm đúng như bản gốc

`generatechannel.py:80` và `SourceCode-gecco/EAs/Rate.m:76` giống hệt nhau:

```matlab
betadB = -L1 - 20*log10(fc) - (43.42 - 3.1*log10(hbs))*log10(dist*1e3);
```

với `fc = 20` GHz. **Không phải lỗi của ta** — đây là mô hình 3GPP UMa NLOS
(TR 36.814, Release 14) tính ở 20 GHz, đúng như mã nguồn GECCO và đúng như TCOM 2023
tuyên bố ($f_c=20$ GHz + *"3GPP model (Release 14)"*).

### Nhưng nhóm đó đã đổi mô hình

GECCO '26 (QPSO-DE), nguyên văn:

> *"for terrestrial links, we adopt the 3GPP **Urban Micro (UMi)** path loss model given
> by $PL_{terr} = 128.1 + 37.6\log_{10}(d_{km})$ … The satellite link path loss follows
> the model defined in **3GPP TR 38.811**."*

Công thức đó **không chứa tần số** — nó là mô hình UMi hiệu chuẩn ở 2 GHz. Tức là họ
dùng 20 GHz cho **link vệ tinh**, còn **link mặt đất tính như ở 2 GHz**.

### Chênh lệch bao nhiêu

| $d$ | Ta @ 20 GHz | Cùng công thức @ 2 GHz | UMi của GECCO '26 |
|---|---|---|---|
| 0,5 km | 138,8 dB | 118,8 | 116,8 |
| 1 km | 150,4 | 130,4 | 128,1 |
| **3,4 km** (trung vị của ta) | **171,0** | 151,0 | **148,1** |
| 10 km | 189,1 | 169,1 | 165,7 |

**Ta suy hao hơn họ 22,9 dB ở khoảng cách trung vị.** Đó chính xác là lý do SNR link AP
có trung vị **−36 dB** và AP gần như không đóng góp gì (§29).

### Vậy ai đúng?

Cả hai đều "đúng theo tài liệu họ trích", nhưng:

- **TR 36.814 UMa chỉ hợp lệ 2–6 GHz.** Dùng ở 20 GHz là **ngoài miền hợp lệ**.
  Mô hình đúng cho 20 GHz mặt đất là **3GPP TR 38.901** (hợp lệ 0,5–100 GHz).
- GECCO '26 tránh vấn đề bằng cách dùng công thức không phụ thuộc tần số — hợp lý
  hơn về kết quả, nhưng kém nhất quán về mặt vật lý.

### Nên làm gì

**Không cần chạy lại.** Ba cách, chọn một:

**(a) Giữ nguyên, nói rõ.** Thêm một câu: *"Mô hình suy hao link AP kế thừa nguyên văn
từ mã nguồn của [GECCO '24] để kết quả so sánh được. Ở $f_c=20$ GHz, mô hình UMa
Release 14 nằm ngoài miền hợp lệ 2–6 GHz, khiến link AP yếu hơn thực tế khoảng 23 dB;
hệ quả là lời giải nghiêng về vệ tinh."* — Trung thực, rẻ, và **biến một lỗ hổng thành
một quan sát**.

**(b) Thêm một kịch bản đối chứng** dùng $PL=128{,}1+37{,}6\log_{10} d_{km}$ như
GECCO '26, chạy lại sum-rate để xem kết luận về guard có đổi không. Tốn vài giờ.
Dự đoán: **không đổi**, vì guard so với fresh/GA/HGA trên *cùng* một mô hình kênh —
mọi arm đều chịu cùng suy hao.

**(c) Chuyển sang TR 38.901 UMa.** Đúng nhất về vật lý, nhưng phải viết lại
`generatechannel.py` và chạy lại toàn bộ. Không đáng trước ngày bảo vệ.

> **Khuyến nghị: (a) ngay, (b) nếu còn thời gian.** Điểm then chốt để nói với hội đồng:
> kết luận của luận văn là **so sánh giữa các thuật toán trên cùng một mô hình kênh**,
> nên nó không phụ thuộc vào việc mô hình đó hiệu chuẩn ở 2 hay 20 GHz.

---

## 2b. Câu trả lời ngắn nếu bị hỏi về 20 GHz

> *"Thưa thầy, mô hình suy hao link AP em lấy nguyên từ mã nguồn của bài GECCO 2024 để
> kết quả so sánh được với họ. Em có kiểm lại: mô hình UMa Release 14 chỉ hợp lệ từ 2
> đến 6 GHz, nên tính ở 20 GHz thì link AP bị thiệt khoảng 23 dB so với mô hình mà bài
> GECCO 2026 của chính nhóm dùng. Hệ quả là trong hệ của em, vệ tinh gánh gần như toàn
> bộ.*
>
> *Nhưng kết luận của em là so sánh giữa các thuật toán **trên cùng một mô hình kênh** —
> guard, fresh, GA, HGA đều chịu đúng suy hao đó. Nên con số 43 lần và các kiểm định
> không đổi theo lựa chọn này."*

---

# 3. So sánh bốn trục — chuẩn bị viết báo

Bốn trục: **hệ thống**, **bài toán**, **thuật giải**, **thang đo**.
Mỗi trục chia *giống* (nên nói rõ là giống, để thừa hưởng tính chính danh) và
*khác* (chỗ đóng góp, hoặc chỗ bị đâm).

## 3.1 Hệ thống

### Giống — nên viết rõ

| | |
|---|---|
| Kiến trúc | 1 LEO + nhiều AP mặt đất, user-centric cell-free, **uplink** |
| Kênh vệ tinh | Rician + tương quan không gian (Gaussian local scattering) |
| Kênh AP | Rayleigh, 3GPP path loss |
| CSI | không hoàn hảo, ước lượng MMSE, pilot trực giao |
| Bộ thu | MRC + use-and-then-forget capacity bound |
| Băng | 100 MHz @ 20 GHz, coherence block 10.000 |
| Gain vệ tinh | 26,9 dBi |
| Biểu thức rate | TCOM 2023 — **chung một gốc** |

> *We adopt the system model of [TCOM 2023] and the association framework of
> [GECCO '24], so that our results are directly comparable with theirs.*

### Khác

Bảng ở §1. Mức rủi ro: quy mô (🔴 R2) và path loss (🔴 R1) là hai cái nặng; độ cao,
anten/AP, noise figure, gain AP là nhẹ (🟡 R12).

## 3.2 Bài toán

### Giống

Biến quyết định **giống hệt TAES 2025**: liên kết nhị phân $\alpha_{nk},\tilde\alpha_k$
cộng công suất chuẩn hoá $p_k=\xi_k P_{\max}$, $\xi_k\in[0,1]$. MINLP, NP-hard,
vét cạn $O(4^K)$.

### Khác — đây là đóng góp mô hình

| Bài | Hàm mục tiêu | Ràng buộc/user | Hệ |
|---|---|---|---|
| GECCO '24 | **nhân** (geometric) | không | space-ground |
| TAES 2025 | nhân / **tổng** / max-min | không | space-ground |
| GLOBECOM '23 | **tổng** + scheduling | không (bỏ user) | space-ground |
| TVT 2023 | — | **QoS/user** | HTS multi-beam |
| TCOM 2026 | **EE** | không | multi-LEO |
| TWC 2026 | **tổng SE** | **SE/user** + infeasibility | full-duplex **mặt đất** |
| **Ta** | **tổng** | **$R_k\ge R_{\min}$ cứng** | **space-ground** |

**Phát biểu chuẩn:** tổng + sàn cứng đã có (TWC 2026) nhưng ở hệ mặt đất; space-ground
đã có tổng (GLOBECOM '23) và QoS/user (TVT 2023) nhưng **chưa bao giờ cùng lúc**.
Ô giao là của ta — *"ô trống trong một bảng có thật"*, an toàn hơn nhiều so với
"đầu tiên".

**Một điểm khác ít ai để ý:** $R_{\min}$ của ta **không tự đặt** — suy từ
Report ITU-R M.2410-0, Bảng 1, Rural–eMBB uplink 0,045 bit/s/Hz × 100 MHz = 4,5 Mbps.
Các bài kia không neo ngưỡng vào chuẩn nào. **Nhấn mạnh điều này.**

**Vì sao sàn cứng hợp lý trong thực tế** (dùng khi bị hỏi):

1. Nhà mạng không muốn *công bằng*, họ muốn *đủ rồi thì thôi*. Max-min nâng user tệ
   nhất **vô hạn** kể cả khi họ chỉ cần 4,5 Mbps; geometric mean không có mốc nào.
   Sàn = max-min **biết dừng đúng chỗ**, rồi tối đa hoá tổng.
2. **3GPP TS 23.501, Bảng 5.7.4-1**: luồng **GBR** có tham số **GFBR** — tốc độ bit
   *được bảo đảm* cho luồng. Đó chính xác là $R_k\ge R_{\min}$, có hợp đồng phía sau.
   Không có tham số 3GPP nào tên "geometric mean throughput".
3. **ITU-R M.2410** đo **phân vị thứ 5**, không đo trung bình — chuẩn vốn đã dạng sàn.
4. Vệ tinh bán theo **CIR — Committed Information Rate**.
5. **Số liệu của ta chứng minh sàn có tác dụng:** không có sàn thì **mọi thuật toán,
   mọi kênh** đều bỏ rơi user tệ nhất về 0. Có sàn 4,5 Mbps: Guard 20/20, GA/HGA mặc
   định 19/20 (user tệ nhất 2,72 Mbps).

Điểm yếu đi kèm: sàn cứng có thể **bất khả thi**. Đừng né — đó đúng là vấn đề TWC 2026
dành cả bài để xử lý, và trong thực tế nhà mạng **từ chối nhận user**. Hàm phạt
$-\lambda\sum$ vi phạm chính là mô hình mềm của admission control.

## 3.3 Thuật giải

### Giống
Metaheuristic trên không gian hỗn hợp nhị phân + thực; đối chứng với vét cạn ở quy mô nhỏ.

### Khác

| 2023 | 2024 | 2025 | 2026 | **Ta** |
|---|---|---|---|---|
| IDE (RIS) | F-ICGA / P-ICGA | GA+HGA, DE | IDE, **QPSO-DE** | **MetaDE + guarded transfer** |

⚠️ Xem R3. **Khác về bản chất:** mọi bài của họ đề xuất *một thuật toán mới cho một bài
toán*. Ta đề xuất *một cách tái dùng công sức tuning qua nhiều bài toán*. Trục khác hẳn
— guarded transfer **không cạnh tranh** với QPSO-DE mà **cộng được vào nó**, vì guard
dùng được với bất kỳ executor nào. Viết theo hướng **orthogonal contribution**.

## 3.4 Thang đo đánh giá — chỗ ta hơn hẳn họ

Phần này hiện đang bị đánh giá thấp. **Không bài nào trong nhóm báo cáo p-value hay đếm
objective calls.**

| | Họ | Ta |
|---|---|---|
| Thước đo | fitness cuối + đường hội tụ theo thế hệ | **objective calls** (COCO), fixed-target runtime, ECDF |
| Kiểm định | **không có** | Wilcoxon cặp, McNemar, p-value cho mọi claim |
| Baseline tuning | mặc định | **tuned vs untuned** (Bartz-Beielstein §7.5), 21 cấu hình LHD |
| Chi phí thuật toán | không báo cáo | CPU tách objective/overhead; quét **384 θ**; cận $\ge 19{,}5\times$ |
| Chi phí tuning | không tính | **tính vào tổng**, break-even $R^*=5{,}12$ |

Đây là **đóng góp phương pháp luận độc lập** với đóng góp thuật toán, và an toàn hơn
nhiều vì không ai bác được. Nếu claim thuật toán bị yếu (R5), claim này vẫn đứng.

---

# 4. Ba đóng góp, xếp theo độ an toàn

1. **An toàn nhất — phương pháp đánh giá.** Lần đầu bài toán này được đánh giá theo
   chuẩn COCO / Bartz-Beielstein, có kiểm định thống kê và hạch toán chi phí đầy đủ
   (kể cả chi phí tuning của baseline).
2. **Chắc — mô hình.** Tổng + sàn cứng neo vào Report ITU-R M.2410-0, trên hệ
   space-ground. Ô trống có thật trong bảng §3.2.
3. **Yếu nhất, cần cẩn thận — thuật toán.** Guarded transfer rẻ hơn 43× với cùng chất
   lượng so với fresh MetaDE. Nhưng chỉ hơn GA tune có ý nghĩa **ở sàn 4,5 Mbps**
   (p = 0,017), **không** hơn ở sum-rate không ràng buộc (p ≈ 1). Xem R5.

# 5. Bốn chỗ reviewer sẽ đâm

| | Sẽ hỏi | Trả lời ở |
|---|---|---|
| 1 | *"K=10 là toy problem"* | R2 — dữ liệu K≤200 đã có |
| 2 | *"GA/HGA lỗi thời"* | R3 — thừa nhận + trích QPSO-DE, IDE |
| 3 | *"Path loss sai tần số"* | R1 — tự khai, kết luận là so sánh nội bộ |
| 4 | *"Transfer không mới"* | R4 — bỏ chữ "first", đọc GECCO '26 [C60] trước |

Sổ rủi ro đầy đủ 16 mục: **`docs/RUI_RO_CAN_SUA.md`**.
