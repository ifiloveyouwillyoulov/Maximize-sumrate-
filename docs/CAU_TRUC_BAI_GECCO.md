# Cấu trúc bài GECCO — rút từ ba bài thật

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Chủ Nhật 22/11/2026. Mục 6 "Proposed" mô tả guard cũ (vòng đua 30 thế hệ). Từ PROGRESS §33, phương án chính là **V1**: chọn θ offline theo điểm 300 thế hệ trên kênh nguồn, không còn đua, 6.020 calls mỗi kênh. Thuật toán và sơ đồ ở `python/results/15_guard_variants/ALGORITHMS.md` và `figs_algorithms/`. Viết lại sau khi kết luận §33 được duyệt. Bản mô tả V1 cho bài (thay mục 6): `docs/PAPER_V1_METHOD.md` (Thứ Năm 26/11/2026). Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

Đọc trực tiếp ba bài GECCO trong `papers/02_bai_toan/` (08–22/11/2026):

| | Bài | Trang | Hình | Bảng | Alg. | Định lý/Bổ đề | Refs |
|---|---|---|---|---|---|---|---|
| **A** | GECCO '24 — User Association, Integer-Coded GA | 8 | 5 | 2 | 3 | 4 / 5 | ~14 |
| **B** | GECCO '26 — Quantum-Behaved PSO-DE | 9 | 6 | 1 | 2 | 3 / 4 | 39 |
| **C** | GECCO '26 — Evolutionary Multitask, GPU Pre-optimization | 9 | 8 | 1 | 1 | 0 / 0 | 23 |

A và B cùng một hệ thống với ta. C là bài gần ý tưởng transfer nhất.

---

## 1. Khung xương — giống nhau ở cả ba

```
1  INTRODUCTION
2  SYSTEM MODEL AND CHANNEL
3  UPLINK TRANSMISSION AND ERGODIC THROUGHPUT ANALYSIS
4  PROBLEM FORMULATION
5  PROPOSED ALGORITHM
6  NUMERICAL RESULTS
7  CONCLUSIONS
   ACKNOWLEDGMENT
   REFERENCES
```

**Bất biến quan trọng nhất:** mục *"Ergodic Throughput Analysis"* có trong **cả ba**.
Ở venue này, phần phân tích kênh dạng đóng là **bắt buộc**, không phải tuỳ chọn.

---

## 2. Dàn ý chi tiết từng bài

### A — GECCO '24 (8 trang)

```
1  INTRODUCTION
   · ~1 trang. Kết bằng "Our main contributions are summarized as
     follows: i) … ii) … iii) … iv) …"  (4 đóng góp, chạy trong một đoạn văn)
   · Đoạn cuối: "Notation:" — quy ước ký hiệu, 4–5 dòng
2  SYSTEM MODEL AND CHANNEL
   2.1  System and Channel Models
   2.2  Uplink Pilot Training Phase
3  UPLINK DATA TRANSMISSION AND ERGODIC THROUGHPUT
   3.1  Uplink Data Transmission
   3.2  Ergodic Throughput Analysis          ← Theorem 1 + chứng minh
4  FAIRNESS OPTIMIZATION FOR USER-CENTRIC INTEGRATED SYSTEM
   4.1  Problem Formulation                  ← (17a)-(17c)
   4.2  Global Optimum by an Exhaustive Search   ← Algorithm 1, O(2^KN)
5  LOW COMPUTATIONAL COMPLEXITY ALGORITHMS
   5.1  Fully Integer-Coded Genetic Algorithm (F-ICGA)   ← Algorithm 2
        5.1.1  Solution representation and Initialization
        5.1.2  Binary crossover operator
        5.1.3  Bit flip mutation operator
   5.2  Partially Integer-Coded GA (P-ICGA)              ← Algorithm 3
        5.2.1  Solution representation and Initialization
        5.2.2  Simulated binary crossover (SBX) operator
        5.2.3  Parameter-based mutation operator
   · Theorem 2: expected first hitting time
6  NUMERICAL RESULTS
7  CONCLUSIONS
```

### B — GECCO '26 QPSO-DE (9 trang)

