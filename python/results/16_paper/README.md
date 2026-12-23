# 16_paper — số liệu và hình cho bài GECCO `main6.tex` (Thứ Bảy 28/11/2026; ban đầu làm cho main5, đã xoá)

**Lệnh** (trong `python/`): `python3 -m metade.scenario.Report_Paper`. Script chỉ đọc kết quả đã lưu của §32 (`14_paper_area`), §27 (`10_scenario_users`) và §33 (`15_guard_variants`), không chạy tối ưu mới.

Tên trong bài: **HMT** = guard V1, **Race** = guard V0 (ablation), **Pool** = guard V2 (ablation, chấm cả quần thể cuối 60 θ).

| File | Nội dung |
|---|---|
| `PAPER_RESULTS.md` | Bảng thắng/hoà/thua (Wilcoxon hai phía, **Holm** theo các ô của một kịch bản, chiều theo **A12**), A12 trung vị, so trực tiếp HMT–Pool, bảng từng ô (kênh đích, kênh mới), horizon mismatch, số kênh trượt sàn |
| `paper_stats.json` | Giá trị từng kênh của mọi thuật toán và mọi p, p_Holm, A12 |
| `figs/*.pdf, *.png` | 6 hình: `fig_system` (mô hình hệ thống), `fig_hmt` (sơ đồ HMT; trong bài từ 13/12 dùng bản vẽ tay `figures/fig_hmt.pdf`, đừng chép bản do script vẽ đè lên nó), `fig_mismatch` (Spearman 30 vs 300 thế hệ và nguồn vs đích), `fig_gap_floor45` (so với fresh, S1), `fig_gap_users400` (S2, chưa dùng trong bài), `fig_conv_70_150` (hội tụ 70/150). Bản PDF được chép sang `figures/` ở gốc dự án |

## Nhật ký

- Thứ Bảy 28/11/2026: tạo script và chạy.
  - Số tái lập đúng các số cũ: Spearman −0,67…+0,48 (âm 10/17), race 3,1/20, nguồn–đích ≥ 0,70 ở 15/17, HMT chọn đúng θ tốt nhất ở 12/17, kênh trượt sàn HMT 67/58, GA 126/128, HGA 137/129.
  - **Khi có Holm, số ô thắng giảm** so với bảng không chỉnh (vd. HMT so với GA ở S1: 4/13/0 thay cho 8/9/0), nhưng **HMT vẫn không thua GA/HGA ở ô nào**, ở cả hai kịch bản và cả kênh mới. So với fresh: S1 3/14/0, S2 0/7/1.
  - So trực tiếp HMT với Pool (Holm): S1 kênh đích 0/17/0, kênh mới 1/16/0; S2 0/7/1 và 0/8/0. Hai cách chọn trùng θ ở 8/17 ô S1 và 2/8 ô S2. Vì vậy câu "pool không chọn tốt hơn trên kênh mới" trong main4 là quá tay; main5 viết lại thành "lợi ích không có ý nghĩa thống kê".
  - Hai hình hệ thống và sơ đồ cũ không dùng được: hình ở `metade report/Fig1_SystemModel.png` là setup cũ (10 AP, 20×20 km², ký hiệu khác), còn `5_V1_flowchart.png` viết tiếng Việt. Đã vẽ lại cả hai bằng matplotlib.
- Chủ Nhật 29/11/2026: thêm họ `floor45small` (S1-small: 3/5, 4/5, 5/5, 15/15), tính thành họ Holm riêng. Số của S1 và S2 không đổi (đã diff). HMT so với GA/HGA: 4/0/0 và 4/0/0 trên kênh test; so với fresh 0/3/1 (thua ở 3/5, −2,8 %). Script cũng bỏ qua một họ nếu chưa chạy xong đủ các ô.

**Ghi chú Thứ Bảy 13/12/2026:** `figs/` ở đây là hình do script vẽ (gồm cả hình bài không dùng). Bài main6 chỉ dùng 6 hình trong `figures/` ở gốc dự án: fig_system, fig_sens, fig_mismatch, fig_hmt (bản vẽ tay), fig_floor_base, fig_conv6. fig_sens, fig_floor_base, fig_conv6 do `Report_Paper.py` / `Report_Extra_06_12.py` vẽ.
