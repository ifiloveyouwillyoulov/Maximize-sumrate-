# V2 và V4 — hồ sơ lưu trữ (PROGRESS §33)

**Trạng thái (26/11/2026, user quyết định):** tạm dừng V2 và V4, **tập trung V1**. File này gom mọi thứ đã biết về V2/V4 để có thể quay lại sau mà không phải chạy lại. Không có lần chạy mới nào; mọi số đọc từ `summary.json` đã lưu (17 ô floor45 + 8 ô users400). Kết luận chờ user duyệt.

Vai trò dự kiến khi viết bài: V1 là phương pháp chính; V4 là phần mở rộng ("thêm một θ dự phòng"); V2 (và V0, V3, V5, V6) là ablation.

## 1. Thuật toán

Chi tiết và pseudo-code: `ALGORITHMS.md` mục 3–4. Sơ đồ: `figs_algorithms/3_V2.png`, `figs_algorithms/4_V4.png`.

| | V1 (đang dùng) | V2 | V4 |
|---|---|---|---|
| Tập ứng viên | 5 θ\* của thư viện | pool ≈ 60 θ (5 θ\* + quần thể cuối của 5 lần Evolver) | như V2 |
| Xếp hạng offline | thứ hạng TB ở 300 thế hệ trên 5 kênh nguồn, hoà → TB cao hơn | như V1 | như V1 |
| Online | 1 θ, 300 thế hệ | 1 θ, 300 thế hệ | θ_1, θ_2 chạy đến thế hệ 150; giữ θ có best-so-far cao hơn, chạy tiếp đến 300; trả nghiệm tốt nhất của cả hai nhánh |
| Calls online / kênh | 6.020 | 6.020 | 9.040 (GA/HGA: 8.500, tức +6 %) |
| Calls offline / (M, K) | 1.825.200 + 150.500 | 1.825.200 + ≈ 1,8 triệu | như V2 |

- Lý do có V2: θ\* được Evolver chọn theo kết quả ở 60 thế hệ (lệch tầm, §28). Trong quần thể cuối có θ chạy tốt hơn ở 300 thế hệ.
- Lý do có V4: θ_2 là dự phòng khi V2 chọn trúng θ thắng nhờ may. Mốc 150 vì Spearman giữa thứ hạng ở thế hệ 150 và 300 là +0,55 đến +0,76; ở thế hệ 30 thì không tin được.
- Code: `metade/scenario/Scenario_GuardVariants.py` (khoá `"V2 pool-src"`, `"V4 top2-150"`), `Scenario_GuardHoldout.py` (kênh mới, θ ô lân cận).

## 2. Kết quả — kịch bản 1: 15 km², sàn 4,5 Mbps (17 ô)

Sum-rate trung bình (Mbps) trên 20 kênh; ngoặc là số kênh đạt sàn; w/t/l = thắng/hoà/thua có ý nghĩa (Wilcoxon cặp p < 0,05 và > 10/20 kênh).

### 2.1 Kênh đích §32 (8100–8119)

