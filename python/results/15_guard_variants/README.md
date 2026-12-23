# 15_guard_variants — siết thư viện θ và cách chọn θ của guard (PROGRESS §33, 23/11/2026)

**Câu hỏi.** Guard thua GA/HGA chủ yếu vì cuộc đua 30 thế hệ chọn nhầm θ (phân rã §32). Nếu siết chất lượng thư viện θ
và cách chọn θ — vẫn giữ đúng MetaDE (Evolver, executor PDE, không gian θ của bài báo) — guard có thắng GA/HGA không?

**Dùng lại** kết quả §32 (`14_paper_area/floor45`): cùng 5 kênh nguồn (8000–8004), 20 kênh đích (8100–8119), seed
executor (seed đích + 7000), kết quả fresh / GA / HGA. GA/HGA mặc định.

**Quy trình mỗi ô (M, K).**
1. Chạy lại Evolver bài báo trên 5 kênh nguồn (cùng rng → θ\* trùng thư viện cũ, có assert), giữ cả quần thể cuối:
   5 × 12 θ ứng viên (A1), bỏ trùng.
2. Chạy mỗi ứng viên 300 thế hệ (6.020 calls) trên cả 5 kênh nguồn (A2 tầm triển khai + A3 kiểm chéo), xếp theo hạng
   trung bình.
3. Chạy các ứng viên đứng đầu trên 20 kênh đích (lưu cả đường hội tụ); θ trong thư viện cũ dùng lại `race` của §32.

**Phương án** (calls online mỗi kênh đích; GA/HGA 8.500):

| Mã | Mô tả | Calls |
|---|---|---|
| V0 guard | guard hiện tại: đua 5 θ thư viện 30 thế hệ | 8.500 |
| V1 lib5-src | xếp 5 θ thư viện theo kênh nguồn (A2+A3), dùng θ đầu, không đua | 6.020 |
| V2 pool-src | xếp cả quần thể Evolver (A1+A2+A3), θ đầu, không đua | 6.020 |
| V3 pool-frace | như V2 nhưng xếp bằng F-Race (Friedman) qua các kênh nguồn (A4) | 6.020 |
| V4 top2-150 | 2 θ đầu của V2, giữ θ tốt hơn ở thế hệ 150 (B2) + B4 | 9.040 |
| V5 top3-60-150 | 3 θ đầu, bỏ 1 ở thế hệ 60, bỏ 1 ở 150 (B2) + B4 | 10.260 |
| V6 top3-guarded | như V5, nhưng kết quả online chỉ lật thứ tự offline khi hơn > 2 % (B3) + B4 | 10.260 |

B4 = trả về nghiệm tốt nhất mọi nhánh đã thấy.

**Lệnh** (trong `python/`):

```zsh
./metade/scenario/run_guard_variants.sh                          # 17 ô, 7 song song
python3 -m metade.scenario.Scenario_GuardVariants 70 150          # một ô
python3 -m metade.scenario.Scenario_GuardVariants summary         # VARIANTS_OVERVIEW.md
./metade/scenario/run_guard_holdout.sh                            # (a) kênh mới, (b) θ ô lân cận
python3 -m metade.scenario.Scenario_GuardHoldout summary          # HOLDOUT_OVERVIEW.md
./metade/scenario/run_guard_users400.sh                           # cùng quy trình trên lưới §27 (400 km², sum-rate)
python3 -m metade.scenario.Plot_GuardVariants all                 # hình hội tụ, mỗi ô một hình
python3 -m metade.scenario.Report_GuardVariants                   # NUMERICAL_RESULTS.md
python3 -m metade.scenario.Plot_GuardDiagrams                     # sơ đồ thuật toán → figs_algorithms/
```

**Bố cục.** Hai kịch bản: `floor45/` (§32, 15 km², sàn 4,5 Mbps) và `users400_sumrate/` (§27, 400 km², sum-rate). Mỗi thư mục có `S1_M<M>_K<K>/`, `holdout/S1_M<M>_K<K>/` (kênh mới và θ ô lân cận), `figs_convergence/`, `VARIANTS_OVERVIEW.md`, `HOLDOUT_OVERVIEW.md`. Chi tiết cũ: `floor45/S1_M<M>_K<K>/variants.npz` (checkpoint: pool, điểm trên kênh nguồn, đường hội tụ trên kênh đích),
`summary.json`; `floor45/VARIANTS_OVERVIEW.md`; `logs/`.

