# Công thức cần thiết cho slide bảo vệ đồ án — bản đã sửa

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Thứ Tư 21/10/2026. Công thức hệ thống vẫn đúng. Riêng §2.5 dùng chi phí của guard cũ (N_guard = 8.500, tỉ số 42,9). Với V1 (PROGRESS §33): N = 20 × 301 = 6.020 calls, tỉ số ≈ 60,6, cộng 1.975.700 calls offline cho mỗi (M, K). Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

> **Bản này thay cho `main.pdf`.** Bản cũ lấy nguồn duy nhất là
> `PROJECT_SUMMARY_FOR_REPORT.md`, và `PROJECT_SUMMARY` thừa hưởng bốn lỗi từ
> `PAPER_DRAFT_EN.md`. Nay đã có **source code MATLAB gốc** lấy lại được
> (`orginal_code_source/Functions/`), nên mọi công thức dưới đây được đối chiếu
> trực tiếp với code chứ không với tài liệu.
>
> Danh sách thay đổi ở cuối file (§4).

**Nguyên tắc chọn:** tập công thức tối thiểu–đủ để người nghe hiểu (1) đang giải
bài toán gì, (2) giải bằng cách nào, (3) vì sao cách đó tốt hơn cách cũ. Không đi
sâu vào derivation của mô hình kênh (path loss, Bessel, spatial correlation) —
đó là phần kế thừa có trích dẫn.

---

## 1. Bài toán nghiên cứu

### 1.1 Phát biểu bài toán tối ưu (MINLP) ✅ *không đổi*

$$
\begin{aligned}
\max_{\mathbf x_s,\ \mathbf x_a,\ \mathbf p}\quad & f(\mathbf x_s,\mathbf x_a,\mathbf p)\\
\text{s.t.}\quad & 0\le p_k\le P_{\max}, && \forall k=1,\dots,K\\
& x_{sk}\in\{0,1\}, && \forall k,\ \forall s=1,\dots,S\\
& x_{mk}\in\{0,1\}, && \forall k,\ \forall m=1,\dots,M
\end{aligned}
$$

| Đại lượng | Ý nghĩa |
|---|---|
| $\mathbf x_s\in\{0,1\}^{K\times S}$ | Ma trận liên kết vệ tinh |
| $\mathbf x_a\in\{0,1\}^{K\times M}$ | Ma trận liên kết AP |
| $\mathbf p\in[0,P_{\max}]^K$ | Công suất phát của K user |
| $K,S,M$ | 10 UE, 1 vệ tinh, 10 AP |

MINLP vì có cả biến nhị phân lẫn liên tục. NP-khó: không gian nhị phân có
$2^{K(S+M)}=2^{110}\approx 1{,}3\times10^{33}$ tổ hợp.

---

### 1.2 Hàm mục tiêu Sum-Rate ⚠ *sửa phần diễn giải*

$$\max_{\mathbf x_s,\mathbf x_a,\mathbf p}\ \sum_{k=1}^{K}R_k\quad[\text{Mbps}]$$

> **SỬA:** bản cũ viết *"nghiệm tối ưu không ràng buộc luôn là kết nối tất cả và
> phát ở công suất tối đa"* — **sai, và đo được là sai**. Nối tất cả ở công suất
> tối đa là tối đa hoá **nhiễu**. Đo trên một mẫu kênh:
>
> | Nghiệm | Sum-rate |
> |---|---|
> | Gene toàn 1 (nối tất cả, công suất tối đa) | **148.52 Mbps** |
> | Nghiệm GA tối ưu | **272.70 Mbps** |
>
> Câu cũ còn tự mâu thuẫn: nếu nghiệm tối ưu hiển nhiên như vậy thì cần gì
> metaheuristic và $2^{110}$.
>
> **SỬA:** bỏ khẳng định *"landscape mượt (unimodal)"* — không có bằng chứng nào
> trong repo. Nếu muốn nói, chỉ nói mức quan sát: *"hội tụ nhanh trong thực
> nghiệm"*.

Sum-Rate **không có ràng buộc công bằng**: phép dò cơ sở đo được **trung vị tốc
độ mỗi người = 0.00 Mbps**. Đó là lý do có thêm Bài toán 3–5.

---

### 1.3 Hàm mục tiêu Energy Efficiency ⚠ *sửa công thức + diễn giải*

$$\text{EE}=\frac{\sum_{k=1}^{K}R_k\,[\text{bps}]}{P_{\text{total}}}\quad[\text{bits/Joule}]$$

