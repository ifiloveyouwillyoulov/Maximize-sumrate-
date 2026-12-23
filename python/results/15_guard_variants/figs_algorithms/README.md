# figs_algorithms — sơ đồ thuật toán (25/11/2026)

Vẽ bằng `python3 -m metade.scenario.Plot_GuardDiagrams` (trong `python/`). Chữ tiếng Việt. Nội dung lấy đúng từ code: `metade/alg/Alg_GA.py`, `Alg_HGA.py`, `Alg_PDE.py`, `Alg_MetaDE_Paper.py`, `metade/scenario/Scenario_GuardVariants.py`. Màu từng thuật toán theo docs/FIGURE_STYLE.md.

| File | Thuật toán | Calls online mỗi kênh |
|---|---|---|
| `1_GA_HGA.png` | GA và HGA (chung một hình; chỉ khác cách chọn cha cho 4 con đột biến) | 8.500 |
| `2_V1.png` | Guard V1: chọn θ trong thư viện 5 θ\* theo điểm 300 thế hệ trên kênh nguồn | 6.020 |
| `3_V2.png` | Guard V2: như V1 nhưng chọn trong khoảng 60 θ (cả quần thể Evolver) | 6.020 |
| `4_V4.png` | Guard V4: 2 θ đầu của V2, giữ θ tốt hơn ở thế hệ 150 | 9.040 |
| `5_V1_flowchart.png` | Lưu đồ chuẩn của V1 (thêm 25/11/2026). Ký hiệu: oval = bắt đầu/kết thúc, hình bình hành = vào/ra, chữ nhật = xử lý, chữ nhật hai vạch = chương trình con, hình thoi = rẽ nhánh. Bên trái là offline (vòng MetaDE trên 5 kênh nguồn, chấm 5 θ\* ở 300 thế hệ, chọn θ_V1 theo thứ hạng trung bình); bên phải là online (vòng DE: đột biến, lai ghép, chọn lọc 1–1, i < 20, g < 300). | 6.020 |

Mô tả bằng chữ và mã giả: `../ALGORITHMS.md`.

Lần vẽ đầu bị ba lỗi, đã sửa:
- font Times không có các ký hiệu ①②③, ∈, ⌈⌉ nên chúng hiện thành ô vuông; đã thay bằng chữ;
- một số dòng chữ tràn ra ngoài khung;
- mũi tên đè lên chữ ở đáy khung.

Bản sửa cho chiều cao khung tự tính theo số dòng.

Lưu đồ V1, lần vẽ đầu có các lỗi đã sửa:
- font thiếu ký hiệu ∈ và θ̂, đã đổi thành chữ "thuộc" và tên θ_V1;
- mũi tên nét đứt nối offline sang online cắt ngang các vòng lặp, đã bỏ;
- đường vòng "g ← g + 1" chạy đè lên ô "x_i ← u_i", đã cho đi làn ngoài;
- nhãn "có" bị khung che.
- (user nhắc, 25/11/2026) thêm mũi tên nối hai khối: θ_V1 từ ô "Ra" của offline đi theo khe giữa hai khối vào ô "Vào" của online. Lần sửa đầu không có tác dụng vì chuỗi cần thay trong code không khớp (lỗi escape "\n"); đã sửa lại.
