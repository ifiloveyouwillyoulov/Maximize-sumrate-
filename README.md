# MetaDE + HMT cho cell-free massive MIMO vệ tinh–mặt đất: gói hỗ trợ

*Đóng gói Thứ Bảy 28/11/2026. Mục tiêu: bài nộp GECCO 2027.*

> **Cập nhật 28/11/2026 (đêm):** bản nháp mới nhất là **`paper/main6.tex`**, viết lại theo góp ý của thầy; quy tắc viết bài nằm ở **`paper/PAPER_ONLY.md`**, đọc trước khi sửa bài. Introduction tạm hoãn. `paper/main5.tex` giữ để đối chiếu.

File này giới thiệu nhanh: bài toán là gì, thuật toán ra sao, kết quả đã có, việc đang dở và chỗ cần giúp. Đọc mục 1–5 là đủ để bắt đầu (khoảng 10 phút).

---

## 1. Tóm tắt trong 5 câu

1. **Bài toán:** một vệ tinh LEO và nhiều trạm mặt đất (AP) cùng thu tín hiệu uplink của nhiều user. Với mỗi user cần chọn trạm nào thu (công tắc 0/1) và user phát mạnh bao nhiêu (núm vặn trong [0, 1]), sao cho **tổng tốc độ lớn nhất** và **mọi user đạt ít nhất 4,5 Mbps** (sàn lấy từ ITU-R M.2410).
2. **Bộ giải:** DE có 6 tham số cấu hình θ. **MetaDE** (Chen et al., arXiv 2502.10470) dùng một DE bên ngoài để tìm θ. Một lần chạy tốn **365.040 lần gọi hàm mục tiêu**, trong khi lần DE thật sự tạo ra nghiệm chỉ tốn 6.020.
3. **Vấn đề:** kênh truyền đổi liên tục, nên mỗi lần đổi kênh là một bài mới, và chạy lại MetaDE mỗi lần thì quá đắt. Dùng lại θ học từ kênh cũ lại không chạy, vì **horizon mismatch**: MetaDE xếp hạng θ sau các lần chạy ngắn (30–60 thế hệ), còn khi triển khai thì chạy dài (300 thế hệ). Hai bảng xếp hạng này lệch nhau, có khi còn ngược nhau.
4. **Đề xuất HMT** (Horizon-Matched Transfer; trong log gọi là **guard V1**):
   - Offline, một lần cho mỗi cỡ mạng: chạy MetaDE gốc trên 5 kênh nguồn để được 5 θ\*. Chấm từng θ\* trên cả 5 nguồn ở **đúng tầm triển khai** (300 thế hệ), rồi chọn θ̂ có hạng trung bình tốt nhất.
   - Online: mỗi kênh mới chỉ chạy **một lần DE** với θ̂, tốn 6.020 calls.
5. **Kết quả (Holm):**
   - HMT **không thua GA/HGA ở ô nào** trong 25 cỡ mạng, ở cả hai kịch bản và trên cả kênh mới, dù GA/HGA được nhiều calls hơn 41 %.
   - HMT thắng rõ ở mạng lớn (từ 150 user trở lên).
   - Số kênh trượt sàn chỉ bằng khoảng một nửa GA/HGA.
   - So với fresh MetaDE: rẻ hơn 60,6 lần trên mỗi kênh, không kém có ý nghĩa ở kịch bản có sàn.

---

## 2. Bài toán: mô hình và tính chất

### 2.1 Hệ thống (ký hiệu trong bài; code dùng M = số AP, K = số user)