```
1  INTRODUCTION                               ← "main contributions are: i) … ii) …"
2  SYSTEM ARCHITECTURE AND CHANNEL MODEL
   2.1  System Model and User Association
   2.2  Channel Modeling
   2.3  Uplink Pilot Transmission
3  UPLINK TRANSMISSION AND SPECTRAL EFFICIENCY
   3.1  Uplink Data Transmission Model
   3.2  Ergodic Throughput Analysis
   3.3  Ubiquitous Connectivity towards Fairness    ← phát biểu bài toán
4  QUANTUM-BEHAVED PSO-DE FOR JOINT ASSOCIATION AND POWER CONTROL
   4.1  Discussion                            ← vì sao chọn metaheuristic này
   4.2  Encoding and Population Initialization
   4.3  Quantum Update Strategy
   4.4  Differential Mutation Mechanism
   4.5  Complexity and Convergence Analysis
        4.5.1  Complexity
        4.5.2  Convergence                    ← Pr(Q ∩ S*_ε ≠ ∅) ≥ 1 − (1−P_q)^Q
5  NUMERICAL RESULTS
   5.1  Algorithm Performance Analysis        ← so thuật toán với nhau
   5.2  System Insight Analysis               ← rút ra bài học về hệ thống
6  CONCLUSIONS
```

### C — GECCO '26 Evolutionary Multitask (9 trang)

```
1  Introduction
2  Related Works                              ← DUY NHẤT trong ba bài có mục này
3  System Model and Problem Formulation
   3.1  Network geometry and constraints
   3.2  Channel model and MA–RIS coupling
   3.3  Multifactorial task definitions
4  The MGRAP Framework                        ← đặt TÊN cho framework
   4.1  Unified representation and Initialization
   4.2  Adaptive knowledge transfer mechanism
   4.3  Fitness evaluation via GPU parallelization
   4.4  Individual repairing mechanism
5  Experimental Results
   5.1  Simulation setup
   5.2  Numerical Results and Discussions
6  Conclusions
```

---

## 3. Bảy quy ước phải theo

1. **Đóng góp liệt kê bằng *i), ii), iii), iv)*** ngay cuối Introduction, viết **chạy
   trong một đoạn văn**, không xuống dòng thành bullet. Cả A lẫn B đều vậy.
2. **Đoạn "Notation:"** cuối Introduction — quy ước chữ đậm cho ma trận/vector,
   $(\cdot)^T$, $(\cdot)^H$, $\|\cdot\|$, $\mathbb{E}\{\cdot\}$, $\mathcal{CN}(\cdot,\cdot)$.
3. **Mục *Ergodic Throughput Analysis* là bắt buộc**, kèm **Theorem + Proof**. Bài nào
   cũng có. Proof được phép rút gọn: *"The detailed proof is omitted due to space
   limitations."*
4. **Phải có mục nghiệm tối ưu toàn cục bằng vét cạn**, kèm độ phức tạp $O(2^{KN})$
   hoặc $O(4^K)$, và câu "chỉ khả thi cho mạng nhỏ". Đây là cách biện minh cho
   metaheuristic.
5. **Thuật toán trình bày theo thứ tự cố định:** mã hoá nghiệm & khởi tạo → toán tử lai
   ghép → toán tử đột biến → độ phức tạp / hội tụ.
6. **Phải có lý thuyết về thuật toán**, không chỉ về kênh. A dùng *expected first hitting
   time*; B dùng cận xác suất hội tụ. **Đây là venue EC — họ đòi cái này.**
