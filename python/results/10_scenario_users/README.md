# 10_scenario_users — nhiều user hơn, nhiều AP hơn

> **ℹ Kiểm tra Thứ Năm 26/11/2026, 20:10.** Đúng cho §27. Guard V0–V6 (gồm V1) đã chạy lại trên chính lưới này ở `../15_guard_variants/users400_sumrate/` (PROGRESS §33, 24/11/2026).

Bắt đầu ngày 03/11/2026. Ghi lại đầy đủ để rút kinh nghiệm, kể cả những lần chạy hỏng.
Tóm tắt nằm ở PROGRESS §27.

## Vì sao có thư mục này

Kịch bản gốc chỉ có 10 user và 10 AP trên 400 km². Thư mục này hỏi: kết luận "Guard
k=5 ≈ fresh MetaDE mà ít call hơn khoảng 43×" có còn đúng khi K tăng không?

**Tham chiếu thực tế (tra 03/11):**
- 3GPP TR 38.901, kịch bản RMa (nông thôn macro): ISD 1.732 m hoặc 5.000 m, BS cao 35 m.
  Với 400 km², tương ứng khoảng 18 site (ISD 5 km) đến khoảng 150 site (ISD 1,7 km).
- Mô phỏng RMa thường giả định khoảng 10 UE hoạt động mỗi sector. Đây là giả định của các
  nghiên cứu, không có trong spec.
- 10 AP trên 400 km² cho ISD khoảng 6 km, tức kịch bản nông thôn thưa. Vệ tinh có ý
  nghĩa nhất đúng ở kịch bản này (Riera-Palou và cộng sự, IEEE Access 2022).
- K trong mô hình là số user **phát cùng lúc trên cùng tài nguyên** (τ = K), không phải dân số.
  K = 50–200 là hợp lý.

## Bố cục

```
OVERVIEW.md                       tổng hợp đợt A (GA/HGA/Guard 8.500 calls)
OVERVIEW_scaled_generations.md    tổng hợp đợt B (thế hệ tăng theo gene)
S1_M<M>_K<K>/                     mỗi scenario một folder
    table.md                          đợt A: bảng so sánh + calls-to-target
    fig_sumrate_algorithms.png        đợt A: sum-rate 4 thuật toán
    fig_budget_fresh_vs_guard.png     đợt A: fitness theo calls, fresh vs guard
    summary.json, data.npz            số liệu + checkpoint (data.npz chứa fresh và thư viện θ)
    scaled_generations/               đợt B: cùng cấu trúc
_archive_user_sweep_K10_K25/      đợt thử đầu (Scenario_UserSweep), không có trace calls
logs/                             log của mọi lần chạy
```

Quy tắc đã thống nhất với user: **mỗi scenario một folder; hình sum-rate và hình
budget là hai PNG riêng, không bao giờ gộp nhiều panel vào một file.**

## Setup chung

| | |
|---|---|
| Hệ thống | 1 vệ tinh (100 ăng-ten), M AP (2 ăng-ten mỗi AP), K user, vùng 20 × 20 km² |
| Lưới | M = 10 với K ∈ {10, 25, 50, 100, 150, 200}; M = 15 với K ∈ {50, 100, 150, 200} |
| Mục tiêu | sum-rate (không ràng buộc) |
| Kênh đích | 20 kênh, seed 8100–8119; **mọi thuật toán chạy trên cùng 20 kênh** |
| Thư viện θ | 5 lần fresh MetaDE trên kênh nguồn seed 8000–8004, cùng (M, K) |
| Topology | AP lấy từ seed, user từ seed+1, kênh từ seed+2 → 10 AP đầu của M = 15 trùng M = 10; 50 user đầu của K = 100 trùng K = 50 |
| Fresh MetaDE | đúng bài báo, 365.040 calls/kênh, giữ nguyên ở cả hai đợt |
| Code | `metade/scenario/Scenario_Grid.py` (đợt A), `Scenario_GridScaled.py` (đợt B) |

## Đợt A — budget cố định như pipeline cũ (8.500 calls)