| M / K | GA | HGA | Fresh | V1 | V2 | V4 | V2 vs GA/HGA | V4 vs GA/HGA |
|---|---|---|---|---|---|---|---|---|
| 10 / 10 | 192.6 | 159.9 | 484.3 | 316.3 (14) | 336.0 (14) | **411.0 (18)** | w / w | w / w |
| 20 / 20 | 484.0 | 377.5 | 717.4 | 552.6 (9) | 641.5 (10) | **643.8 (10)** | w / w | w / w |
| 30 / 24 | 1411.9 | 1354.1 | 1443.4 | 1405.1 (15) | **1415.2 (15)** | 1406.6 (15) | t / t | t / t |
| 30 / 30 | 1467.1 | 1547.4 | 1699.9 | 1678.5 (15) | 1680.1 (15) | **1687.7 (15)** | w / t | w / w |
| 30 / 60 | 1566.6 | 1520.4 | 2107.2 | 1412.5 (9) | **1925.2 (13)** | 1812.1 (12) | t / t | t / t |
| 40 / 40 | 3149.3 | 3156.4 | 2960.2 | 3209.4 (19) | 3209.4 (19) | **3211.8 (19)** | t / t | t / t |
| 50 / 50 | **4502.7** | 4438.9 | 4329.5 | 4299.1 (19) | 4299.1 (19) | 4470.7 (20) | t / t | t / t |
| 50 / 70 | 3968.8 | 4589.6 | 4484.0 | 5208.3 (20) | **5260.8 (20)** | 5238.2 (20) | t / t | t / t |
| 50 / 100 | 4193.8 | 3223.5 | 4334.0 | 4642.8 (16) | 3971.0 (14) | **4792.6 (17)** | t / t | t / t |
| 60 / 125 | 5193.9 | 3991.6 | 6691.6 | 6640.5 (18) | 7188.9 (20) | **7376.7 (20)** | w / w | w / w |
| 70 / 50 | 5665.5 | 5627.4 | 5441.4 | 5793.2 (20) | 5793.2 (20) | **5813.2 (20)** | w / w | w / w |
| 70 / 70 | 6625.1 | 6790.5 | 6403.5 | **6877.6 (20)** | **6877.6 (20)** | 6871.4 (20) | w / t | w / t |
| 70 / 150 | 4984.8 | 3943.9 | 7553.2 | **8305.3 (18)** | **8305.3 (18)** | 7816.3 (17) | w / w | w / w |
| 80 / 200 | 2569.2 | 2046.3 | 9141.8 | 8604.1 (16) | 8604.1 (16) | **10081.8 (18)** | w / w | w / w |
| 90 / 250 | −10.8 | 1147.3 | 6997.2 | **10382.1 (16)** | **10382.1 (16)** | 7749.3 (12) | w / w | w / w |
| 100 / 100 | 10000.9 | 9714.5 | 9733.9 | 10240.9 (20) | **10386.0 (20)** | 10325.5 (20) | w / w | w / t |
| 100 / 300 | −16.3 | −18.3 | 1431.2 | **6498.8 (9)** | **6498.8 (9)** | 5211.0 (7) | w / w | w / w |

Bold = cao nhất trong nhóm ≈ 8.500 calls (GA, HGA, V1, V2, V4).

### 2.2 20 kênh mới (8200–8219), θ giữ nguyên

| M / K | GA | V1 | V2 | V4 | V2 vs GA/HGA | V4 vs GA/HGA |
|---|---|---|---|---|---|---|
| 10 / 10 | 230.8 | 325.5 | 395.9 | **513.5** | w / w | w / w |
| 20 / 20 | 572.6 | 811.4 | 596.0 | **868.0** | t / t | w / w |
| 30 / 24 | 1599.4 | 1681.4 | 1802.0 | **1804.6** | w / t | w / w |
| 30 / 30 | 1570.7 | 1920.0 | 1976.4 | **1983.8** | w / w | w / w |
| 30 / 60 | 1002.1 | 1498.0 | **1705.0** | 1602.7 | t / t | w / t |
| 40 / 40 | 2437.7 | **3020.2** | **3020.2** | 2993.2 | t / w | w / t |
| 50 / 50 | 3847.5 | **4315.3** | **4315.3** | 4260.5 | w / t | t / t |
| 50 / 70 | 4739.3 | **5115.4** | 5050.9 | 5061.9 | t / t | t / t |
| 50 / 100 | 3434.0 | 4501.9 | 3785.7 | **4819.7** | t / t | t / t |
| 60 / 125 | 5352.6 | 6824.9 | 6765.9 | **7275.6** | t / t | w / w |
| 70 / 50 | 5596.2 | 5770.5 | 5770.5 | **5809.1** | w / w | w / w |
| 70 / 70 | 6837.4 | 6936.4 | 6936.4 | **6963.8** | t / w | t / w |
| 70 / 150 | 6326.3 | **8873.9** | **8873.9** | 8811.1 | w / w | t / w |
| 80 / 200 | 2697.1 | 9680.2 | 9680.2 | **10704.5** | w / w | w / w |
| 90 / 250 | 660.3 | **9789.2** | **9789.2** | 8582.6 | w / w | w / w |
| 100 / 100 | 10200.5 | 10439.0 | **10549.1** | 10538.9 | w / w | w / w |
| 100 / 300 | −16.5 | **6516.2** | **6516.2** | 3714.7 | w / w | w / w |

### 2.3 Tổng hợp thắng / hoà / thua (17 ô)

