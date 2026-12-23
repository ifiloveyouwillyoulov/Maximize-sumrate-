# OPS-DE cho mạng Cell-Free Massive MIMO Vệ tinh–Mặt đất

*Cập nhật: 16/12/2026 — Gói mã nguồn, dữ liệu tái lập kết quả và bản thảo bài báo nộp GECCO 2027 (track RWA).*

> **Trạng thái mới nhất (13–16/12/2026):**
> - **Bản thảo chính thức:** `paper/main6.tex` (vừa khít 8 trang nội dung theo chuẩn ACM `sigconf`, đã hoàn thiện Introduction, bỏ Algorithm 2 — bản dự phòng còn Algorithm 2 lưu ở `paper/main6_v2.tex`), kèm tài liệu bổ trợ `paper/main6_supplementary.tex` (chứng minh đầy đủ các Mệnh đề 3.1–3.6), `paper/refs.bib` (36 trích dẫn) và 6 hình PDF chuẩn in trong `paper/figures/`.
> - **Code đánh giá nhanh theo Algorithm 1 (14/12/2026):** `RateModel` mặc định dùng `method="load"` ($O(UA + U^2)$ bằng cách cộng tải $L_a$ theo từng AP trước, nhanh gấp ~2,9 lần ở cỡ 100/300). Đặt `METADE_EVAL=matrix` nếu cần tái lập khớp từng bit các đường chạy trước ngày 14/12; bản vá thời gian chạy đề xuất cho bài báo nằm ở `docs/pending_main6_code_14_12.patch`.
> - **Nhật ký & quy tắc:** Quy tắc viết bài và ghi chú phản biện ở `paper/PAPER_ONLY.md`, quy định nộp bài ở `paper/YEU_CAU_GECCO.md`, toàn bộ nhật ký nghiên cứu (§1–§36) ở `docs/PROGRESS.md`.

---

## 1. Tóm tắt bài toán & phương pháp

1. **Bài toán:** Một vệ tinh LEO ($N = 100$ anten, cao 400 km) và $A$ trạm thu mặt đất (AP, mỗi trạm $W = 2$ anten) cùng thu tín hiệu đường lên (uplink) của $U$ người dùng một anten trên vùng vuông $15\text{ km}^2$ (băng tần Ka 20 GHz, $B = 100\text{ MHz}$). Với mỗi người dùng $u$, cần quyết định tập trạm phục vụ ($z_u \in \{0,1\}$, $y_{au} \in \{0,1\}$) và hệ số công suất phát ($\eta_u \in [0,1]$, $q_u = \eta_u q_{\max}$), sao cho **tổng thông lượng $\sum_u R_u$ lớn nhất** đồng thời **mọi người dùng đều đạt tối thiểu $r_{\min} = 4{,}5\text{ Mbps}$** (mức IMT-2020 trong Report ITU-R M.2410-0).
2. **Hàm điểm ưu tiên khả thi $J$:** Nếu mọi người dùng đều đạt sàn, $J = \sum_{u=1}^U R_u > 0$. Nếu có người dùng dưới sàn, $J = -\sum_{u=1}^U \max(0, r_{\min} - R_u) \le 0$ (tổng phần thiếu hụt). Nhờ đó mọi nghiệm khả thi luôn xếp trên mọi nghiệm không khả thi, và các nghiệm chưa khả thi vẫn có hướng dẫn tìm kiếm rõ ràng.
3. **Vấn đề của MetaDE & chạy thử ngắn:** DE phụ thuộc mạnh vào bộ tham số $\theta = (F, C_r, v_1, v_2, m, \chi)$. MetaDE (Chen et al., IEEE TEVC 2025) tự tiến hoá $\theta$ nhưng tốn **365.040 lượt gọi hàm mục tiêu** cho mỗi kênh mới. Chấm điểm ứng viên $\theta$ bằng các lần chạy ngắn (30–60 thế hệ) bị sai lệch nặng (*short-run ranking mismatch*): tương quan hạng Spearman giữa thế hệ 30 và thế hệ 300 âm ở 10/17 cỡ mạng của S1, làm cách chọn bằng lần chạy ngắn (`Short-run pick`) chọn trúng $\theta$ tốt nhất ít hơn cả chọn ngẫu nhiên ($3{,}5/20$ so với $4/20$ kênh).
4. **Đề xuất OPS-DE** (*Differential Evolution with Offline Parameter Selection* — trong code/log gọi là **guard V1** hoặc **HMT**):
   - **Chọn tham số một lần cho mỗi cỡ mạng** (trên $S = 5$ kênh huấn luyện, seed `8000–8004`): chạy MetaDE trên từng kênh huấn luyện để sinh 5 ứng viên $\{\theta^\star_1,\dots,\theta^\star_5\}$, sau đó chấm từng ứng viên trên cả 5 kênh huấn luyện bằng **lần chạy DE dài đúng bằng lúc giải thật** ($G = 300$ thế hệ = 6.020 lượt gọi) và chọn $\hat{\theta}$ có hạng trung bình tốt nhất ($\Phi_{\mathrm{sel}} = 1.975.700$ lượt gọi một lần).
   - **Giải mỗi kênh mới:** chỉ chạy **một lần DE** với $\hat{\theta}$ trong 300 thế hệ (**6.020 lượt gọi** — ít hơn full MetaDE **60,6 lần**/kênh, hoà vốn từ kênh thứ 6: $R^\star \approx 5{,}5$).