GA/HGA/Guard dùng 300 thế hệ, quần thể 20 (Guard 8.500 calls; GA/HGA được 8.500 cho
công bằng). Fresh: 365.040.

| Scenario | GA | HGA | Guard | Fresh | Guard thua fresh (TB) | Guard đạt 99,9 % fresh |
|---|---|---|---|---|---|---|
| M10 K10 | 296,23 | 296,69 | **300,86** | 300,86 | 0,00 % | 20/20, ít call hơn 1,5× |
| M10 K25 | 383,67 | 387,11 | **390,37** | 391,96 | 0,43 % | 17/20, ít call hơn 6,1× |
| M10 K50 | 466,07 | 468,07 | 463,29 | 475,09 | 2,5 % | 3/20 |
| M10 K100 | 560,57 | 576,56 | 528,55 | 589,02 | 10,4 % | 0/20 |
| M10 K150 | 543,81 | 556,42 | 575,58 | 633,96 | 8,5 % | 4/20 |
| M15 K50 | 497,77 | 497,74 | 491,65 | 510,30 | 3,8 % | 2/20 |
| M15 K100 | 599,91 | 633,23 | 597,23 | 653,79 | 8,1 % | 4/20 |
| M15 K150 | 679,37 | 681,52 | 686,67 | 732,01 | 5,3 % | 4/20 |
| M10 K200 | 673,20 | 675,18 | 681,28 | 692,17 | 1,4 % | 5/20 |
| M15 K200 | 854,47 | 855,95 | 849,05 | 865,00 | 1,7 % | 4/20 |

**Đọc:** từ K ≥ 50, Guard ở 8.500 calls thua fresh. Hình budget (ví dụ M10 K100) cho thấy
lý do: tại 8.500 calls Guard **vẫn đang leo dốc**. Ở cùng số call, Guard luôn ở trên fresh
(khoảng 95 % so với khoảng 68 % ở mốc 8.500). Fresh chỉ nhảy lên giá trị cuối ở vòng
power-up, quanh 300 nghìn calls. Vấn đề là budget bị cắt, không phải việc tái dùng θ.

## Đợt B — số thế hệ tăng tuyến tính theo gene

```
G     = round(300 × K(S+M) / 110)      mốc: 1 sat / 10 AP / 10 user = 110 bit → 300 thế hệ
probe = round(0,1 × G)                 (30/300 như cũ)
calls Guard = 5·20·(probe+1) + 20·(G − probe);   GA/HGA được đúng bằng số đó
```

Fresh và thư viện θ **dùng lại** từ đợt A (cùng kênh, cùng seed), không chạy lại. Vòng đua
chạy đúng như khi triển khai thật: mỗi θ chạy `probe` thế hệ, rồi chỉ θ dẫn đầu chạy tiếp.
Code assert rằng 30 thế hệ đầu của mỗi đường đua trùng khớp đợt A. Assert đã qua.

| Scenario | G | Calls/arm | GA | HGA | Guard | Fresh | Calls đạt 99,9 %: fresh | Guard (đạt) | Fresh/Guard |
|---|---|---|---|---|---|---|---|---|---|
| M10 K25 | 750 | 21.100 | 383,86 | 387,57 | **391,96** | 391,96 | 20.464 | 3.750 (20/20) | 5,5× |
| M10 K50 | 1.500 | 42.100 | 466,85 | 471,34 | **475,16** | 475,09 | 314.416 | 12.850 (17/20) | 24,5× |
| M10 K100 | 3.000 | 84.100 | 593,60 | **594,66** | 591,51 | 589,02 | 327.742 | 30.310 (17/20) | 10,8× |
| M15 K50 | 2.182 | 61.180 | 501,90 | 504,56 | **507,34** | 510,30 | 306.030 | 37.380 (11/20) | 8,2× |
| M10 K150 | 4.500 | 126.100 | **726,58** | 726,06 | 721,03 | 633,96 | 324.041 | 31.100 (20/20) | 10,4× |
| M15 K100 | 4.364 | 122.260 | 677,29 | **678,17** | 670,25 | 653,79 | 340.142 | 32.200 (15/20) | 10,6× |
| M15 K150 | 6.545 | 183.320 | 862,35 | **863,65** | 826,17 | 732,01 | 313.526 | 34.700 (19/20) | 9,0× |
| M10 K200 | 6.000 | 168.100 | 868,87 | **874,25** | 867,61 | 692,17 | 328.812 | 29.250 (20/20) | 11,2× |
| M15 K200 | 8.727 | 244.480 | **1.056,63** | 1.052,33 | 1.047,96 | 865,00 | 322.701 | 26.950 (20/20) | 12,0× |

