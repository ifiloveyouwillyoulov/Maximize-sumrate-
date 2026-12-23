# Bài báo liên quan sau GECCO '24 — tra cứu 07/11/2026

Câu hỏi: GECCO '24 dùng **hàm nhân** (geometric mean). Ta dùng **hàm tổng có chặn đáy**
(sum-rate + sàn $R_k \ge R_{\min}$). Có ai làm như ta không? Có gì mới sau 2024?

Kết luận ngắn: **có**, và đều từ chính nhóm thầy Trịnh Văn Chiến. Ba bài 2025–2026
vừa mở rộng hàm mục tiêu sang tổng, vừa chuyển baseline sang DE. Nhưng **chưa ai
chuyển siêu tham số của DE giữa các mẫu kênh** — chỗ đứng của ta vẫn còn.

---

## 1. GECCO '24 thật sự tối ưu cái gì

Bài gốc trong `papers/02_bai_toan/` — phương trình (17a):

$$\underset{\{\alpha_{nk}\},\{\tilde\alpha_k\}}{\text{maximize}}\ \ f=\prod_{k=1}^{K} R_k$$

Nguyên văn: *"the popular choice is typically considered for the system utility
function as **Geometric mean utility**. The geometric mean offers a compromise
between balancing individual user performance and overall system utility."*

Bảng kết quả (Table 1, Fig. 5) đều đo *"fitness value of function Geometric Mean"*.
**Chỉ một hàm mục tiêu duy nhất. Không có sàn. Công suất cố định.**
Độ phức tạp vét cạn ghi là $O(2^{KN})$.

---

## 2. Bản mở rộng tạp chí — arXiv 2511.00887 (02/11/2025)

**"Fairness Designs for Load Balancing Optimization in Satellite-Cell-Free Massive
MIMO Systems"** — Trịnh Văn Chiến, Ngô Trần Anh Thư, Nguyễn Hoàng Lâm,
**Hiển Quốc Ngô**, **Symeon Chatzinotas**, Huỳnh Thị Thanh Bình.
<https://arxiv.org/abs/2511.00887>

Đây là bản journal của chính GECCO '24. Khác biệt đáng kể:

**a) Ba hàm mục tiêu thay vì một** — (20)/(21)/(22):

| | Công thức | Ghi chú của họ |
|---|---|---|
| Arithmetic mean | $\frac{1}{K}\sum_k R_k$ | *"disregards the experience of each individual, prioritizing the overall system utility"* |
| Geometric mean | $(\prod_k R_k)^{1/K}$ | *"a middle ground between the sum-rate and max-min utilities"* |
| Max-min | $\min_k R_k$ | *"provides an equal performance across the users"* |

→ **Hàm tổng đã được chính nhóm đó đưa vào.** Không còn là lựa chọn lạ.
Nhưng **vẫn không có ràng buộc sàn $R_k \ge R_{\min}$** — chỉ là ba hàm rời nhau.

**b) Thêm điều khiển công suất + HGA**, với **đúng cách mã hoá của ta**: (29) đặt
$p_k=\xi_k P_{\max,k}$, $\xi_k\in[0,1]$, rồi dùng SBX + polynomial mutation cho phần
thực và GA nhị phân cho phần liên kết. Đây chính là `power_fmax` và gene lai của ta.