$$P_{\text{total}} = P_{\text{user}}+P_{\text{AP,circuit}}+P_{\text{SAT,circuit}}+P_{\text{fh,AP}}+P_{\text{feeder,SAT}}$$

$$
\begin{aligned}
P_{\text{user}} &= \sum_{k=1}^{K}\Big(\tfrac{p_k}{0.4}+0.1\Big)\\[2pt]
P_{\text{AP,circuit}} &= M\,P\,(0.2) \;=\; 4\ \text{W}\\[2pt]
P_{\text{SAT,circuit}} &= S\,N\,(0.6) \;=\; 60\ \text{W}\\[4pt]
P_{\text{fh,AP}} &= \sum_{m=1}^{M}\Big(0.825 + 0.25\!\times\!10^{-9}\,\text{Load}_m\Big),
 && \text{Load}_m=\!\!\sum_{k:\,x_{mk}=1}\!\!R_k\,[\text{bps}]\\[2pt]
P_{\text{feeder,SAT}} &= \sum_{l=1}^{S}\Big(1.0 + 10\!\times\!10^{-9}\,\text{SatLoad}_l\Big),
 && \text{SatLoad}_l=\!\!\sum_{k:\,x_{kl}=1}\!\!R_k\,[\text{bps}]
\end{aligned}
$$

> **SỬA 1 — số hạng lưu lượng.** Bản cũ viết
> $P_{\text{backhaul}}=M\big(0.825+0.25\!\times\!10^{-9}\,\text{SumRate}\big)$,
> tức nhân **tổng sum-rate toàn mạng** với $M$. Code không làm thế:
> ```matlab
> for n = 1:num_aps
>     AP_rate_bps = Σ_{k: x_mk=1} RateCF(k)*1e6;   % tải RIÊNG của AP n
>     P_fh_AP = P_fh_AP + (P_0_AP + P_bt_AP*AP_rate_bps);
> end
> ```
> Chỉ **phần hằng số** mới tách ra thành $M\times0.825$. Kiểm chứng trên một
> nghiệm chỉ dùng vệ tinh (không AP nào tải gì): code cho đúng
> $M\times0.825=8.2500$ W, công thức cũ cho **8.9317 W** — tính tiền điện
> fronthaul cho lưu lượng không hề đi qua AP nào.
>
> Đây là **chỗ duy nhất** biến kết nối $x$ đi vào $P_{\text{total}}$. Viết sai là
> mất luôn sự phụ thuộc của EE vào association.
>
> **SỬA 2 — tên bị hoán.** Trong code, `0.825`/`0.25e-9` thuộc **phía AP**
> (`P_fh_AP`), còn `1.0`/`10e-9` thuộc **phía vệ tinh** (`P_feeder_SAT`). Bản cũ
> gọi ngược lại.
>
> **SỬA 3 — diễn giải 60 W.** Bản cũ: *"$P_{\text{SAT,circuit}}=60$ W áp đảo…
> vì vậy nghiệm tối ưu EE có xu hướng mạnh tránh dùng vệ tinh"*. **Không suy ra
> được.** 60 W là **hằng số** — code không đụng `AssociationMatrix` khi tính nó.
> Hằng số ở mẫu số không tạo ra xu hướng tránh hay ưu tiên vệ tinh; nó chỉ chia
> đều EE xuống.
>
> Hình phạt vệ tinh **thật** nằm ở chi phí mỗi bit trên feeder link:
> $P_{bt,\text{SAT}}=10\times10^{-9}$ so với $P_{bt,\text{AP}}=0.25\times10^{-9}$
> — **đắt gấp 40 lần mỗi bit/s đẩy qua vệ tinh**. *Đó* mới là số hạng phụ thuộc
> $x$, và là lý do nghiệm EE dè dặt với vệ tinh.

**Câu nên nói trên slide:** *"EE là một phân số mà công suất nằm ở cả tử lẫn mẫu,
nên tồn tại một điểm cân bằng bên trong, và vị trí điểm đó dịch theo từng mẫu
kênh. Sum-Rate không có mẫu số nên không có cái cân bằng đó."*

---

### 1.4 Rate / SINR dạng đóng ⚠ *sửa Noise và phạm vi tổng*

$$R_k=B\Big(1-\frac{\tau}{\tau_c}\Big)\log_2\!\big(1+\text{SINR}_k\big)$$