**Xu hướng ở K ≥ 100 (đợt B):** GA/HGA > Guard > fresh, đều rõ ràng.
- Guard hơn fresh: +15,1 % (M10 K150, thắng 20/20 kênh), +3,3 % (M15 K100), +14,6 % (M15 K150).
- GA/HGA hơn Guard trên 15–17/20 kênh. Ở M15 K150 GA/HGA hơn Guard 4,5 % (p ≈ 0,008).
- GA/HGA cũng phục vụ nhiều user hơn (M15 K150: 60 so với 45 user).
- Ở K = 200 khoảng cách GA/HGA–Guard nhỏ lại và **không còn ý nghĩa thống kê** (p = 0,14–0,76).
  Guard hơn fresh 27 % (M10) và 22 % (M15), thắng 20/20 kênh.
- Lạ: ở K = 200, fresh phục vụ nhiều user nhất (67 và 98 user) dù sum-rate thấp nhất. Nghiệm
  chưa hội tụ còn "nối rộng"; tối ưu sum-rate càng tốt thì càng tắt nhiều user.

**Toàn bộ đợt B đã xong 04/11/2026.**

## So sánh trực tiếp: cùng scenario, hai đợt

**M10 K25 (1 sat, 10 AP, 25 user):**

| | Đợt A: 300 thế hệ, 8.500 calls | Đợt B: 750 thế hệ, 21.100 calls |
|---|---|---|
| Guard thua fresh, TB / tệ nhất | 0,43 % / 6,8 % | **0,001 % / 0,016 %** |
| Guard đạt 99,9 % fresh | 17/20 kênh | **20/20 kênh** |
| Calls đạt 99,9 %: Guard vs fresh | 3.350 vs 20.464 | 3.750 vs 20.464 (**5,5×**) |
| Calls đạt 99,99 %: Guard vs fresh | 5.810 (12/20) vs 136.470 | 6.900 (19/20) vs 136.470 (**19,8×**) |
| GA / HGA thua fresh | 2,0 % / 1,4 % | 1,9 % / 1,3 % |

**M10 K50:** Guard từ thua 2,5 % (đợt A, đạt 99,9 % trên 3/20 kênh) lên ngang fresh
(−0,06 %, 17/20 kênh), với ít call hơn 24,5× để đạt 99,9 %.

**M10 K100:** Guard từ thua 10,4 % (đợt A) lên **hơn** fresh 0,53 % (thắng 16/20 kênh,
p = 0,009). Nhưng ở cùng 84.100 calls, **GA và HGA còn cao hơn Guard** (HGA hơn Guard trên
17/20 kênh, p = 0,011). Như vậy ở K = 100 fresh MetaDE với 365.040 calls tự nó đã thiếu
budget, và lợi thế của Guard so với GA/HGA biến mất.

**M15 K50:** Guard từ thua 3,8 % lên thua 0,64 %. Đạt 99,9 % trên 11/20 kênh, ít call
hơn 8,2×. Ở 99,99 % Guard không đạt (9/20).

## Rút kinh nghiệm

1. **Budget phải tăng theo kích thước bài toán.** Giữ nguyên 300 thế hệ khi gene dài gấp
   10–28 lần là thí nghiệm không công bằng, và làm Guard trông như thất bại. Mọi so sánh
   khi đổi K, M phải ghi rõ quy tắc budget.