---

## 2. Kết quả thực nghiệm chính (`paper/main6.tex`)

- **Bộ dữ liệu (21 cỡ mạng trên $15\text{ km}^2$, sàn 4,5 Mbps):**
  - **S1 (17 cỡ):** `10/10, 20/20, 30/24, 30/30, 40/40, 50/50, 70/50, 30/60, 50/70, 70/70, 50/100, 100/100, 60/125, 70/150, 80/200, 90/250, 100/300` ($D$ lên tới $30.600$).
  - **S1-small (4 cỡ nhỏ của các bài trước):** `3/5, 4/5, 5/5, 15/15`.
  - Mỗi cỡ gồm 5 kênh huấn luyện (`8000–8004`), 20 kênh test (`8100–8119`) và 20 kênh unseen hoàn toàn mới (`8200–8219`).
- **So sánh công bằng cùng ngân sách 6.020 lượt gọi/kênh** (kiểm định Wilcoxon hai phía ghép cặp theo từng cỡ mạng, $p < 0{,}05$, chiều theo Vargha–Delaney $\hat{A}_{12}$):

| OPS-DE so với đối thủ | S1 test (17 cỡ) | S1 unseen (17 cỡ) | S1-small test (4 cỡ) | S1-small unseen (4 cỡ) | Tổng 21 cỡ (test / unseen) |
|---|---|---|---|---|---|
| **GA** (GECCO '24) | 11 / 6 / 0 | 14 / 3 / 0 | 4 / 0 / 0 | 4 / 0 / 0 | **15/6/0** \| **18/3/0** |
| **HGA** (IEEE TAES '25) | 10 / 7 / 0 | 14 / 3 / 0 | 4 / 0 / 0 | 4 / 0 / 0 | **14/7/0** \| **18/3/0** |
| **L-SHADE** (CEC '14, $20 \to 4$) | 17 / 0 / 0 | 17 / 0 / 0 | 2 / 2 / 0 | 3 / 1 / 0 | **19/2/0** \| **20/1/0** |
| **Original DE** (rand/1/bin) | 17 / 0 / 0 | 17 / 0 / 0 | 4 / 0 / 0 | 4 / 0 / 0 | **21/0/0** \| **21/0/0** |
| **Full MetaDE** (365.040 lượt) | 8 / 8 / 1 | — | 0 / 1 / 3 | — | **8/9/4** |

- **Số kênh đạt sàn trên toàn bộ 420 kênh test (21 cỡ × 20 kênh):**
  - **OPS-DE:** đạt **346/420** (trượt **74** kênh) — sát Full MetaDE (**348/420** với chi phí gấp 60,6 lần).
  - **L-SHADE:** đạt **304/420** (trượt 116); **GA:** đạt **266/420** (trượt 154); **HGA:** đạt **253/420** (trượt 167); **Original DE:** đạt **249/420** (trượt 171); **Random search (6.020 lượt):** đạt **63/420**; **Bật hết liên kết & công suất tối đa:** đạt **5/420**.
  - Ở các mạng đông tải lớn (`90/250`, `100/300`), GA, HGA và Original DE đạt sàn **0/20** kênh, trong khi OPS-DE đạt **16/20** và **9/20** kênh.

---

## 3. Bảng ánh xạ tên gọi (Bài báo ↔ Code / Log)

| Tên trong `main6.tex` | Tên trong code / log | Ý nghĩa & vị trí cài đặt |
|---|---|---|
| **OPS-DE** | `HMT`, `guard V1`, `lib5-src` | Chọn 1 trong 5 $\theta^\star$ bằng run dài 300 thế hệ trên 5 kênh huấn luyện (`metade/examples/hmt_minimal.py`, `Scenario_GuardVariants.py`) |
| **Short-run pick** | `Race`, `guard V0` | Ablation: đua 5 $\theta^\star$ trong 30 thế hệ trên kênh mới rồi chạy tiếp ứng viên dẫn đầu tới 300 thế hệ (8.500 lượt gọi) |
| **All-candidates** | `Pool`, `guard V2`, `pool-src` | Ablation: chấm toàn bộ quần thể cuối của MetaDE ($5 \times 12 = 60$ ứng viên) trên 5 kênh huấn luyện |
| **Full MetaDE** | `fresh`, `run_metade_paper` | Chạy MetaDE đầy đủ từ đầu cho từng kênh (365.040 lượt gọi; `metade/alg/Alg_MetaDE_Paper.py`) |
| **Original DE** | `DE`, `ClassicDE` | `DE/rand/1/bin`, $F=0{,}5$, $C_r=0{,}9$ (`Scenario_ClassicDE_09_12.py`) |
| **L-SHADE** | `LSHADE`, `run_lshade` | Tanabe & Fukunaga 2014, quần thể giảm tuyến tính $20 \to 4$ (`metade/alg/Alg_LSHADE.py`) |
| $A$, $U$, $W$, $N$ | `M`, `K`, `P`, `N` | Số AP, số user, số anten mỗi AP ($W=2$), số anten vệ tinh ($N=100$) |
| `S1`, `S1-small` | `floor45`, `floor45small` | 17 cỡ chính và 4 cỡ nhỏ trên $15\text{ km}^2$, sàn $4{,}5\text{ Mbps}$ |

---

## 4. Cài đặt & Cách chạy tái lập kết quả

Yêu cầu: Python $\ge 3.10$. Cài đặt thư viện từ thư mục gốc của repo:

```bash
pip install -r requirements.txt
cd python
```

*(Tất cả các lệnh dưới đây đều chạy từ thư mục `python/`.)*

### 4.1 Chạy thử nhanh & kiểm chứng pipeline OPS-DE trên một cỡ mạng

```bash
# Chạy thử nhanh (~15–20 giây, ngân sách thu nhỏ để kiểm tra môi trường)
python3 -m metade.examples.hmt_minimal 10 10 --quick

# Ngân sách đầy đủ (~2 phút): tự động đối chiếu thư viện θ* và θ̂ với dữ liệu lưu của bài báo
METADE_EVAL=matrix python3 -m metade.examples.hmt_minimal 10 10
```

### 4.2 Tái lập toàn bộ bảng số liệu, kiểm định thống kê & hình vẽ của `main6.tex`

Các script báo cáo dưới đây đọc trực tiếp dữ liệu thực nghiệm đã đóng kèm trong `python/results/` (không cần chạy lại hàng chục giờ tối ưu):

```bash
# Thống kê Wilcoxon + A12, horizon mismatch, dữ liệu chính -> results/16_paper/PAPER_RESULTS.md
python3 -m metade.scenario.Report_Paper

# Bảng 3 (tab:wtl) và Bảng 4 (tab:system) gồm cả Original DE & L-SHADE -> results/23_lshade/TABLES_DE.md
python3 -m metade.scenario.Report_Tables_DE_10_12

# Mốc đơn giản (Full links / Random search) + Hình 2 (fig_sens) & Hình 5 (fig_floor_base) -> results/21_baselines/
python3 -m metade.scenario.Report_Extra_06_12

# Báo cáo chi tiết Original DE, L-SHADE & kiểm chứng hạng chọn θ (RQ3)
python3 -m metade.scenario.Report_ClassicDE_09_12
python3 -m metade.scenario.Report_LSHADE_10_12
python3 -m metade.scenario.Check_Selection_06_12
```

> **Lưu ý về hình của bài báo (`paper/figures/`):** Thư mục `paper/figures/` đã chứa sẵn đúng 6 file PDF cuối cùng dùng để biên dịch `paper/main6.tex` trên Overleaf (`fig_system.pdf`, `fig_sens.pdf`, `fig_mismatch.pdf`, `fig_hmt.pdf`, `fig_floor_base.pdf`, `fig_conv6.pdf`). Trong đó `fig_system.pdf` và `fig_hmt.pdf` là hai bản vẽ thiết kế riêng (ngày 11–13/12), **không** lấy bản do `Report_Paper.py` tự sinh chép đè lên hai file này.

### 4.3 Các báo cáo mở rộng (tài nguyên hướng tạp chí — `PROGRESS.md` §35)

```bash
python3 -m metade.scenario.Report_CrossSize_14_12   # Quy tắc chọn F theo ln(A*U) cho cỡ mạng mới (§35.3)
python3 -m metade.scenario.Report_Admission_14_12   # Nhận/từ chối user dưới nhiễu vật lý đầy đủ (§35.4)
python3 -m metade.scenario.Report_MetaDEPH_14_12    # MetaDE tăng dần độ dài chạy thử (§35.5)
```

---

## 5. Cấu trúc thư mục

```text
README.md                        Tài liệu hướng dẫn tổng quan này
requirements.txt                 Các thư viện Python cần thiết (numpy, scipy, matplotlib)
paper/
  main6.tex                      Bản thảo GECCO '27 chính thức (8 trang, không có Algorithm 2)
  main6_supplementary.tex        Tài liệu bổ trợ (phát biểu đầy đủ & chứng minh Mệnh đề 3.1–3.6)
  main6_v2.tex                   Bản dự phòng còn giữ Algorithm 2
  refs.bib                       Danh mục 36 tài liệu tham khảo đầy đủ
  figures/                       6 hình PDF chuẩn của main6.tex (sẵn sàng tải lên Overleaf)
  PAPER_ONLY.md                  Quy tắc viết bài, bảng kiểm tra trích dẫn & ghi chú phản biện
  YEU_CAU_GECCO.md               Quy định định dạng, ẩn danh và nộp bài của ACM / GECCO 2027
  PAPER2_METADE_VS_GA.md         Ghi chú & số liệu nháp cho hướng Bài 2 (full MetaDE vs GA/HGA)
  example.tex                    Bài mẫu tham khảo bố cục trình bày
docs/
  PROGRESS.md                    Nhật ký nghiên cứu chi tiết từ đầu dự án đến §36 (16/12/2026)
  REPO_README.md                 README gốc tại thư mục làm việc (lịch sử khôi phục code & lệnh chạy)
  PAPERS_INDEX.md                Danh mục 26 bài báo tham khảo và vai trò từng bài (không kèm PDF)
  pending_main6_code_14_12.patch Bản vá đề xuất cập nhật thời gian chạy theo Algorithm 1 & RMa NLOS
  FIGURE_STYLE.md, RUI_RO_CAN_SUA.md, PAPER_V1_METHOD.md, ...
python/
  run_all.py, _bench.py          Điểm vào cho các thí nghiệm ban đầu & đo tài nguyên
  metade/
    alg/                         PDE, MetaDE (paper & thesis), GA, HGA, L-SHADE, IDE, MetaDE-PH, ...
    functions/                    Mô hình kênh, RateModel (load O(UA+U²) & matrix), các hàm mục tiêu
    scenario/                    Toàn bộ script chạy thực nghiệm, chẩn đoán, thống kê & vẽ hình
    demo/                        Các kịch bản kiểm chứng Monte-Carlo, chi phí tính toán, hội tụ
    examples/hmt_minimal.py      Bản cài đặt OPS-DE gọn trong một file độc lập dễ đọc
  results/
    README.md                    Chỉ mục chi tiết các nhóm kết quả
    14_paper_area/               Dữ liệu gốc S1, S1-small, 20 km² (data.npz & bảng tóm tắt)
    15_guard_variants/           Dữ liệu V0–V6, kênh unseen (holdout), cân bằng ngân sách 6.020, chạy lặp
    16_paper/                    Số liệu tổng hợp cho main6 (PAPER_RESULTS.md, SELECTION_CHECK.md, JSON)
    20_system_view/              Chi tiết nghiệm & thời gian chạy cùng tải (Bảng 4 — tab:system)
    21_baselines/                Mốc đơn giản (Full power, Random search) & dữ liệu độ nhạy (Hình 2, 5)
    22_classic_de/               Kết quả đối thủ Original DE trên 21 cỡ (test + unseen)
    23_lshade/                   Kết quả đối thủ L-SHADE & mã LaTeX Bảng 3, Bảng 4 (TABLES_DE.md)
    01_model_validation/, 10_scenario_users/, 12_floor_itu/, 17_full_interference/, 18..19, 24, 26, 27
```

**Các phần giữ ở máy cục bộ, không đưa lên repo:**
- Thư mục `papers/*.pdf` (77 MB tài liệu PDF có bản quyền; xem danh mục tại `docs/PAPERS_INDEX.md` và `paper/refs.bib`).
- Các dữ liệu quét trung gian dung lượng lớn không dùng trực tiếp cho bài báo (`13_paper_scale` 400 km²/UMi, dữ liệu thô `17_full_interference`, `11_diagnose_metade`, các thư mục `scaled_generations/`, log `.log` và ảnh `.png` có thể vẽ lại từ `.npz`).