| | V1 | V2 | V4 |
|---|---|---|---|
| Kênh đích, vs GA | 8/9/0 | 11/6/0 | 11/6/0 |
| Kênh đích, vs HGA | 8/9/0 | 9/8/0 | 9/8/0 |
| Kênh đích, vs fresh | 8/8/1 | 8/8/1 | 5/11/1 |
| Kênh mới, vs GA | 8/9/0 | 10/7/0 | 12/5/0 |
| Kênh mới, vs HGA | 10/7/0 | 10/7/0 | 12/5/0 |
| Số ô thắng còn lại sau Holm (17 kiểm định), kênh đích vs GA / HGA | 4 / 5 | 5 / 7 | 6 / 6 |
| Số ô thắng còn lại sau Holm, kênh mới vs GA / HGA | 3 / 4 | 5 / 5 | 7 / 8 |
| Thua sau Holm (mọi dòng) | 0 | 0 | 0 |
| θ mượn từ ô lân cận (34 cặp), vs GA / HGA / θ ô tự chọn | 17/17/0 · 17/17/0 · 4/26/4 | 17/17/0 · 16/18/0 · 4/27/3 | không thử |
| Kênh trượt sàn, kênh đích (trên 340) | 67 | 62 | 60 |
| Kênh trượt sàn, kênh mới (trên 340) | 58 | 60 | 53 |
| Kênh khả thi bị bỏ lỡ (= trượt − 31 kênh chưa giải được) | 36 | 31 | 29 |

Holm tính ngày 26/11/2026 từ p-value trong `summary.json` (17 ô một họ kiểm định).

## 3. Kết quả — kịch bản 2: 400 km², sum-rate không sàn (8 ô, §27)

| M / K | GA | HGA | Fresh | V1 | V2 | V4 | V2 vs GA/HGA/fresh | V4 vs GA/HGA/fresh |
|---|---|---|---|---|---|---|---|---|
| 10 / 50 | 466.1 | 468.1 | 475.1 | 473.8 | **474.9** | **474.9** | w / t / t | w / t / t |
| 10 / 100 | 560.6 | 576.6 | 589.0 | 578.1 | 578.1 | **580.7** | w / t / t | t / t / t |
| 10 / 150 | 543.8 | 556.4 | 634.0 | **587.0** | 565.0 | 574.3 | w / w / l | w / w / l |
| 10 / 200 | 673.2 | 675.2 | 692.2 | **686.7** | 683.7 | 684.6 | w / w / l | w / w / l |
| 15 / 50 | 497.8 | 497.7 | 510.3 | 505.3 | 505.3 | **507.5** | t / t / l | t / t / l |
| 15 / 100 | 599.9 | **633.2** | 653.8 | 614.8 | 605.9 | 610.4 | t / t / l | t / t / l |
| 15 / 150 | 679.4 | 681.5 | 732.0 | 699.1 | **708.5** | 707.5 | w / w / t | w / w / t |
| 15 / 200 | 854.5 | 855.9 | 865.0 | **861.1** | 858.0 | 860.4 | w / t / t | w / t / t |

Kênh mới (8200–8219), mean: 10/50 GA 462.2, V1 469.1, V2 469.6, V4 469.3 · 10/100 GA 556.8, V1 570.4, V2 570.4, V4 571.5 · 10/150 GA 531.4, V1 593.8, V2 565.1, V4 597.7 · 10/200 GA 615.4, V1 622.6, V2 623.5, V4 640.7 · 15/50 GA 516.2, V1 513.9, V2 513.9, V4 523.7 · 15/100 GA 630.6, V1 638.4, V2 641.4, V4 656.2 · 15/150 GA 668.5, V1 695.0, V2 715.3, V4 714.3 · 15/200 GA 796.7, V1 800.8, V2 799.8, V4 804.6.

| | V1 | V2 | V4 |
|---|---|---|---|
| Kênh đích, vs GA / HGA / fresh | 3/5/0 · 1/7/0 · 0/3/5 | 6/2/0 · 3/5/0 · 0/4/4 | 5/3/0 · 3/5/0 · 0/4/4 |
| Kênh mới, vs GA / HGA | 4/4/0 · 3/5/0 | 3/5/0 · 3/5/0 | 5/3/0 · 4/4/0 |
| Thắng sau Holm (8 kiểm định), kênh đích vs GA / HGA | 2 / 1 | 6 / 1 | 3 / 2 |
| Thắng sau Holm, kênh mới vs GA / HGA | 2 / 1 | 3 / 2 | 3 / 3 |
| θ mượn từ ô lân cận (16 cặp), vs GA / HGA / θ ô tự chọn | 7/9/0 · 5/7/4 · 0/13/3 | 8/8/0 · 5/10/1 · 3/8/5 | không thử |