2. **Đo "cùng fitness thì tốn bao nhiêu call", đừng chỉ đo "cùng call thì được bao
   nhiêu".** Cần ghi trace best-so-far theo số call (lớp `Tracer`). Nếu chỉ có giá trị cuối,
   không trả lời được câu hỏi này.
3. **Fresh MetaDE có điểm cuối "nhảy" ở vòng power-up.** Phần lớn giá trị cuối của fresh đến
   ở khoảng 300k calls, nên số call fresh cần để đạt 99,9 % gần bằng toàn bộ budget của nó.
4. **Trung vị calls-to-target gồm cả kênh không đạt (inf).** Nếu GA/HGA chỉ đạt 14–16/20
   kênh, trung vị của chúng có thể thấp hơn Guard nhưng tin cậy kém hơn. Luôn đọc kèm cột
   "đạt bao nhiêu kênh".
5. **Thắng/thua theo số kênh khác với thua trung bình.** Ở M10 K50 đợt B, HGA hơn Guard
   trên 16/20 kênh nhưng trung bình vẫn thấp hơn 0,7 %, vì vài kênh HGA kẹt rất nặng (đuôi
   8,7 %). Báo cáo cả hai.
6. **Khi K lớn, fresh MetaDE cũng bị thiếu budget.** 365.040 calls chia cho 12 θ × 20 vòng
   meta nghĩa là mỗi executor chỉ chạy 60 thế hệ (300 ở vòng power-up) trên gene dài 1.200+.
   Ở M10 K100 đợt B, cả Guard, GA và HGA đều vượt fresh. Fresh không còn là "mốc trần" ở K
   lớn, nên "đạt 99,9 % fresh" là mục tiêu dễ dần khi K tăng.
7. **Ở K ≥ 100, GA/HGA được nhiều thế hệ thì hơn Guard có ý nghĩa thống kê.** Thứ tự là GA/HGA
   > Guard > fresh (M15 K150: 863 / 826 / 732 Mbps). Lợi thế của θ học được chỉ rõ ở K ≤ 50.
   Đừng ngoại suy kết luận từ K = 10. Giả thuyết: θ\* được học bằng executor 60 thế hệ nên tối
   ưu cho run ngắn (khớp §4.4: θ\* điều khiển tốc độ hội tụ). Với run 3.000–6.500 thế hệ, θ đó
   không còn tốt nhất. Chưa kiểm chứng.
8. **Sum-rate bỏ rơi khoảng 75–80 % user ở mọi K** (ví dụ M10 K100 fresh chỉ phục vụ khoảng
   18/100). K càng lớn, mục tiêu này càng kém thuyết phục. Nên có thêm bài có sàn tốc độ.
9. **Kỹ thuật:**
   - Trong zsh, `set -- $MK` không tách chuỗi, làm cả 10 tiến trình đầu lỗi ngay khi khởi
     động. Dùng `${MK%%:*}` / `${MK##*:}`.
   - `RESULTS` trỏ vào `python/results/`, không phải `results/` ở thư mục gốc.
   - Chạy song song: đặt `OMP_NUM_THREADS=1`, mỗi (M, K) một tiến trình, có checkpoint
     theo kênh.
10. **Hàm tốc độ được tăng tốc** (`build_rate_model.py`): tính trước các bảng phụ thuộc kênh
   và dùng nhân ma trận. Nhanh hơn 7,4× ở K = 200, lệch bản cũ tối đa 1,4 × 10⁻¹⁴. Thiếu
   bước này, K = 200 mất khoảng 6 giờ mỗi scenario. Bản MATLAB chưa được đồng bộ.

## Lệnh

```bash
cd python
python3 -m metade.scenario.Scenario_Grid <M> <K>          # đợt A: fresh + thư viện + 8.500 calls
python3 -m metade.scenario.Scenario_GridScaled <M> <K>    # đợt B: cần đợt A của cùng (M, K) trước
python3 -m metade.scenario.Scenario_Grid plot             # vẽ lại bảng/hình đợt A
python3 -m metade.scenario.Scenario_GridScaled plot       # vẽ lại bảng/hình đợt B
```
