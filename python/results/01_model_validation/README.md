# 01 — Kiểm chứng mô hình rate

| File | Lệnh | Nội dung |
|---|---|---|
| `montecarlo_validation.{npz,png}` | `python3 run_all.py montecarlo` | Closed form so với Monte-Carlo, **kết nối toàn phần**, công suất tối đa, 400 km², seed 3/21/42. |
| `montecarlo_partial.{md,npz}` | `python3 -m metade.demo.Demo_MonteCarloPartial` | **Kết nối từng phần** ngẫu nhiên, công suất ngẫu nhiên, 15 km², 3 cỡ × 3 kênh, dùng hai mô hình nhiễu. |
| `baseline_probe.npz` | `python3 run_all.py probe` | Phép dò P1 (§5). |

## Nhật ký

**Thứ Năm 26/11/2026, kiểm tổng thể:**

- **Chạy lại kết nối toàn phần.** Sai số tổng 0,01 / 0,19 / 0,15 %. Bảng cũ trong PROGRESS §5 ghi 0,04 / 0,16 / 0,15 %, với tổng rate 193,95 / 262,37 / 217,30. Bảng đó được chạy trước các lần sửa mô hình kênh, nên đã cũ. File `montecarlo_validation.*` (bản 27/09) đã bị **ghi đè** bằng lần chạy này.
- **Kết nối từng phần (mới).** Closed form khớp Monte-Carlo **khi một trạm chỉ bị nhiễu bởi các user nối với nó** (lệch tổng ≤ 1,1 %). Đó là mô hình tín hiệu thu của GECCO '24: "all the users transmit signals to its served APs and/or the satellite", với các số hạng can nhiễu α̃α̃′ và αα′.
- **Nếu mọi user đều tới mọi trạm (đúng vật lý):**
  - với kết nối ngẫu nhiên, closed form đánh giá cao tổng rate 4–60 %;
  - với nghiệm HMT/V1 (thử nhanh 10/10, 20/20, 30/30, mỗi cỡ 3 kênh, 800 lần lấy mẫu), đánh giá cao 5–92 %;
  - nghiệm "đạt sàn" thì có 3–8 user dưới 4,5 Mbps ở 8/9 kênh.
- **Chưa quyết** giữ mô hình đã công bố hay đổi mô hình (xem PROGRESS).
- `monte_carlo_rate` có thêm tham số `interference="all"|"associated"`; mặc định "all" giữ nguyên hành vi cũ. Bản MATLAB chưa có tham số này.