7. **Numerical Results chia hai phần:** so sánh thuật toán, rồi **rút ra nhận định về hệ
   thống** (B gọi là *System Insight Analysis*; A có bảng "% user nối vệ tinh / AP /
   cả hai"). Đừng chỉ đưa bảng thắng thua.

### Khác biệt đáng chú ý

- **Chỉ C có mục *Related Works* riêng.** A và B gói phần đó vào Introduction. Bài của
  ta **nên có mục riêng** — vì đóng góp của ta nằm ở chỗ *ô trống trong một bảng* (xem
  `SO_SANH_MO_HINH.md` §3.2), mà muốn chỉ ra ô trống thì phải bày cả bảng ra.
- **C đặt tên cho framework** (MGRAP). Nên làm theo. Đề xuất: **GTL — Guarded Transfer
  Learning**, hoặc **GuardDE**.
- Số tham khảo chênh rất rộng: 14 / 39 / 23. Ta đã có 25 bài trong `papers/`, dư sức.

---

## 4. Ánh xạ nội dung của ta vào khung

| Mục | Nội dung | Nguồn | Trạng thái |
|---|---|---|---|
| **1 Introduction** | 4 đóng góp i)–iv) | `SO_SANH_MO_HINH.md` §4 | ✍️ viết |
| **2 Related Works** | bảng hàm mục tiêu × hệ thống; chỉ ra ô trống | `SO_SANH_MO_HINH.md` §3.2 | ✅ có dữ liệu |
| **3 System Model** | 1 LEO + M AP, Rician tương quan, Rayleigh, MMSE | TCOM 2023 | ✅ |
| **4 Ergodic Throughput** | biểu thức dạng đóng, **đã kiểm Monte Carlo 0,04–0,16 %** | `README.md` §Validation | ✅ mạnh |
| **5 Problem Formulation** | **tổng + sàn cứng** $R_k\ge R_{\min}$ neo vào ITU-R M.2410; MINLP, $2^{110}$ | §29 | ✅ |
| **5b Global optimum** | vét cạn $O(2^{K(M+1)})$, không khả thi | — | ✍️ một đoạn |
| **6 Proposed: Guarded Transfer** | 6.1 MetaDE nền · 6.2 thư viện θ* · 6.3 cơ chế race · 6.4 **mô hình chi phí + cận** | `CONG_THUC_SLIDE.md` §2.5, `BANG_CHI_PHI.md` | ✅ đây là phần lý thuyết thuật toán mà venue đòi |
| **7.1 Algorithm Performance** | fixed-target runtime, ECDF, Wilcoxon/McNemar | §24 | ✅ **mạnh hơn cả ba bài kia** |
| **7.2 System Insight** | % user nối AP vs vệ tinh; sàn bite ở đâu; **θ-horizon** | §28, §29 | ⚠️ R8 |
| **8 Conclusions** | — | — | ✍️ |

**Điểm mạnh nhất của ta so với ba bài kia:** không bài nào báo cáo p-value hay đếm
objective calls. Mục 7.1 là chỗ ta **vượt chuẩn của venue**, không chỉ đạt chuẩn.

**Điểm phải vá trước khi viết:** R1 path loss, R2 quy mô, R3 baseline, R4 tính mới —
`RUI_RO_CAN_SUA.md`.

---

## 5. Ngân sách trang (GECCO sigconf, 8 trang + refs)

| Mục | Trang |
|---|---|
| 1 Introduction | 1,0 |
| 2 Related Works | 0,5 |
| 3 System Model | 1,0 |
| 4 Ergodic Throughput Analysis | 1,0 |
| 5 Problem Formulation + vét cạn | 0,75 |
| 6 Guarded Transfer (gồm mô hình chi phí) | 2,0 |
| 7 Numerical Results | 1,5 |
| 8 Conclusions | 0,25 |

Hình: **5–8**. Bảng: **1–2**. Algorithm block: **2–3**.

Hình ưu tiên, theo `FIGURE_STYLE.md` (một panel, ★/▲/○, không chữ trong vùng vẽ):
`fig_ours` (sơ đồ phương pháp) · `fig_sumrate_convergence_gen` · `fig_percall`
(phản chứng chi phí) · `fig_scale` (R2, chưa có) · `fig_minrate45` · `fig_blind_loss`.

---

## 6. Hai việc trước khi gõ chữ đầu tiên

1. **Ẩn danh.** GECCO phản biện kín. Mọi câu kiểu "nhóm thầy Chiến", "bài gốc của chúng
   tôi" phải thành trích dẫn trung tính. Skill `gecco-acm-paper` có checklist.
2. **Chốt đóng góp chính.** Ba lựa chọn, xếp theo độ an toàn trong
   `SO_SANH_MO_HINH.md` §4: thang đo đánh giá (an toàn nhất) · mô hình tổng+sàn (chắc) ·
   thuật toán guarded transfer (yếu nhất, vì R5). Khung bài đổi theo lựa chọn này.
