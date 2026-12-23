# 14_paper_area — diện tích vùng phủ theo các bài báo (15 km²), N/K lớn, sàn 4,5 Mbps

> **ℹ Kiểm tra Thứ Năm 26/11/2026, 20:10.** Kế hoạch §33 nhắc ở cuối file đã làm xong (23–26/11/2026): `../15_guard_variants/`. Từ Thứ Năm 26/11/2026 tập trung V1.

Bắt đầu 20/11/2026. Tóm tắt ở PROGRESS §32.

## Câu hỏi

Ở đúng diện tích các bài cùng nhóm dùng (15 km², TAES '25 / TCOM '26) thay vì 20 × 20 km² của mã
gốc, với bài **sum-rate có sàn cứng 4,5 Mbps cho mọi user** (khả thi), Guard so với fresh MetaDE
và GA/HGA **mặc định** (cấu hình GECCO '24 / TAES '25, không tune) thế nào khi N, K tăng?

## Lưới (1 vệ tinh 100 ăng-ten, AP 2 ăng-ten, path loss `uma` = TAES '25)

| N (AP) | K (user) | Nguồn |
|---|---|---|
| 30 | 24 | GECCO '24 |
| 30 | 60 | GECCO '26 |
| 50 | 70 | TAES '25 |
| 70 | 50 | TCOM '26 |
| 50 | 100 | lớn hơn mọi bài |
| 70 | 150 | lớn hơn mọi bài |

20 kênh đích seed 8100–8119, thư viện θ từ seed 8000–8004, như `13_paper_scale`.

## Quy trình mỗi ô

Giống `13_paper_scale`: `Scenario_Grid.run` (đợt A, 8.500 calls) rồi `Scenario_GridScaled.run`
(đợt B, G = 300·K(S+M)/110 thế hệ, Guard/GA/HGA cùng calls — bảng nên đọc).

## Lệnh

```bash
cd python
./metade/scenario/run_paper_area.sh [floor45]                    # 6 ô song song
python3 -m metade.scenario.Scenario_PaperArea 50 70 [floor45]    # một ô
python3 -m metade.scenario.Scenario_PaperArea plot [floor45]     # vẽ lại + OVERVIEW.md
```

## Bố cục

```
floor45/
    OVERVIEW.md
    uma_taes25_15km2/S1_M<M>_K<K>/        đợt A; scaled_generations/ = đợt B
logs/floor45/<M>_<K>.log
```

## Kiểm tra trước khi chạy (20/11/2026)

- Dò khả thi (GA 30k calls, max-min, 5 kênh): sàn 4,5 đạt trên 4–5/5 kênh ở mọi ô (PROGRESS §32).
- `_select` đặt `Scenario_Grid.AREA_KM = √15 ≈ 3,873 km`; mặc định của các script cũ không đổi.
- Thời gian một lần gọi hàm mục tiêu: 30/24 0,038 ms, 30/60 0,065, 50/70 0,128, 70/50 0,056,
  50/100 0,100, 70/150 0,374 ms.

## Nhật ký chạy

- 20/11/2026: khởi chạy `run_paper_area.sh floor45` (6 tiến trình, `caffeinate`, cắm sạc).
- 20/11/2026 23:03: xong 30/24, 30/60, 70/50, 50/70 (không lỗi). 70/150 xong đợt A 19/20, 50/100 đợt B
  7/20 — đang chạy. Số thô tạm thời trong `floor45/OVERVIEW.md`.
- 20/11/2026 23:15: **huỷ đợt B của 70/150** theo yêu cầu user (813k calls/arm, ước 7–8 giờ). Đợt A
  (8.500 calls) đủ 20/20 kênh, giữ nguyên trong `S1_M70_K150/`; `scaled_generations/` rỗng.
- 20/11/2026: xong 50/100 (không lỗi); bước vẽ tự động chạy xong, `floor45/OVERVIEW.md` có 5 ô đợt B
  (70/150 chỉ có đợt A, xem `S1_M70_K150/table.md`).

## Dãy N = K (21/11/2026)