## 4. Những điểm đã quan sát được (số đo, chưa phải kết luận)

**V2**
- Ở 8/17 ô floor45 (40/40, 50/50, 70/50, 70/70, 70/150, 80/200, 90/250, 100/300) và 2/8 ô users400 (10/100, 15/50), V2 chọn đúng θ của V1 (cùng giá trị). Pool chỉ khác V1 ở 9 ô còn lại.
- Thắng V1 rõ ở 30/60 (+36 %), 20/20, 60/125. Thua V1 rõ ở 50/100 (−14 %, kênh mới −16 %) và 20/20 trên kênh mới (596 vs 811).
- **Không ổn định:** bỏ 2/5 kênh nguồn thì θ được chọn đổi ở 6/17 ô (chỉ giữ nguyên 1–5/10 tổ hợp). V1 giữ nguyên 10/10 tổ hợp ở 8/17 ô.
- Tốn gấp đôi offline (≈ 1,8 triệu calls thêm) mà ở kênh mới chỉ hơn V1 2 ô thắng GA.

**V4**
- Mạnh nhất ở ô nhỏ và ô khó vừa: 10/10 (+30 % so với V1, 18/20 kênh đạt sàn), 20/20, 60/125, 80/200 (10.082 vs 8.604, 18/20 kênh đạt sàn).
- **Yếu ở ô quá tải:** 90/250 (7.749 vs V1 10.382; 12 vs 16 kênh đạt sàn) và 100/300 (5.211 vs 6.499; kênh mới 3.715 vs 6.516). Nghi do hai θ chia ngân sách nửa đầu, nhánh giữ lại ở thế hệ 150 không phải θ đi xa nhất (chưa kiểm tra).
- Nửa đầu lên chậm hơn V1/V2 vì chia ngân sách (thấy rõ ở hình hội tụ 80/200).
- Dùng 9.040 calls, hơn GA/HGA 6 %: so sánh chưa hoàn toàn cùng ngân sách.
- vs fresh chỉ thắng 5/17 ô (V1, V2: 8/17).

**Chung**
- V2 và V4 được chọn ra sau khi xem kết quả trên chính 20 kênh đích; V1 có trong kế hoạch §33 (22/11) trước khi chạy. Kênh mới (8200–8219) là kiểm tra công bằng cho cả ba, và trên đó V2/V4 vẫn không thua lần nào.

## 5. Nếu quay lại V2 / V4: việc còn mở

1. V4 cùng ngân sách: ≈ 8.500 calls (ví dụ chuyển mốc sang thế hệ ≈ 120, hoặc 2 θ × 20 × 121 + 20 × 180 ≈ 8.440).
2. V4 dựng trên top-2 của **thư viện** (như V1) thay vì pool: bỏ chi phí offline 1,8 triệu và tránh θ "may" của pool.
3. Tìm hiểu vì sao V4 thua V1 ở 90/250 và 100/300: so θ_1/θ_2 ở thế hệ 150 với giá trị cuối (dữ liệu đã có trong `variants.npz`, không cần chạy lại).
4. V2 với nhiều kênh nguồn hơn (> 5) để giảm chọn θ nhờ may.

## 6. Dữ liệu và hình

- Số liệu từng ô: `<kịch bản>/S1_M###_K###/summary.json`, `variants.npz`; kênh mới và θ lân cận: `<kịch bản>/holdout/S1_M###_K###/`.
- Bảng tổng: `NUMERICAL_RESULTS.md`, `<kịch bản>/VARIANTS_OVERVIEW.md`, `<kịch bản>/HOLDOUT_OVERVIEW.md`.
- Hình hội tụ: `<kịch bản>/figs_convergence/` (mọi đường), `<kịch bản>/figs_convergence_3arms/V2/`, `.../V4/`.
- Sơ đồ: `figs_algorithms/3_V2.png`, `figs_algorithms/4_V4.png`.
- Chạy lại: `python3 -m metade.scenario.Scenario_GuardVariants --family {floor45|users400} M K`, rồi `Scenario_GuardHoldout`; lệnh đầy đủ ở `README.md` của thư mục này và README gốc.
