# 27_dynamic — kênh thay đổi theo thời gian (Thứ Hai 14/12/2026)

Hướng tương lai mục 5. Chi tiết và kết luận: PROGRESS §35.6.

- Code: `metade/scenario/Scenario_Dynamic_14_12.py` (cold-300, warm-100, warm-300, reuse, GA-300), `metade/scenario/Scenario_DynamicMix_14_12.py` (cold-100, mix-100 = 2 lời giải cũ tốt nhất + 18 ngẫu nhiên).
- Lệnh: `cd python && OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_Dynamic_14_12 FAMILY M K` (tương tự cho `Scenario_DynamicMix_14_12`).
- Kịch bản: 10 khung × 30 s, vệ tinh 7,6 km/s (vị trí main6 ở giữa lượt bay), user 0–15 m/s, 5 quỹ đạo (kênh 8100–8104), θ̂ của main6.
- File: `<family>/S1_M*_K*.npz` và `S1_M*_K*_mix.npz`; mỗi khoá là một phương pháp, mảng (5 quỹ đạo × 10 khung) điểm cuối.
- Kết quả: khởi động ấm thuần và dùng lại lời giải cũ đều TỆ hơn chạy lại từ đầu ở mọi cỡ (lời giải cũ trượt sàn sau 30 s; quần thể cũ đã hội tụ). Cách trộn hơn chạy lại từ đầu cùng 100 thế hệ ở cả 5 cỡ, nhưng kém chạy đủ 300 thế hệ từ 50/50 trở lên.