## Nhật ký

- 23/11/2026: thêm tuỳ chọn `return_population` vào `run_metade_paper` (không đổi hành vi). Thử 10/10: Evolver tái tạo đúng
  5 θ\*, 60 ứng viên, 3 phút 51 giây. Khởi chạy 16 ô còn lại (`run_guard_variants.sh`, 7 song song, `caffeinate`, cắm sạc).
- 23/11/2026: xong 15/17 ô (90/250, 100/300 còn chạy). Không lỗi trong log. Số đo tóm tắt ở PROGRESS §33; bảng `floor45/VARIANTS_OVERVIEW.md`.
- 23/11/2026: kiểm tra độ chắc (`Scenario_GuardHoldout.py`, `run_guard_holdout.sh`): (a) 20 kênh đích mới, seed 8200–8219, có GA/HGA chạy lại; (b) θ của 2 ô gần nhất. GA/HGA tái tạo đúng §32. Thử 10/10 xong; khởi chạy 16 ô. Kết quả: `floor45/HOLDOUT_OVERVIEW.md`, `floor45/holdout/`, log `logs/holdout/`.
- 24/11/2026: xong toàn bộ 17 ô (biến thể, (a), (b)); không lỗi. Số đo ở PROGRESS §33.
- 24/11/2026: chạy V0–V6 và kiểm tra kênh mới trên kịch bản §27 (`--family users400`, `run_guard_users400.sh`; 400 km², sum-rate, M = 10/15, K = 50–200). Kết quả ở `users400_sumrate/`, log ở `logs/users400/`. Lần đầu hỏng vì `xargs -I` quá dài; đã sửa và chạy lại.
- 24/11/2026: xong 8/8 ô §27, không lỗi. Sửa chữ trong bảng tổng hợp (ghi đúng nguồn §27 thay cho §32); bảng floor45 tạo lại không đổi.
- 24/11/2026: vẽ hình hội tụ sum-rate cho V1, V2, V4 cùng V0, GA, HGA và mốc fresh, mỗi ô một hình (`Plot_GuardVariants.py`). Hình ở `floor45/figs_convergence/` (17 hình) và `users400_sumrate/figs_convergence/` (8 hình), mỗi thư mục có README. Thêm kiểu nét V1/V2/V4 vào `BW` của `Demo_SlideFigures.py`, không đổi `BW_ORDER` nên hình cũ không bị ảnh hưởng. Chú thích hình đặt dưới trục vì nằm trong trục sẽ che GA/HGA ở các ô có sàn.
- 24/11/2026: thêm `ALGORITHMS.md` (thuật toán từng biến thể V0–V6, kiểm tra a/b, chi phí) và `NUMERICAL_RESULTS.md` (bảng số cho cả hai kịch bản, sinh bằng `Report_GuardVariants.py`). `summary.json` lưu thêm `ref_mean` (giá trị TB của fresh/GA/HGA) và `mean` cho từng phương án trên kênh mới; các bảng cũ tạo lại không đổi. Đếm lại độ ổn định trên đủ 17 ô: V1 ổn định ở 8/17 ô (lần đếm đầu ra 9), V2 chao ở 6/17 ô (lần đầu ra 7).
- 24/11/2026: thêm sơ đồ thuật toán V0/V1/V2/V4 (mục 0) vào `ALGORITHMS.md`.
- 25/11/2026: vẽ 4 sơ đồ thuật toán tách riêng (GA/HGA, V1, V2, V4) vào `figs_algorithms/`, có README (`Plot_GuardDiagrams.py`).
- 25/11/2026: thêm hình hội tụ 3 thuật toán (GA, HGA + một trong V1/V2/V4), mỗi ô 3 hình, ở `<kịch bản>/figs_convergence_3arms/{V1,V2,V4}/` (75 hình), mỗi thư mục có README. `Plot_GuardVariants.figure` nhận thêm tham số `show`; hình đủ 6 đường giữ nguyên.
- 25/11/2026 (ghi tạm, chưa phải kết luận): số kênh không đạt sàn 4,5 Mbps trên 340 kênh (17 ô × 20). Kênh đích: fresh 66, GA 126, HGA 137, V1 67, V2 62, V4 60. Kênh mới: GA 128, HGA 129, V1 58, V2 60, V4 53. Trượt nhiều nhất ở 100/300, 20/20, 30/60. Chưa biết kênh nào bất khả thi thật. Bảng 4 trong `NUMERICAL_RESULTS.md`.
- 25/11/2026: chẩn đoán sàn (`Diagnose_FloorFeasibility.py`, kết quả ở `floor45/FLOOR_FEASIBILITY.md`). 309/340 kênh chắc chắn khả thi; 31 kênh chưa giải được nhưng gần đạt; không kênh nào chứng minh được bất khả thi; user yếu nhất phát một mình vẫn đạt 34–108 Mbps. Bản đầu tính sai mức "phát một mình" (bật mọi link); đã sửa.
- 25/11/2026: thêm lưu đồ chuẩn của V1 (`figs_algorithms/5_V1_flowchart.png`, hàm `fig_v1_flowchart` trong `Plot_GuardDiagrams.py`).
- 25/11/2026: rate từng user của V1 (`Diagnose_UserRates.py`; kết quả ở `<kịch bản>/USER_RATES_V1.md`, `user_rates_v1.npz`). Có sàn: không user nào dưới 0,01 Mbps; ở kênh trượt sàn thường chỉ 1 user thiếu, user đó được 1,5–4,2 Mbps (trung vị). Không sàn: 37–130 user/kênh nhận gần 0.

