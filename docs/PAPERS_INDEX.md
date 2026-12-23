# Thư mục bài báo

Hai nhóm. Tên file theo format **`năm_Tên_bài_báo.pdf`** (năm = năm xuất bản chính thức, không phải năm bản preprint).

```
papers/
├── 01_thuat_toan/   thuật toán, DE, meta-optimisation, benchmarking
└── 02_bai_toan/     hệ thống viễn thông, cell-free MIMO, space-ground
```

---

## 01_thuat_toan — 9 bài, sắp theo năm

| Năm | Bài / tác giả | Nguồn | Dùng ở đâu |
|---|---|---|---|
| 2002 | **A Racing Algorithm for Configuring Metaheuristics** (F-Race) — M. Birattari, T. Stützle, L. Paquete, K. Varrentrapp | GECCO | cơ chế guard = một vòng racing; trích cho tên gọi |
| 2011 | **Differential Evolution: A Survey of the State-of-the-Art** — S. Das, P. N. Suganthan | IEEE TEVC 15(1) | độ phức tạp O(NP·D·G); họ toán tử DE |
| 2013 | **A Survey of Techniques for Characterising Fitness Landscapes** — K. M. Malan, A. P. Engelbrecht | Information Sciences 241 | "không có thước đo landscape đơn lẻ" → lý do bỏ LCI |
| 2018 | **Hyperband: A Novel Bandit-Based Approach to Hyperparameter Optimization** — L. Li, K. Jamieson, G. DeSalvo, A. Rostamizadeh, A. Talwalkar | JMLR 18 | successive halving; guard = một vòng SH |
| 2018 | **Insights on Transfer Optimization: Because Experience is the Best Teacher** — A. Gupta, Y.-S. Ong | IEEE TETCI 2(1) | §III-A đã đề xuất tái dùng tri thức tuning → **chặn claim "first"** |
| 2020 | **Benchmarking in Optimization: Best Practice and Open Issues** — T. Bartz-Beielstein et al. | arXiv 2007.03488 | §7.5 tuned-vs-untuned → lý do phải tune GA/HGA |
| 2020 | **COCO: A Platform for Comparing Continuous Optimizers in a Black-Box Setting** — N. Hansen, A. Auger, R. Ros, O. Mersmann, T. Tušar, D. Brockhoff | arXiv 1603.08785 | fixed-target runtime, ECDF; calls là thước đo chính |
| 2021 | **Evolutionary Transfer Optimization — A New Frontier in Evolutionary Computation Research** — K. C. Tan, L. Feng, M. Jiang | IEEE CIM | khung sequential transfer; thuật ngữ |
| 2025 | **MetaDE: Evolving Differential Evolution by Differential Evolution** — M. Chen, C. Feng, R. Cheng | IEEE TEVC, doi:10.1109/TEVC.2025.3541587 | thuật toán gốc; Alg. 2 (PDE), Alg. 3 (MetaDE), Fig. 1–2 |

## 02_bai_toan — 17 tài liệu, sắp theo năm

Cây phả hệ đầy đủ và vai trò từng bài: `docs/RELATED_WORK_2025_2026.md`.