GECCO '24 Hình 3 quét N = K từ 10 đến 50 (Hình 2: N = 19, K = 25; Bảng 2: 50/70; so vét cạn: K = 5,
N = 3–5). Ở đây quét N = K = 10, 20, 30, 40, 50, 70, 100 ở 15 km², sàn 4,5 Mbps, **chỉ đợt 8.500
calls** (Guard/GA/HGA mỗi bên 8.500, fresh 365.040). Kết quả: `floor45/nk_sweep_15km2/`, bảng
`floor45/SWEEP_OVERVIEW.md`.

```bash
./metade/scenario/run_paper_area_sweep.sh floor45                  # 7 ô song song
python3 -m metade.scenario.Scenario_PaperArea sweep 40 floor45     # một ô
python3 -m metade.scenario.Scenario_PaperArea sweep plot floor45   # vẽ lại + SWEEP_OVERVIEW.md
```

- 21/11/2026: khởi chạy (7 tiến trình, `caffeinate`).
- 21/11/2026: 7 ô xong, không lỗi → `floor45/SWEEP_OVERVIEW.md`.

22/11/2026 — probe biên sàn (vì sao sàn dễ dần theo N = K): 10 kênh đích đầu (8100–8109), 15 km², `uma`; script `scratchpad/why_easy.py` (tạm). Trung vị trên kênh:

| N = K | khoảng cách user xa nhất → AP gần nhất (km) | rate user yếu nhất, chỉ AP gần nhất, không can nhiễu (Mbps) | toàn 1 + công suất max: min rate (Mbps), số kênh đạt sàn | tỉ lệ user chung AP gần nhất |
|---|---|---|---|---|
| 10 | 1,34 | 0,1 | 0,53 — 0/10 | 0,39 |
| 20 | 1,02 | 0,8 | 0,99 — 0/10 | 0,44 |
| 30 | 0,81 | 4,4 | 1,16 — 1/10 | 0,43 |
| 40 | 0,76 | 7,1 | 1,03 — 1/10 | 0,43 |
| 50 | 0,71 | 10,3 | 0,22 — 0/10 | 0,43 |
| 70 | 0,62 | 19,7 | 0,17 — 0/10 | 0,43 |
| 100 | 0,55 | 30,4 | 0,06 — 0/10 | 0,43 |

Ghi nhận (số đo, chưa phải kết luận): hạt giống toàn 1 của GA không đạt sàn ở mọi cỡ.

22/11/2026 — guard so với fresh trong dãy N = K (số đo, chưa phải kết luận). Trên kênh cả hai đạt sàn, guard/fresh − 1: N = K = 10 trung vị −2,9 % (trung bình −7,6 % do một kênh −40,9 %); 20: −8,1 %; 30: −13,1 %; 40: −0,6 %; 70: +1,3 %. Khi cùng 8.500 calls, guard hơn fresh ở 17–20/20 kênh mọi cỡ; fresh cần trung vị khoảng 120k–350k calls để bằng giá trị cuối của guard (70: không bằng được).


## Nhánh phải chữ U (22/11/2026)

Dọc đường biên khả thi M ≈ 3,3·K^0,6 (15 km², sàn 4,5 Mbps), chỉ đợt 8.500 calls. Ô mới 60/125, 80/200, 90/250, 100/300, 120/400 ghi vào `floor45/uma_taes25_15km2/`; bảng `floor45/RIGHT_ARM_OVERVIEW.md` (kèm 50/100, 70/150 đã có).

```zsh
./metade/scenario/run_paper_area_right.sh floor45                    # 5 ô song song
python3 -m metade.scenario.Scenario_PaperArea right 80 200 floor45   # một ô
python3 -m metade.scenario.Scenario_PaperArea right plot floor45     # vẽ lại + RIGHT_ARM_OVERVIEW.md
```

- 22/11/2026: khởi chạy (5 tiến trình, `caffeinate`, cắm sạc). Log `logs/floor45/right_<M>_<K>.log`.