$$\text{SINR}_k=\frac{p_k\,|DS_k|^2}{\displaystyle\sum_{k'} p_{k'}\,\text{IUI}_{k',k}+\text{Noise}_k}$$

$$DS_k=\sum_{l=1}^{S}x_{kl}\Big(\|\bar h_{kl}\|^2+P_{us}\tau\,\mathrm{tr}(\Theta_{kl})\Big)+P\sum_{m=1}^{M}x_{mk}\,\gamma_{mk}$$

$$\boxed{\ \text{Noise}_k=\sigma_s^2\underbrace{\sum_{l}x_{kl}\big(\|\bar h_{kl}\|^2+P_{us}\tau\,\mathrm{tr}\Theta_{kl}\big)}_{\text{phần vệ tinh của }DS_k}+\ \sigma_a^2\underbrace{P\sum_{m}x_{mk}\gamma_{mk}}_{\text{phần AP của }DS_k}\ }$$

> **SỬA 1 — Noise.** Bản cũ: $\text{Noise}_k=DS_k\,\sigma_s^2/p_k$. Sai. Code:
> ```matlab
> Denomk = modeS*(sigma2s*LoSNormSqTotal + sigma2s*Pus*tau*TraceThetakTotal) ...
>        + modeA*sigma2a*P*AssociationMatrix(k, L+1:end)*GammaMatrixA(:,k);
> ```
> **Hai phương sai nhiễu khác nhau**, mỗi cái gắn với loại đường truyền của nó,
> và **không chia cho $p_k$**.
>
> **SỬA 2 — phạm vi tổng.** Bản cũ viết $\sum_{k'\neq k}$ bao trùm cả biểu thức.
> Chỉ **số hạng LoS kết hợp** mới loại $k'=k$; ba số hạng NLoS và số hạng AP cộng
> cho **mọi $k'$, kể cả chính nó** — đó là phần dư không kết hợp của cận UatF.

| Đại lượng | Ý nghĩa |
|---|---|
| $B$ | Băng thông, 100 MHz |
| $\tau,\tau_c$ | Pilot $\tau=K=10$; coherence block $\tau_c=10{,}000$ |
| $DS_k$ | Tín hiệu mong muốn, gồm phần vệ tinh và phần AP |
| $\text{IUI}_{k',k}$ | Giao thoa đa người dùng |
| $\bar h_{kl},\Theta_{kl}$ | Thành phần LoS và hiệp phương sai ước lượng vệ tinh |
| $\gamma_{mk}$ | Phương sai ước lượng kênh tại AP |

**Điểm nên nhấn:** $x$ xuất hiện trong $DS_k$ của chính user **và** trong
$\text{IUI}$ của mọi user khác. Đó là lý do **toán học** khiến association và
power không tách rời được — không phải nhận xét định tính.

**Nếu bị hỏi sâu:** *"Closed-form kế thừa có trích dẫn từ GECCO'24, đã validate
bằng Monte Carlo — sai số 0.04% / 0.16% / 0.15% trên ba mẫu kênh."*

---

## 2. Giải pháp đề xuất (MetaDE)

### 2.1 Gene Encoding ✅ *không đổi*

$$\text{Gene}\in[0,1]^{K(S+M)+K}=\big[\ \underbrace{\mathbf x_{\text{sat}}}_{K\times S}\ \big|\ \underbrace{\mathbf x_{\text{ap}}}_{K\times M}\ \big|\ \underbrace{\mathbf p}_{K}\ \big]$$

Độ dài $10\times11+10=120$. Phần nhị phân ngưỡng hoá tại **0.5**; phần thực nhân
với $P_{\max}$.

### 2.2 Không gian siêu tham số MetaDE ✅ *không đổi*

$$\theta=[F,\ CR,\ b_l,\ b_r,\ d_n,\ c_s]$$

| | Miền | Ý nghĩa |
|---|---|---|
| $F$ | $[0.65,\,0.95]$ | Hệ số scaling |
| $CR$ | $[0.7,\,1.0]$ | Xác suất lai ghép |
| $b_l,b_r$ | $\{1,2,3\}$ | Véc-tơ cơ sở: rand, best, pbest |
| $d_n$ | $\{1,2,3\}$ | Số cặp vi sai |
| $c_s$ | $\{1,2,3\}$ | Lai ghép: bin, exp, arith |

$3\times3\times3\times3=\mathbf{81}$ chiến lược DE (bài gốc dùng miền rộng hơn,
192 chiến lược).

### 2.3 Chi phí hai tầng ✅ *không đổi*

$$
\begin{aligned}
\text{Stage 1 (Evolver, chỉ run đầu)}:\ &12\times24\times20\times60=\mathbf{345{,}600}\\
\text{Stage 2 (Executor, mỗi run)}:\ &20\times300=\mathbf{6{,}000}
\end{aligned}
$$

### 2.4 Hiệu quả Transfer Learning ⚠ *bổ sung phạm vi*

$$
\begin{aligned}
\text{Không transfer (20 runs)}:\ &20\times(345{,}600+6{,}000)=7{,}032{,}000\\
\text{Có transfer}:\ &345{,}600+20\times6{,}000=465{,}600\\[4pt]
&\frac{7{,}032{,}000}{465{,}600}\approx\mathbf{15.1\times}
\end{aligned}
$$

Evolver chiếm **98%** chi phí một lần chạy ($345{,}600/351{,}600$). Bỏ được nó
chính là toàn bộ khoản tiết kiệm.

> **SỬA — phạm vi của "0% mất mát".** Con số 0% đo trên **Sum-Rate**, ở **ngân
> sách production** (pop 20 × 300 thế hệ). **Không** áp cho EE hay Bài toán 3–5:
> những hàm đó chưa có phép đo tương đương, và đúng vì thế mà Transfer mặc định
> **TẮT** cho chúng.
>
> Cách phát biểu an toàn: *"Tắt là mặc định. Bật là opt-in, chỉ khi có phép đo
> trực tiếp cho thấy không mất gì."* Đây là **chính sách**, không phải ngưỡng
> phần trăm — đừng bao giờ bảo vệ theo kiểu "10.6% chấp nhận được còn 14.0% thì
> không".

### 2.5 Chi phí tính toán thật: Guard k=5 so với Fresh MetaDE 🆕 *14/10/2026*

Câu hỏi: Guard có cấu trúc phức tạp hơn và dùng ít "bột" hơn (số lần gọi hàm mục
tiêu). Vậy nó có tốn nhiều "điện" hơn không (CPU dành cho phần việc riêng của
thuật toán)? Trả lời: **không**. Cả hai thuật toán dùng **cùng một bộ thực thi DE**
(`run_pde`) cho mọi lần gọi.

**Mô hình chi phí**

$$
T(A)=\sum_{j=1}^{N_A}\big(c_f+c_{op}(\theta_j)\big)+T_{meta}(A)
$$

- $c_f$: thời gian một lần gọi hàm mục tiêu ("bột").
- $c_{op}(\theta)=O\big(D(d_n+2)\big)+O(NP\log NP)\cdot\mathbb 1[\text{pbest}]$:
  đột biến, lai ghép và chọn lọc cho mỗi vector thử ("điện").
- $T_{meta}$: phần quản lý ngoài các lần gọi. Với Fresh là $O(I\cdot M\cdot 6)$
  (DE trên θ sáu chiều); với Guard là $O(k)$ (một argmax). Cả hai nhỏ không đáng
  kể so với $N\,c_f$.

**Số lần gọi** (khớp `paper_budget` và `paper_guard_calls` trong code)

$$
\begin{aligned}
N_{fresh}&=M\cdot NP\,[\,I(B+1)+(pB+1)\,]=12\cdot20\,[20\cdot61+301]=\mathbf{365{,}040}\\
N_{guard}&=k\cdot NP\,(P+1)+NP\,(G-P)=5\cdot20\cdot31+20\cdot270=\mathbf{8{,}500}
\end{aligned}
$$

Ký hiệu: $M=12$ là quần thể meta, $I=20$ vòng meta, $B=60$ thế hệ cơ sở, $p=5$ hệ
số power-up, $NP=20$, $k=5$, $P=30$ thế hệ đua, $G=300$.

**Mệnh đề (cận).** Các thành phần rời rạc của θ ($b_l,b_r,d_n\in\{1..4\}$,
$c_s\in\{1..3\}$) chỉ nhận hữu hạn giá trị, và CR chỉ ảnh hưởng độ dài vòng lặp lai
ghép, vốn bị chặn bởi $D$. Do đó với mọi θ: $c_{min}\le c_{op}(\theta)\le c_{max}$, và

$$
\frac{T_{guard}}{T_{fresh}}\;\le\;\frac{N_{guard}}{N_{fresh}}\cdot
\frac{c_f+c_{max}}{c_f+c_{min}}+\varepsilon .
$$

Phần tiết kiệm $N_{fresh}/N_{guard}=42{,}9$ chỉ bị nhân với một hệ số bị chặn.

**Số đo** (sum-rate, $D=120$; `Demo_ComputeCost.py`, `results/08_cost_and_resource/op_cost_grid.json`)

| Đại lượng | Giá trị |
|---|---|
| $c_f$ | 35,6 µs |
| $c_{op}$: min / trung vị / max trên 384 tổ hợp θ | 9,1 / 18,2 / 62,7 µs |
| Cận tệ nhất | Guard rẻ hơn **≥ 19,5×** với **mọi** θ |
| Dự đoán khi $c_{op}$ hai bên bằng nhau | 42,9× |
| Đo thực tế (5 kênh) | **42,5×** (0,50 s so với 21,29 s; cả hai 23 µs/call) |

**Tính cả chi phí dựng thư viện** ($L=5$ lần Fresh, làm một lần)

$$
R^*=\frac{L\,T_{fresh}}{T_{fresh}-T_{guard}}\approx\frac{L\,N_{fresh}}{N_{fresh}-N_{guard}}=\mathbf{5{,}12}
$$

Guard có lời từ bài toán thứ 6, theo calls cũng như theo CPU. Tại $R=20$: 116 s so
với 426 s CPU, và 2,00M so với 7,30M calls.

> **Cách phát biểu trong luận văn:** đây là *mô hình chi phí kèm cận*, không phải
> định lý thuần tuý. Phần chứng minh chỉ dựa vào code: hai thuật toán dùng chung bộ
> thực thi và $c_{op}$ bị chặn. Các hằng số $c_f$, $c_{min}$, $c_{max}$ là số đo
> trên một máy. Kết luận vẫn đứng vững trên máy khác, miễn là
> $(c_f+c_{max})/(c_f+c_{min})\ll 42{,}9$.
>
> **Lưu ý:** §2.3–2.4 ở trên là ngân sách của MetaDE *luận văn* (câu chuyện tháng 9).
> Câu chuyện hiện tại dùng MetaDE *bài báo* + Guard, với các con số ở mục này.

---

## 3. Ghi chú khi đưa lên Overleaf

- Khai báo toàn bộ ký hiệu ($K,S,M,N,P,\tau,\tau_c,B$) trong một bảng Notation ở
  đầu, dùng nhất quán.
- Công thức Rate/SINR là chỗ duy nhất nên có breakdown chi tiết nếu bị hỏi sâu.
  Chuẩn bị slide phụ với $\text{IUI}_{k',k}$ đủ ba số hạng — **kèm ghi chú phạm
  vi $k'$** như §1.4.
- Không cần đưa path loss, mẫu ăng-ten Bessel, véc-tơ lái mảng, ma trận tương
  quan không gian hay MMSE chi tiết vào slide chính.
- **Đừng để $P_{\text{total}}$ xuất hiện ở dạng rút gọn `M × SumRate`** — đó là
  lỗi đã sửa ở §1.3, và nếu hội đồng đối chiếu code sẽ thấy ngay.

---

## 4. Danh sách thay đổi so với `main.pdf`

| # | Chỗ | Bản cũ | Bản đã sửa |
|---|---|---|---|
| 1 | §1.4 Noise | $DS_k\sigma_s^2/p_k$ | $\sigma_s^2(\text{phần vệ tinh})+\sigma_a^2(\text{phần AP})$, không chia $p_k$ |
| 2 | §1.4 tổng nhiễu | $\sum_{k'\neq k}$ bao trùm | chỉ số hạng LoS kết hợp loại $k'=k$ |
| 3 | §1.3 (8)(9) | $M(\cdot+\text{SumRate})$ | $\sum_m(\cdot+\text{Load}_m)$ theo tải từng AP; tên fh/bh hoán lại |
| 4 | §1.3 diễn giải | "60 W ⇒ tránh vệ tinh" | 60 W là hằng số; hình phạt thật là $40\times$ chi phí mỗi bit trên feeder |
| 5 | §1.2 | "tối ưu = nối tất cả, công suất tối đa" | sai — 148.52 vs 272.70 Mbps |
| 6 | §1.2 | "landscape mượt, unimodal" | bỏ, không có bằng chứng |
| 7 | §2.4 | "0% mất mát" | thêm phạm vi: Sum-Rate, ngân sách production |

Lỗi 1–4 có mặt trong cả `PAPER_DRAFT_EN.md` và `PROJECT_SUMMARY_FOR_REPORT.md`.
Hai file đó đã được sửa kèm khối `⚠ ĐÃ SỬA` giải thích, bản sửa nằm ở
`docs/` trong thư mục này.