| Năm | Bài / tác giả | Nguồn | Dùng ở đâu |
|---|---|---|---|
| 2015 | **Cell-Free Massive MIMO: Uniformly Great Service For Everyone** — H. Q. Ngô, A. Ashikhmin, H. Yang, E. G. Larsson, T. L. Marzetta | SPAWC (arXiv 1505.02617) | gốc của khái niệm cell-free; ref [8] của GECCO '24 |
| 2017 | **Report ITU-R M.2410-0 — Minimum requirements related to technical performance for IMT-2020 radio interface(s)** | ITU-R | ⭐ nền của **sàn 4,5 Mbps** (§29): 0,045 bit/s/Hz × 100 MHz |
| 2017 | **Report ITU-R M.2412-0 — Guidelines for evaluation of radio interface technologies for IMT-2020** | ITU-R | Bảng 5 c) Rural-eMBB: **10 UEs per TRxP**, 700 MHz / 4 GHz, BS 35 m, UE 23 dBm, ISD 1732 m (A, B) / 6000 m (C, LMLC). Điều kiện đánh giá của mức 0,045 bit/s/Hz (thêm 18/11/2026) |
| 2022 | **Evolution of Non-Terrestrial Networks from 5G to 6G: A Survey** — M. M. Azari et al. | IEEE COMST 24(4) 2633–2672 | bối cảnh NTN; ref [2] của GECCO '24 |
| 2023 | **Space-Terrestrial Cooperation Over Spatially Correlated Channels Relying on Imperfect Channel Estimates: Uplink Performance Analysis and Optimization** — Trịnh Văn Chiến, E. Lagunas, T. M. Hoàng, S. Chatzinotas, B. Ottersten, L. Hanzo | IEEE TCOM 71(2) 773–791 | ⭐⭐ **nguồn của biểu thức rate dạng đóng**; gốc của `Func_RateClosedForm_Letter`; ref [11] của GECCO '24 |
| 2023 | **User Scheduling and Power Allocation for Precoded Multi-Beam HTS Systems with Individual Quality of Service Constraints** — Chiến, Lagunas, Tạ, Chatzinotas, Ottersten | IEEE TVT 72(1) 907–923 | tiền lệ cho **ràng buộc QoS từng user** |
| 2023 | **Uplink Sum Throughput Analysis and Maximization for Integrated Satellite-Terrestrial Cell-Free Massive MIMO** — Chiến, Hà An Lê, Hiển Quốc Ngô, Chatzinotas | GLOBECOM | tiền lệ cho **hàm tổng** trong đúng hệ này |
| 2023 | **Phase Shift Design for RIS-Aided Cell-Free Massive MIMO Using Improved Differential Evolution** — Chiến, Lê Văn Cường, Huỳnh Thị Thanh Bình, Ngô, Chatzinotas | IEEE WCL 12(9) 1499–1503 | gốc của IDE; ref [13] của GECCO '24 |
| 2024 | **On the Performance of User Association in Space-Ground Communications with Integer-Coded Genetic Algorithms** — Chiến, Ngô Trần Anh Thư, Nguyễn Hoàng Lâm, Huỳnh Thị Thanh Bình, Nguyễn Thị Mỹ Bình | GECCO '24 | ⭐ bài gốc: hệ thống, GA/HGA baseline, `Func_C_Gamma_Letter`. **Hàm nhân** (geometric mean) |
| 2024 | **Joint Power Allocation and User Scheduling in Integrated Satellite-Terrestrial Cell-Free Massive MIMO IoT Systems** — Chiến, Hà An Lê, Tạ Hải Tùng, Ngô, Chatzinotas | IEEE IoT-J 11(20) 32883–32900 | bản tạp chí của GLOBECOM 2023, thêm GNN |
| 2025 | **Fairness Designs for Load Balancing Optimization in Satellite-Cell-Free Massive MIMO Systems** — Chiến, Thư, Lâm, Ngô, Chatzinotas, Bình | IEEE TAES 61(6) 16343–16356 | ⭐ **bản tạp chí của GECCO '24**; thêm arithmetic / max-min + power control $\xi_k$ |
| 2026 | **Network-Assisted Full-Duplex Cell-Free Massive MIMO Systems Under Infeasible Circumstances** — Chiến, Bùi Trọng Đức, Mohammadi, Ngô, Matthaiou | IEEE TWC 25, 15993–16008 (GECCO '25) | ⭐⭐ **tổng SE + yêu cầu SE từng user + DE + xử lý bất khả thi** = công thức của ta |
| 2026 | **Joint Load Balancing and Transmit Power Control for Energy Efficiency Maximization in the Satellite-Cell-Free Massive MIMO Uplink** — Thư, Lộ Hải Long, Lê Đức Anh Vũ, Chiến, Hanzo | IEEE TCOM 74, 12639–12653, doi:10.1109/TCOMM.2026.3717002 (bản chính thức, thay bản arXiv 2607.21860 ngày 16/12/2026) | nhiều LEO, EE, **Improved DE** (SHADE + 2 toán tử pbest) — baseline lĩnh vực đã rời GA; so với HGA, PSO, SDE, RCGA, RS |
| 2026 | **Quantum-Behaved PSO-DE for Ubiquitous Connectivity in Space-Terrestrial Cell-Free Massive MIMO Systems** — Thư, Chiến | GECCO '26 | ⚠️ **đúng bài toán của ta, thuật giải mới hơn** |
| 2026 | **Evolutionary Multitask Optimization for Coupled Continuous Decision Spaces: A GPU-Accelerated Pre-optimization for Movable-Antenna-and-RIS-aided Systems** — Hồ Viết Đức Lương, Trần Lê Dũng, Lăng Hồng Nguyệt Anh, Chiến | GECCO '26 | ⚠️ **gần ý tưởng transfer của ta nhất** — đọc trước khi nói "mới" |
| 2026 | **Evolutionary AP Switch ON/OFF Techniques for Energy-efficient Cell-free Massive MIMO Networks** | arXiv 2607.26209 | cùng hướng EA cho cell-free |
| 2026 | **Single- and Multi-Objective Stochastic Optimization for Next-Generation Networks in the Generative AI and Quantum Computing Era** — Chiến, Đức, Tùng, Nguyễn Văn Đức, Khalid, Chatzinotas, Hanzo | arXiv 2601.02175 | survey — câu mở đầu chương tổng quan |

---

## Trạng thái nguồn

**Mọi claim trong luận văn đều đã có file chống lưng.**

| Claim | Nguồn |
|---|---|
| Biểu thức rate dạng đóng, Rician tương quan, CSI không hoàn hảo | TCOM 2023 |
| Sàn 4,5 Mbps | Report ITU-R M.2410-0, Bảng 1, Rural–eMBB uplink = 0,045 bit/s/Hz; §4.3: $R_{user}=W\times SE_{user}$ |
| Hàm tổng là lựa chọn hợp lệ trong hệ này | GLOBECOM 2023, TAES 2025 |
| Sàn cứng từng user là lựa chọn hợp lệ | TVT 2023, TWC 2026 |
| GA/HGA là baseline đúng của bài gốc | GECCO '24, TAES 2025 |
| State of the art hiện tại không còn là GA | WCL 2023, TCOM 2026, GECCO '26 QPSO-DE |
| Guard = racing / successive halving | Birattari 2002, Li 2018 |
| Không được dùng chữ "first" | Gupta & Ong 2018, GECCO '26 multitask |
| Calls là thước đo chính; phải tune baseline | Hansen 2020 (COCO), Bartz-Beielstein 2020 §7.5 |

### Tuỳ chọn, chưa cần

- **Cell-Free Massive MIMO Versus Small Cells** — Ngô, Ashikhmin, Yang, Larsson, Marzetta, IEEE TWC 16(3) 1834–1850, 2017 ([arXiv 1602.08232](https://arxiv.org/abs/1602.08232)). Bản tạp chí đầy đủ của bài SPAWC 2015; là bài người ta trích mặc định cho cell-free. Lấy nếu muốn trích chuẩn hơn.
- **3GPP TR 38.811 / TS 38.821** — kênh NTN, Rician κ, băng Ka. Chỉ cần nếu luận văn trích đích danh.
- **3GPP TR 38.901** — path loss UMa cho link AP. Như trên.

### Một chỗ phải sửa trong `PROGRESS.md` §29

Đang ghi *"ITU-R M.2410"*. Tên đúng là **Report ITU-R M.2410-0 (11/2017)** — là *Report*,
không phải *Recommendation*.

---

Ghi chú: `25_10_26 (3).pdf` ở thư mục gốc **không phải bài báo** — đó là bản render
của `docs/figures/fig_fresh_vs_guard.tex`. Để nguyên hoặc chuyển vào `docs/figures/`.