22/11/2026 — hình so sánh theo từng (M, K): `metade/scenario/Plot_PaperAreaCompare.py` → `results/14_paper_area/floor45/figs_compare/{nk_sweep,paper_cells,right_arm}/M<MMM>_K<KKK>_{1_sumrate,2_cost}.png` (15 ô đã xong; nhánh phải thêm khi chạy xong). Hình 1: sum-rate từng kênh Guard/GA/HGA; hình 2: best-so-far theo calls, % của fresh, Guard dừng ở 8.500 (43× ít hơn). Trung vị % của fresh trong tiêu đề hình 2 tính cả kênh Guard không đạt sàn: 10/10 92,4; 20/20 88,2; 30/30 84,9; 40/40 99,4; 50/50 95,8; 70/70 101,3; 100/100 94,2; 30/24 95,9; 30/60 75,6; 50/70 99,2; 70/50 100,3; 50/100 77,4; 70/150 100,0.
22/11/2026: hình 1 đổi sang hội tụ sum-rate (`_1_sumrate_convergence.png`), xem `floor45/figs_compare/README.md`.
22/11/2026 17:50: chưa ô nhánh phải nào xong (5 tiến trình trên 8 lõi, tải ≈ 7,5, chậm hơn ước). 60/125 xong 6/20 kênh đích; 80/200 xong thư viện θ; 90/250 và 100/300 ở thư viện 3/5; 120/400 ở 1/5 (≈ 1.000 s mỗi lần fresh). Ước: 60/125 khoảng 45 phút nữa, 80/200 khoảng 2 giờ, 120/400 khoảng 7 giờ. Đặt tiến trình nền tự vẽ hình khi mỗi ô xong.
22/11/2026 18:30: xong 60/125 (20/20 kênh, không lỗi), hình ở `figs_compare/right_arm/M060_K125_*`. Số đo: đạt sàn fresh/guard/GA/HGA 18/19/14/11; guard > GA 13/20 (p = 0,09), > HGA 15/20 (p = 0,005), > fresh 10/20 (p = 0,73); sum-rate kênh cả hai đạt sàn guard/fresh 7.405/7.421 (17 kênh). Kết luận chờ user duyệt.
22/11/2026 18:37: kết quả từng phần (số đo). 80/200 8/20 kênh: đạt sàn fresh/guard/GA/HGA 7/1/2/2, guard > GA 3, > HGA 5, > fresh 1. 90/250 4/20: 3/2/0/1, guard > GA 3, > HGA 2, > fresh 0. 100/300 2/20: 1/2/0/0, guard thắng cả ba ở cả 2 kênh. 120/400 ở thư viện 4/5.
22/11/2026 — chẩn đoán dấu hiệu xấu ở nhánh phải (số đo, chưa phải kết luận). Kênh guard không đạt sàn: tổng thiếu hụt trung vị chỉ 2–10 Mbps (80/200: −7,4 Mbps trên 200 user) và vẫn đang cải thiện ở 50 thế hệ cuối (80/200: 9/9 kênh). Lần đầu guard đạt sàn (trung vị calls): 10/10 2.700; 50/100 3.260; 60/125 4.060; 70/150 4.300; 90/250 5.310; 100/300 5.720 — sát 8.500. Fresh lần đầu đạt sàn: 10/10 10.511; 50/100 51.109; 60/125 115.680; 70/150 232.969; 80/200 306.565; 90/250 326.228; 100/300 361.557 (≈ hết 365.040).
22/11/2026 — kiểm pha đua của guard trên dữ liệu đã có (số đo, chưa phải kết luận). `race` lưu cả 300 thế hệ của 5 θ. θ được chọn (dẫn đầu ở thế hệ 30) trùng θ tốt nhất ở thế hệ 300 chỉ 0–7/20 kênh, trung bình 3,5/20 (chọn ngẫu nhiên: 4/20). Hạng cuối trung bình của θ được chọn (1 = tốt nhất, 5 θ): 10/10 3,0; 30/30 4,2; 50/50 3,5; 100/100 3,6; 30/60 3,0; 50/100 4,2; 60/125 2,5; 70/150 2,7. Spearman giữa hạng ở thế hệ 30 và 300: 10/10 +0,13; 30/30 −0,24; 50/50 −0,32; 100/100 −0,11; 30/60 +0,01; 50/100 −0,67; 60/125 +0,20; 70/150 +0,08 (thế hệ 150 so với 300: +0,23…+0,76). θ tốt nhất trong 5 (chạy đủ 300 thế hệ, 30.100 calls) hơn GA@8.500 ở 10–20/20 kênh mọi ô (so sánh không cùng ngân sách).
22/11/2026 19:40: xong 80/200 (20/20, không lỗi), hình `figs_compare/right_arm/M080_K200_*`. Số đo: đạt sàn fresh/guard/GA/HGA 17/2/5/4; guard > GA 8/20 (p = 0,37), > HGA 11/20 (p = 0,93), > fresh 2/20 (p = 2e-5). Ở 8.500 calls gần như không thuật toán rẻ nào đạt sàn; so sánh chủ yếu trên độ thiếu hụt. Kết luận chờ user duyệt. Từng phần: 90/250 12/20, 100/300 8/20, 120/400 3/20 kênh đích.
22/11/2026 — phân rã khoảng cách guard − GA (số đo, chưa phải kết luận): guard − GA = [guard − θ̂] + [θ̂ − GA], θ̂ = θ cố định tốt nhất trong thư viện chọn leave-one-out trên 19 kênh còn lại, chạy một mình 300 thế hệ (6.020 calls, ít hơn GA 8.500). Trung bình Mbps (chọn + thư viện): 10/10 134+53; 20/20 −2+17; 30/30 −408+211; 40/40 −126+60; 50/50 89−362; 70/70 −398+252; 100/100 −846+240; 30/24 −92−7; 30/60 −335+127; 50/70 −286+1239; 70/50 −387+128; 50/100 −2632+1215; 60/125 1702+38; 70/150 314+2814; 80/200 −7576+6035. θ̂ > GA: 10/10 18/20 (p = 0,001), 30/30 16 (0,012), 70/70 14 (0,015), 70/50 12 (0,027), 70/150 18 (4e-5), 80/200 18 (8e-5), 100/100 14 (0,058); 50/50 4/20 (p = 0,001, thua). F của θ̂: 0,00–0,59 (50/100 θ̂ có F = 0) → giả thuyết 'lọc F < 0,2' không được ủng hộ. 80/200: θ̂ một mình hơn GA 18/20, nên giải thích 'thiếu calls' trước đó không đúng; θ được đua chọn tắc sớm.
22/11/2026 20:40: xong 90/250 (20/20, không lỗi), hình `figs_compare/right_arm/M090_K250_*`. Đạt sàn fresh/guard/GA/HGA 11/2/0/2; guard > GA 13/20 (p = 0,009, chủ yếu trên độ thiếu hụt), > HGA 14/20 (p = 0,053), > fresh 4/20 (p = 0,001). Phân rã: guard − GA 1325 = chọn -9068 + thư viện 10393 Mbps; θ̂ > GA 19/20, θ̂ đạt sàn 16/20. Kết luận chờ user duyệt.
22/11/2026 21:17: huỷ 120/400 theo yêu cầu user (đã xong 7/20 kênh đích; dữ liệu dở dang giữ lại, không vào bảng/hình vì chưa đủ 20 kênh). Chỉ còn 100/300 đang chạy.
22/11/2026 21:27: xong 100/300 (20/20, không lỗi), hình `figs_compare/right_arm/M100_K300_*`. Đạt sàn fresh/guard/GA/HGA 2/2/0/0 — sàn quá khó cho mọi thuật toán, so sánh gần như toàn bộ trên độ thiếu hụt. guard > GA 12/20 (p = 0,33), > HGA 11/20 (p = 0,41), > fresh 4/20 (p = 0,076). Phân rã: guard − GA 1500.5 = chọn -3601.5 + thư viện 5102.1; θ̂ > GA 20/20 (p = 1.9e-06), θ̂ đạt sàn 7/20, θ̂ > fresh 16/20. **Nhánh phải chữ U (§32) chạy xong** (120/400 đã huỷ). Kết luận chờ user duyệt.

## Việc tiếp theo (22/11/2026)

Sau khi nhánh phải xong: chẩn đoán guard theo từng khâu và sửa đúng khâu để thắng GA/HGA — kế hoạch ở PROGRESS §33. Dùng lại kết quả fresh và GA/HGA trong thư mục này, chỉ chạy lại guard.

## Kết quả

Chờ chạy xong và user duyệt.
- Chủ Nhật 29/11/2026: thêm `floor45/small_15km2/` (3/5, 4/5, 5/5, 15/15), chạy bằng `Scenario_PaperArea small M K` trong `run_small_sizes.sh`; dùng cho S1-small của bài (xem `15_guard_variants/floor45_small`).