- 26/11/2026: user quyết định **tạm dừng V2/V4, tập trung V1**. Gom mọi thứ về V2/V4 (thuật toán, chi phí, bảng từng ô ở cả hai kịch bản, kênh mới, θ lân cận, Holm, độ ổn định, điểm mạnh/yếu, việc còn mở) vào `V2_V4_ARCHIVE.md`. Không chạy thêm; Holm (17 hoặc 8 kiểm định mỗi họ) tính lại từ p-value trong `summary.json`.
- Thứ Năm 26/11/2026, 20:10: kiểm tra tài liệu (`docs/KIEM_TRA_TAI_LIEU.md`). Trong thư mục này: `ALGORITHMS.md` thêm trỏ tới lưu đồ V1 và `V2_V4_ARCHIVE.md`; README hình hội tụ trỏ sang bản 3 thuật toán; `NUMERICAL_RESULTS.md` sửa dòng ngày, tạo lại không đổi số.
- Thứ Năm 26/11/2026: user quyết định công bố thẳng V1 (không công bố guard thường). Mô tả cho paper: `docs/PAPER_V1_METHOD.md`.

- Chủ Nhật 29/11/2026: họ mới `floor45small` (`floor45_small/`): các cỡ nhỏ của bài trước, 3/5, 4/5, 5/5 (GECCO '24) và 15/15 (GECCO '26), ở 15 km² với sàn 4,5 Mbps. Chạy bằng `metade/scenario/run_small_sizes.sh` (PaperArea small → Variants → Holdout), log ở `logs/small/`, khoảng 12 phút, không lỗi. Lần đầu hỏng vì `xargs -I`, đã đổi sang vòng lặp. Kết quả Holm ở `16_paper/PAPER_RESULTS.md` (họ riêng).

## Kết quả

Đọc trước: **`NUMERICAL_RESULTS.md`** (bảng số) và **`ALGORITHMS.md`** (thuật toán). Từ 26/11/2026 tập trung V1; V2/V4 lưu ở **`V2_V4_ARCHIVE.md`**.


17 ô: V1, V2, V4 không thua GA/HGA ở ô nào, cả trên kênh §32 lẫn 20 kênh mới (8200–8219). Trên kênh mới, V4 thắng GA 12/17 ô, V2 10/17, V1 8/17; V0 thua 4. θ mượn từ ô lân cận không thua GA/HGA lần nào trong 34 cặp. Bảng: `floor45/VARIANTS_OVERVIEW.md`, `floor45/HOLDOUT_OVERVIEW.md`. Kết luận chờ user duyệt.

Kịch bản §27 (400 km², sum-rate, `users400_sumrate/`): V1, V2, V4 không thua GA ở ô nào. Thắng GA ở 3–6/8 ô trên kênh cũ và 3–5/8 ô trên kênh mới. Kém fresh 0–11 %. Mượn θ của ô lân cận có lúc thua HGA. Chi tiết ở PROGRESS §33. Kết luận chờ user duyệt.