**c) Độ phức tạp vét cạn sửa thành $O(4^K)$** (GECCO '24 ghi $O(2^{KN})$).

> **Việc phải làm:** luận văn đang trích GECCO '24. Nên trích bản 2511.00887 song song
> — nó mới hơn, đầy đủ hơn, và là chỗ "arithmetic mean utility" được chính nhóm đó
> công nhận.

---

## 3. Bài gần ta nhất về **hàm tổng chặn đáy** — arXiv 2604.11604 (13/04/2026)

**"Network-Assisted Full-Duplex Cell-Free Massive MIMO Systems Under Infeasible
Circumstances"** — Trịnh Văn Chiến, Bùi Trọng Đức, M. Mohammadi, Hiển Quốc Ngô,
Michail Matthaiou. <https://arxiv.org/abs/2604.11604>
(bản hội nghị ở GECCO '25)

Nguyên văn abstract:

> *"A long-term **total SE maximization** problem is formulated subject to a network
> operation model and **individual SE requirements** with limited power budget. Due to
> the intrinsic nonconvexity and **infeasible circumstances where some UEs might not be
> able to achieve the rate requirements**, we adapt **differential evolution** to design
> a low computational complexity algorithm…"*

**Đây đúng là công thức của ta**, chỉ khác hệ thống (full-duplex mặt đất thay vì
space-ground):

| | 2604.11604 | Luận văn này |
|---|---|---|
| Hàm mục tiêu | tổng SE | tổng sum-rate |
| Ràng buộc mỗi user | individual SE requirement | $R_k \ge R_{\min}$ |
| Khi không khả thi | chấp nhận bỏ vài UE | phạt $-\lambda\sum$ vi phạm |
| Thuật giải | DE | MetaDE / guarded transfer |

→ **Dùng bài này để bảo vệ lựa chọn hàm tổng có sàn.** Nó trả lời thẳng câu
*"sao không dùng geometric mean như bài gốc?"*: vì khi có yêu cầu dịch vụ tối thiểu
cho từng user, hàm nhân không diễn đạt được ràng buộc đó — nó chỉ phạt mềm, và
$R_k\to 0$ làm cả tích về 0 nên nó *quá* nhạy. Hàm tổng + sàn cứng tách bạch
"tổng thông lượng" và "không ai bị bỏ rơi" thành hai thứ đo được riêng.

---

## 4. Nhóm đó đã chuyển sang DE — arXiv 2607.21860 (23/07/2026)

**"Joint Load Balancing and Transmit Power Control for Energy Efficiency Maximization
in the Satellite-Cell-Free Massive MIMO Uplink"** — Ngô Trần Anh Thư, Lộ Hải Long,
Lê Đức Anh Vũ, Trịnh Văn Chiến, **Lajos Hanzo**. <https://arxiv.org/abs/2607.21860>

- **Nhiều vệ tinh LEO** (ta chỉ 1)
- Kênh **Rician tương quan không gian**, CSI không hoàn hảo — giống ta
- Mục tiêu **energy efficiency**, liên kết + công suất đồng thời
- Thuật giải: **Improved Differential Evolution (IDE)**

Hai điều đáng chú ý:
1. Baseline của lĩnh vực này **đã rời GA sang DE** trong năm 2026. Việc ta so với
   GA/HGA là so với thế hệ trước; nên nói rõ điều đó, hoặc thêm IDE vào baseline
   (repo đã có `alg/Alg_IDE.py`).
2. **EE quay lại.** Ta đã bỏ EE. Nếu hội đồng hỏi "sao không làm EE", câu trả lời
   trung thực là phạm vi, không phải EE không quan trọng.

---

## 5. Bối cảnh rộng — arXiv 2601.02175 (05/01/2026)

**"Single- and Multi-Objective Stochastic Optimization for Next-Generation Networks in
the Generative AI and Quantum Computing Era"** — Trịnh Văn Chiến, Bùi Trọng Đức,
Nguyễn Xuân Tùng, Nguyễn Văn Đức, W. Khalid, S. Chatzinotas, L. Hanzo.
<https://arxiv.org/abs/2601.02175>

Survey của chính nhóm thầy về stochastic optimization cho mạng 6G: load balancing,
EE, SE, đánh đổi nhiều mục tiêu. Dùng làm câu mở đầu chương tổng quan.

Thêm: **arXiv 2607.26209** — *"Evolutionary AP Switch ON/OFF Techniques for
Energy-efficient Cell-free Massive MIMO Networks"* (2026), cùng hướng EA cho cell-free.

---

## 6. Chỗ trống vẫn còn

Tra riêng về **chuyển siêu tham số của metaheuristic giữa các mẫu kênh**:
không có bài 2025–2026 nào làm. Toàn bộ "transfer learning" trong vô tuyến là
**mạng nơ-ron**, không phải siêu tham số của EA:

- Transfer learning for mixed-integer resource allocation (arXiv 1811.07107) — neural
- Meta-gating cho môi trường động (arXiv 2306.13277) — neural
- Meta-learning cho beamforming (arXiv 2011.00903) — neural

→ Luận điểm an toàn: **"transfer ở tầng siêu tham số của thuật toán tiến hoá, cho
bài toán liên kết space-ground, chưa thấy trong tài liệu"** — tránh chữ "first"
tuyệt đối (Gupta & Ong 2018 §III-A đã nêu ý tưởng chung).

---

## 7. Việc nên làm

| | Việc | Vì sao |
|---|---|---|
| 1 | Tải 4 bài trên vào `papers/02_bai_toan/` | thư mục bài toán đang có 1/10 file |
| 2 | Trích **2511.00887** song song với GECCO '24 | bản journal mới hơn, có arithmetic mean |
| 3 | Trích **2604.11604** ở mục phát biểu bài toán | bảo vệ hàm tổng + sàn cứng |
| 4 | Thêm một câu về **IDE (2607.21860)** ở phần baseline | baseline lĩnh vực đã chuyển sang DE |
| 5 | Vẫn cần **ITU-R M.2410** cho sàn 4,5 Mbps | §29 dựa hẳn vào nó, chưa có file |

---

# PHẦN II — Cây phả hệ của bài toán

Nguồn: trang công bố của thầy Trịnh Văn Chiến
<https://sites.google.com/site/chientrinhvn/publications> (đọc 07/11/2026).
Bài toán của ta không đứng một mình — nó là **một nhánh trong một dòng bài
kéo dài 2020→2026**, gần như toàn bộ cùng một nhóm tác giả.

## 8. Nền móng — mô hình hệ thống đến từ đâu

| Năm | Bài | Vai trò |
|---|---|---|
| 2015 | H. Q. Ngo, A. Ashikhmin, H. Yang, E. G. Larsson, T. L. Marzetta, **"Cell-Free Massive MIMO: Uniformly Great Service for Everyone"**, SPAWC | gốc của cell-free; ref [8] của GECCO '24 |
| 2020 | **Trịnh Văn Chiến**, E. Björnson, E. G. Larsson, **"Joint Power Allocation and Load Balancing Optimization for Energy-Efficient Cell-Free Massive MIMO Networks"**, IEEE TWC 19(10) 6798–6812 | gốc của cụm từ *load balancing* dùng xuyên suốt dòng bài này |
| **2023** | **Trịnh Văn Chiến, E. Lagunas, T. M. Hoang, S. Chatzinotas, B. Ottersten, L. Hanzo, "Space-Terrestrial Cooperation Over Spatially Correlated Channels Relying on Imperfect Channel Estimates: Uplink Performance Analysis and Optimization", IEEE TCOM 71(2) 773–791** · [arXiv 2212.10828](https://arxiv.org/abs/2212.10828) | ⭐ **Biểu thức ergodic throughput dạng đóng của ta đến từ đây.** Rician tương quan không gian, CSI không hoàn hảo, MRC. Là ref [11] của GECCO '24 và là gốc của `Func_RateClosedForm_Letter` |
| 2022 | Trịnh Văn Chiến et al., **"Power Allocation for Space-Terrestrial Cooperation Systems with Statistical Channel State Information"**, GLOBECOM | bản hội nghị của bài trên |

**Nếu chỉ đọc một bài ở mục này thì đọc TCOM 2023.** Mọi ký hiệu $\bar{\mathbf h}_k$,
$\mathbf R_k$, $\Theta_k$, MI$_k$, NO$_k$ trong luận văn đều truy về đó.

## 9. Cùng hệ thống, khác hàm mục tiêu — đây là "các biến thể"

Toàn bộ dùng chung mô hình kênh ở mục 8. Khác nhau **chỉ ở cái tối ưu**:

| Năm | Hàm mục tiêu | Bài |
|---|---|---|
| 2023 | **QoS từng user** (ràng buộc cứng) | Chiến, Lagunas, Ta, Chatzinotas, Ottersten, **"User Scheduling and Power Allocation for Precoded Multi-Beam High Throughput Satellite Systems with Individual Quality of Service Constraints"**, IEEE TVT 72(1) 907–923 (bản PIMRC 2021) |
| 2023 | **Sum throughput** + lập lịch (chấp nhận bỏ user) | Chiến, Hà An Lê, Hiển Quốc Ngô, Chatzinotas, **"Uplink Sum Throughput Analysis and Maximization for Integrated Satellite-Terrestrial Cell-Free Massive MIMO"**, GLOBECOM |
| 2024 | Sum throughput, bản tạp chí + GNN | Chiến, Hà An Lê, Tạ Hải Tùng, Ngô, Chatzinotas, **"Joint Uplink Power Allocation and User Scheduling in Satellite-Ground Cooperative Networks"**, IEEE IoT-J 11(20) 32883–32900 · [arXiv 2401.03754](https://arxiv.org/abs/2401.03754) |
| 2024 | **Geometric mean** (hàm nhân) | GECCO '24 — bài gốc của ta |
| 2025 | **Arithmetic / Geometric / Max-min**, thêm power control | **IEEE TAES 61(6) 16343–16356, 12/2025** · [arXiv 2511.00887](https://arxiv.org/abs/2511.00887) |
| 2026 | **Energy efficiency**, nhiều LEO, IDE | **IEEE TCOM 2026 (accepted)** · [arXiv 2607.21860](https://arxiv.org/abs/2607.21860) |
| **2026** | **Tổng SE + yêu cầu SE từng user + xử lý bất khả thi, giải bằng DE** | ⭐ **IEEE TWC 25, 15993–16008, 04/2026** · [arXiv 2604.11604](https://arxiv.org/abs/2604.11604) (bản GECCO '25) |

**Đọc bảng này là thấy ngay chỗ của ta:** hàng cuối là công thức của ta
(tổng + sàn cứng + DE), nhưng ở **hệ full-duplex mặt đất**. Hàng áp chót là
**hệ của ta** nhưng hàm mục tiêu là EE. **Ô giao của hai hàng đó — tổng + sàn cứng,
trên hệ space-ground — chính là luận văn này.** Đó là cách phát biểu đóng góp
an toàn nhất: không phải "đầu tiên dùng transfer", mà là **ô trống trong một bảng
có thật**.

## 10. Cùng bài toán, khác thuật giải — và đây là chỗ nguy hiểm

| Năm | Thuật giải | Bài |
|---|---|---|
| 2023 | **Improved DE** (IDE) | Chiến, Lê Văn Cường, Huỳnh Thị Thanh Bình, Ngô, Chatzinotas, **"Phase Shift Design for RIS-Aided Cell-Free Massive MIMO Using Improved Differential Evolution"**, IEEE WCL 12(9) 1499–1503 — ref [13] của GECCO '24 |
| 2024 | GA nguyên (F-ICGA / P-ICGA) | GECCO '24 |
| 2025 | **DE** xử lý ràng buộc bất khả thi | GECCO '25 / IEEE TWC 2026 |
| 2025 | IDE cho ước lượng kênh | Chiến, Nguyễn Hoàng Việt, Chatzinotas, Hanzo, IEEE TVT 74(12) 19903–19908 |
| 2025 | **GNN** cho sum ergodic SE | Nguyễn Xuân Tùng, Chiến, Ngô, Hwang, IEEE TVT 74(3) 5181–5186 |
| 2026 | **Improved DE** cho EE, nhiều LEO | IEEE TCOM 2026 · arXiv 2607.21860 |
| **2026** | ⚠️ **Quantum-Behaved PSO-DE** | **Ngô Trần Anh Thư, Trịnh Văn Chiến, "Quantum-Behaved PSO-DE for Ubiquitous Connectivity in Space-Terrestrial Cell-Free Massive MIMO Systems", GECCO 2026** |
| 2026 | ⚠️ **Evolutionary Multitask Optimization**, GPU pre-optimization | **Hồ Viết Đức Lương, Trần Lê Dũng, Lăng Hồng Nguyệt Anh, Trịnh Văn Chiến, "Evolutionary Multitask Optimization for Coupled Continuous Decision Spaces: A GPU-Accelerated Pre-optimization for Movable-Antenna-and-RIS-aided Systems", GECCO 2026** |
| nộp | Adaptive Quantum-Inspired PSO cho **joint AP-user association + power control** | Ngô Trần Anh Thư, Lê Hồng Nhung, Chiến, Tùng, Hanzo, Hwang |

### Hai cảnh báo

**⚠️ GECCO 2026 [C59] — QPSO-DE cho đúng bài toán của ta.** Cùng hệ space-terrestrial
cell-free, cùng nhóm. Nghĩa là baseline GA/HGA của ta **đi sau hai thế hệ**
(GA 2024 → DE 2025/2026 → QPSO-DE 2026). Phải nói rõ trong luận văn rằng GA/HGA là
baseline **của bài gốc GECCO '24**, không phải state of the art 2026. Nếu hội đồng có
người trong nhóm đó, câu hỏi này gần như chắc chắn được hỏi.

**⚠️ GECCO 2026 [C60] — Evolutionary Multitask + "pre-optimization".** Đây là bài
**gần ý tưởng của ta nhất** từ trước đến nay: multitask tức là dùng chung tri thức
giữa nhiều bài toán, "pre-optimization" tức là tính trước rồi tái dùng. Khác ta ở
chỗ nó chia sẻ **nghiệm**, còn ta chia sẻ **siêu tham số θ**. **Phải đọc bài này
trước khi phát biểu bất kỳ câu nào về tính mới.**

## 11. Lân cận — không dùng trực tiếp nhưng nên biết tên

- RIS + cell-free: Chiến, Ngô, Chatzinotas, Di Renzo, Ottersten, IEEE TWC 21(7) 5106–5128 (2022)
- ISAC + cell-free: Tùng, Giang, Chiến, Hoàng, Hanzo, IEEE TVT 75(1) 1597–1602 (01/2026)
- Beam placement phi địa tĩnh: Bùi Văn Phúc, Chiến, Lagunas, Grotz, Popovski, IEEE TVT 75(3) 4323–4335 (03/2026)
- Khảo sát NTN: M. M. Azari et al., **"Evolution of Non-Terrestrial Networks from 5G to 6G: A Survey"**, IEEE COMST 24(4) 2633–2672 (2022) — ref [2] của GECCO '24
- Khảo sát user-centric cell-free: H. A. Ammar et al., IEEE COMST 24(1) 611–652 (2021) — ref [1]

## 12. Thứ tự nên tải về `papers/02_bai_toan/`

| Ưu tiên | Bài | Vì sao |
|---|---|---|
| 1 | **TCOM 2023** (arXiv 2212.10828) | nguồn của biểu thức rate — đang dùng mà chưa trích file |
| 2 | **TWC 2026** (arXiv 2604.11604) | bảo vệ hàm tổng + sàn cứng |
| 3 | **TAES 2025** (arXiv 2511.00887) | bản journal của GECCO '24, có arithmetic mean |
| 4 | **TCOM 2026** (arXiv 2607.21860) | baseline đã chuyển sang IDE |
| 5 | **TVT 2023** QoS từng user | tiền lệ cho ràng buộc sàn |
| 6 | **GLOBECOM 2023** sum throughput | tiền lệ cho hàm tổng trong đúng hệ này |
| 7 | **GECCO 2026 [C60]** multitask pre-optimization | kiểm tra tính mới trước khi phát biểu |
| 8 | **ITU-R M.2410** | nền của sàn 4,5 Mbps, §29 |

---

*Tra ngày 07/11/2026. Abstract và thông tin xuất bản trích từ arXiv và trang công bố
của tác giả; số trang/số tập lấy từ trang công bố.*