| Ký hiệu | Ý nghĩa | Giá trị |
|---|---|---|
| N | số anten vệ tinh (LEO, độ cao 400 km, Rician K = 6,8) | 100 |
| A (code: M) | số AP | 10–100 |
| W | số anten mỗi AP | 2 |
| U (code: K) | số user, mỗi user 1 anten | 10–300 |
| B, f_c | băng thông, tần số | 100 MHz, 20 GHz |
| ℓ_c, ℓ_p | độ dài khối, độ dài pilot | 10.000, U |
| q_max | công suất tối đa (lấy từ code GECCO '24) | 3,16 W |
| path loss AP | 3GPP UMa (`uma_r14`) | ⚠️ áp ở 20 GHz, ngoài vùng hợp lệ của mô hình (rủi ro R1) |

### 2.2 Biến quyết định, mục tiêu, ràng buộc

- **Biến quyết định:** z_u ∈ {0,1} (vệ tinh có thu user u không), y_au ∈ {0,1} (AP a có thu user u không) và η_u ∈ [0,1], với công suất phát q_u = η_u·q_max. Không có ràng buộc ghép: một user có thể được vệ tinh thu, một nhóm AP bất kỳ thu, cả hai, hoặc không ai thu.
- **Tốc độ R_u:** dạng đóng (closed form) theo Chien et al. 2023, có ước lượng kênh MMSE và kết hợp MRC. Xem `paper/main5.tex` §3.3 và `python/metade/functions/build_rate_model.py`.
- **Bài toán:** max Σ_u R_u, với ràng buộc R_u ≥ r_min = 4,5 Mbps cho mọi u.
- **Điểm tìm kiếm J (feasibility-first):** nếu khả thi, J = Σ R_u. Nếu không, J = −Σ max(0, r_min − R_u), tức tổng mức thiếu, luôn âm. Mọi nghiệm khả thi đều đứng trên mọi nghiệm không khả thi.
- **Mã hoá:** một vector thực ψ ∈ [0,1]^D, với D = U(A+2).
  - Các công tắc được đặt thành 1 khi giá trị ≥ 0,5.
  - U phần tử cuối là các núm η.
  - D lớn nhất là 30.600 (100 AP, 300 user).

### 2.3 Tính chất (quan trọng khi đề xuất cải tiến)

- **Hỗn hợp nguyên–thực, số chiều cao:** D từ 120 đến 30.600, và phần lớn là công tắc nhị phân được mã hoá bằng ngưỡng. Vì vậy hàm mục tiêu **là hằng số từng mảnh** theo phần công tắc, có nhiều plateau.
- **Không lồi, ghép mạnh:** bật thêm một trạm cho user u thì tử số của u tăng, nhưng nhiễu và noise của u và của mọi user dùng chung trạm đó cũng tăng.
- **Hàm tất định, rẻ:** đánh giá bằng dạng đóng, không có nhiễu ngẫu nhiên. Khoảng 0,1 ms một lần gọi ở 10/10 và khoảng 1,4 ms ở 100/300. Fresh MetaDE mất 38 s mỗi kênh ở 10/10 và 515 s ở 100/300.
- **Ràng buộc cứng, có kênh khó:** gần biên khả thi (60/125 đến 100/300), GA/HGA gần như không tìm được nghiệm khả thi. Chẩn đoán cho thấy 309/340 kênh chắc chắn khả thi, 31 kênh chưa giải được, và **không kênh nào chứng minh được là bất khả thi** (`python/results/15_guard_variants/floor45/FLOOR_FEASIBILITY.md`).
- **Bài toán lặp lại:** cùng một cỡ mạng thì các kênh đến từ cùng một phân phối. Đây chính là cơ sở để chuyển giao θ.
- **Không có sàn thì bài toán bỏ rơi user:** ở kịch bản tổng tốc độ thuần, mọi bộ giải đều để user tệ nhất ở 0 Mbps trên mọi kênh. Đó là lý do bài dùng sàn.

### 2.4 ⚠️ Giả định về can nhiễu (cần biết)

Dạng đóng chỉ tính nhiễu tại một trạm từ các user **cũng được trạm đó thu**. GECCO '24 (Chien et al.) và TCOM '26 (Thu et al.) đều dùng mô hình này, và main5 nêu rõ giả định ở §3.3 và trong phần Limitations. Kiểm bằng Monte-Carlo (`python/results/01_model_validation/`):
- Trong mô hình này, dạng đóng lệch so với Monte-Carlo ≤ 1,1 %.
- Nếu tín hiệu của mọi user đều tới mọi trạm (đúng vật lý), dạng đóng **báo cao hơn** thực tế: 4–60 % với quyết định ngẫu nhiên, 5–92 % với nghiệm của HMT, và có 3–8 user rơi xuống dưới sàn.

Như vậy câu "đảm bảo sàn" chỉ đúng trong mô hình đã công bố. Giữ mô hình này (hướng a) hay đổi sang tính đủ can nhiễu (hướng b, phải chạy lại hết) là **quyết định còn mở**, chờ thầy hướng dẫn.

---

## 3. Thuật toán và vị trí trong code

| Tên trong bài | Tên trong log / code | Mô tả | Calls mỗi kênh | Code |
|---|---|---|---|---|
| DE cấu hình được | PDE, executor | θ = (F, C_r, v1, v2, m, χ): 4 luật chọn vector cơ sở (rand/best/pbest/current), 1–4 cặp sai phân, lai ghép bin/exp/arith, chọn lọc ≥ | n(G+1) | `python/metade/alg/Alg_PDE.py` |
| **MetaDE gốc** (fresh) | `run_metade_paper` | Evolver DE/rand/1/bin, μ = 12, T = 20, n = 20, G0 = 60, power-up ×5 ở vòng cuối; mọi executor dùng chung một quần thể đầu (one-shot); trả nghiệm tốt nhất của mọi executor | 365.040 | `python/metade/alg/Alg_MetaDE_Paper.py` |
| **HMT** | guard **V1**, `lib5-src` | xem mục 1 câu 4 | online 6.020; offline 1.975.700 cho mỗi cỡ mạng | **`python/metade/examples/hmt_minimal.py`** (bản gọn, một file); bản dùng cho thí nghiệm: `scenario/Scenario_GuardVariants.py` (`summarize`, biến `j1`) và `Scenario_GuardHoldout.py` (`picks`) |
| GA, HGA (baseline) | GA, HGA | code của GECCO '24 / TAES '25, cấu hình mặc định, **chưa tune**: quần thể 20, 424 thế hệ, một cá thể toàn-1; HGA luôn đột biến cá thể tốt nhất | 8.500 | `alg/Alg_GA.py`, `alg/Alg_HGA.py` |
| Race (ablation) | guard **V0** | đua 5 θ\* online trong 30 thế hệ, θ dẫn đầu chạy tiếp tới 300 | 8.500 | `scenario/Scenario_Grid.py` |
| Pool (ablation) | guard **V2** | như HMT nhưng chấm cả quần thể cuối của Evolver (60 θ) | 6.020 (offline +1,8 triệu) | `scenario/Scenario_GuardVariants.py` |

Thuật toán chi tiết của V0–V6 có ở `python/results/15_guard_variants/ALGORITHMS.md`. Mô tả HMT viết cho bài báo ở `docs/PAPER_V1_METHOD.md` (một số số liệu trong file này đã cũ; số mới nhất ở mục 4 bên dưới).

**Chi phí:**
- Φ_MD = μn[T(G0+1) + 5·G0 + 1] = 365.040.
- Φ_off = 5·Φ_MD + 25·6.020 = 1.975.700.
- HMT rẻ hơn fresh MetaDE từ kênh thứ 6 trở đi. Tính cả phần offline thì HMT chỉ rẻ hơn GA sau khoảng 800 kênh. Vì vậy với GA, bài so **chất lượng nghiệm khi ngân sách online bằng hoặc nhỏ hơn**.

---

## 4. Kết quả hiện có

Nguồn: `python/results/16_paper/PAPER_RESULTS.md`, tạo lại bằng một lệnh, xem mục 6.

**Thiết kế thí nghiệm:**
- **S1** (chính): 15 km², sàn 4,5 Mbps, 17 cỡ mạng A/U:
  - 10/10, 20/20, 30/30, 40/40, 50/50, 70/70, 100/100;
  - 30/24, 30/60, 50/70, 70/50, 50/100, 70/150;
  - 60/125, 80/200, 90/250, 100/300.
- **S2:** 400 km², tổng tốc độ không sàn; A ∈ {10, 15} × U ∈ {50, 100, 150, 200}.
- **Kênh:**
  - mỗi cỡ có 5 kênh nguồn (seed 8000–8004), 20 kênh đích (8100–8119) và 20 **kênh mới** (8200–8219), kênh mới không được dùng cho bất kỳ lựa chọn nào;
  - mỗi kênh mỗi thuật toán chạy 1 lần, so sánh ghép cặp theo kênh.
- **Seed:** executor = seed kênh + 7000; GA = seed kênh + 9000; HGA = seed kênh + 9001.
- **Thống kê:** Wilcoxon hai phía cho 20 cặp, hiệu chỉnh Holm theo các cỡ mạng của một kịch bản, hướng thắng/thua xác định bằng A12.

**Thắng/hoà/thua của HMT:**

| | S1 GA | S1 HGA | S1 fresh | S2 GA | S2 HGA | S2 fresh |
|---|---|---|---|---|---|---|
| kênh đích | 4/13/0 | 5/12/0 | 3/14/0 | 2/6/0 | 1/7/0 | 0/7/1 |
| kênh mới | 3/14/0 | 4/13/0 | — | 2/6/0 | 1/7/0 | — |

- **Kênh trượt sàn ở S1** (trên 340 kênh):

  | | kênh đích | kênh mới |
  |---|---|---|
  | HMT | 67 | 58 |
  | GA | 126 | 128 |
  | HGA | 137 | 129 |
  | Race | 105 | 110 |
  | Pool | 62 | 60 |
  | fresh | 66 | — |

  Ở kênh trượt sàn thường chỉ có 1 user thiếu.
- **Horizon mismatch** (S1, 5 θ\*, 20 kênh đích):
  - tương quan Spearman giữa xếp hạng ở thế hệ 30 và ở thế hệ 300 trên cùng một kênh, lấy trung bình mỗi cỡ: từ −0,67 đến +0,48, âm ở 10/17 cỡ;
  - Race chọn đúng θ tốt nhất ở thế hệ 300 trong trung bình 3,1/20 kênh, kém cả chọn ngẫu nhiên (4/20);
  - xếp hạng nguồn so với đích, cùng ở thế hệ 300, có tương quan ≥ +0,70 ở 15/17 cỡ;
  - HMT chọn đúng θ tốt nhất trên các kênh đích ở 12/17 cỡ.
- **Chỗ HMT còn yếu:**
  - Ở S1, HMT kém fresh ở các cỡ nhỏ: 10/10 (−35 %), 20/20 (−23 %), 30/60 (−33 %), dù không có ý nghĩa thống kê.
  - Ở S2, HMT thua fresh ở 1/8 cỡ.
  - Mượn θ̂ của cỡ mạng lân cận thua HGA ở 4/16 cặp của S2, nên θ̂ phải chọn riêng cho từng cỡ.
- **Pool so với HMT:** so trực tiếp thì khác nhau ở 1 cỡ mỗi kịch bản (mỗi bên thắng 1 cỡ), và trùng θ ở 8/17 cỡ. Bài giữ HMT vì chi phí offline thấp hơn khoảng 1,8 lần.
- **Hình:**
  - các hình của bài: `paper/figures/` (bản PNG ở `python/results/16_paper/figs/`);
  - hình hội tụ từng cỡ: `python/results/15_guard_variants/*/figs_convergence*/`.

> Các kết luận §32–§33 mới là **đề xuất**: chưa được người làm (Minh) và thầy duyệt chính thức.

---

## 5. Đang làm đến đâu, cần giúp gì

**Đã xong:**
- dựng lại code (Python, có bản MATLAB song song, không đóng kèm);
- kiểm dạng đóng bằng Monte-Carlo;
- thí nghiệm S1/S2 cùng kiểm tra trên kênh mới;
- thống kê Holm + A12;
- bản nháp bài đầy đủ `paper/main5.tex`, 6 mục, 5 hình.

**Chưa xong / quyết định còn mở:**
1. **Mô hình can nhiễu:** giữ (a) hay đổi (b), xem mục 2.4. Đây là quyết định lớn nhất.
2. **main5 chưa biên dịch được** (không có LaTeX ở máy), cần thử trên Overleaf:
   - kiểm tra giới hạn 8 trang (ước tính 7–7,5 trang);
   - thay khối CCS (đang là bản giữ chỗ);
   - kiểm câu "các cỡ mạng lấy từ bài trước" (comment `VERIFY` ở §5.1).
3. **GA/HGA chưa tune ở S1.** Reviewer GECCO hay bắt lỗi chỗ này. Có 21 cấu hình LHD đã tune, nhưng chỉ ở setup cũ 400 km².
4. **Mỗi kênh chỉ chạy 1 lần.** Độ dao động được đo qua 20 kênh, không qua nhiều lần chạy. GECCO thường muốn ≥ 30 lần chạy.
5. **Tên phương pháp "HMT" chưa chốt.**

**Có thể giúp:**
- đọc phản biện `paper/main5.tex` (§3–§5);
- góp ý thiết kế thống kê;
- đề xuất cách cải thiện HMT ở cỡ nhỏ;
- viết bản RateModel có đủ can nhiễu, `interference="all"` đã có trong `functions/Func_MonteCarloRate_Letter.py`;
- tune GA/HGA ở S1.

**Quy tắc khi sửa:**
- **Được** đổi cách chọn θ, cách dựng thư viện, tầm (horizon) của Evolver.
- **Không** đổi toán tử GA, không bỏ cá thể toàn-1, không thu hẹp khoảng θ.
- Quy định viết bài GECCO ở `paper/YEU_CAU_GECCO.md`: không `\newcommand`, không nạp lại `graphicx`, mọi float có `\Description`, độ trùng với GECCO '24/'26 ≤ 15 %.

---

## 6. Cách chạy

Yêu cầu: Python ≥ 3.10, `pip install -r requirements.txt` (numpy, scipy, matplotlib). Mọi lệnh chạy trong thư mục `python/`.

```bash
# HMT gọn, một cỡ mạng (khuyên chạy đầu tiên)
python3 -m metade.examples.hmt_minimal 10 10 --quick   # ~20 s, ngân sách nhỏ, chỉ để chạy thử
python3 -m metade.examples.hmt_minimal 10 10           # ngân sách đầy đủ, ~2–3 phút; tự kiểm tái lập θ*, θ̂ của bài (đã thử: qua)

# Tạo lại toàn bộ số liệu và hình của bài từ dữ liệu đóng kèm (không chạy tối ưu, ~1 phút)
python3 -m metade.scenario.Report_Paper                # -> results/16_paper/, hình chép sang ../figures/

# Chạy lại thí nghiệm một cỡ mạng (lâu: 100/300 mất hàng giờ)
python3 -m metade.scenario.Scenario_PaperArea ...      # §32: fresh / Race / GA / HGA trên 20 kênh đích (xem docstring)
python3 -m metade.scenario.Scenario_GuardVariants 70 150   # §33: V0–V6 (HMT = V1)
python3 -m metade.scenario.Scenario_GuardHoldout 70 150    # kênh mới + θ của cỡ lân cận
```

Kiểm tra trước khi đóng gói: `Report_Paper` chạy trên bản đóng gói cho ra `PAPER_RESULTS.md` giống hệt bản gốc.

---

## 7. Cấu trúc gói

```
README.md                  file này
requirements.txt
paper/
  main5.tex                bản nháp GECCO đầy đủ (mục 1–6)
  refs.bib, figures/*.pdf  tài liệu tham khảo, 5 hình của bài + 1 hình dự phòng (S2)
  YEU_CAU_GECCO.md         quy định nộp bài và quy ước viết (tiếng Việt)
docs/
  PAPER_V1_METHOD.md       mô tả HMT cho bài (một số số liệu đã cũ, ưu tiên mục 4 ở trên)
  PROGRESS.md              nhật ký nghiên cứu theo thời gian (tiếng Việt, dài; các mục cũ có số đã lỗi thời,
                           mới nhất là §32, §33 và các ghi chú 26–28/11/2026)
  KIEM_TRA_TAI_LIEU.md     danh sách tài liệu nào đã cũ
  RUI_RO_CAN_SUA.md        các rủi ro mô hình đã biết (R1: path loss UMa ở 20 GHz, ...)
  FIGURE_STYLE.md          quy ước hình (an toàn khi in đen trắng)
  REPO_README.md           README gốc của repo (lịch sử dựng lại code, kiểm chứng)
python/
  metade/                  toàn bộ package (alg, functions, scenario, demo, examples)
  run_all.py
  results/
    16_paper/              số liệu và hình của bài (PAPER_RESULTS.md, paper_stats.json)
    15_guard_variants/     thí nghiệm V0–V6, kênh mới, θ cỡ lân cận, chẩn đoán sàn, rate từng user
    14_paper_area/floor45/ dữ liệu gốc S1 (fresh, Race, GA, HGA, đường hội tụ; data.npz mỗi cỡ)
    10_scenario_users/     dữ liệu gốc S2 (8 cỡ dùng trong bài)
    01_model_validation/   Monte-Carlo so với dạng đóng (gồm phần can nhiễu, mục 2.4)
    12_floor_itu/          căn cứ của sàn 4,5 Mbps (ITU-R M.2410)
```

**Không đóng kèm:**
- bản MATLAB song song;
- PDF các bài tham khảo (bản quyền; danh sách ở `paper/refs.bib`);
- các thí nghiệm cũ `00`–`13` của `results/` không dùng trong bài (`results/README.md` vẫn liệt kê chúng);
- code gốc GECCO '24.

Cần thì hỏi Minh.

**Bảng đổi tên:**

| Trong log / code | Trong bài |
|---|---|
| guard V1 | HMT |
| guard V0 | Race |
| guard V2 | Pool |
| fresh | fresh MetaDE |
| M, K | A, U |
| Evolver | outer DE |
| executor | inner DE / PDE |
| `floor45` | S1 |
| `users400` | S2 |
