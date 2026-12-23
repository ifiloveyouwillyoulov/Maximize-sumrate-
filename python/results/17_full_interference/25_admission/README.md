# 25_admission — nhận/từ chối user dưới nhiễu đầy đủ (Chủ Nhật 14/12/2026)

Hướng tương lai, mục 2 (PROGRESS §35.4).

**Vì sao làm:** khi mọi user tới mọi trạm thu (`METADE_INTERFERENCE=all`), từ 60/125 trở lên gần như không lời giải nào cho mọi user đạt 4,5 Mbps (§34). Một mạng thật khi đó sẽ chỉ nhận một phần user.

**Bài toán** (`functions/Func_Admission.py`, tên `admission45`):
- User có ít nhất một link bật thì được nhận.
- User không có link nào thì không phát (công suất 0, không gây nhiễu).
- J = 10⁵ × (số user đạt ≥ 4,5 Mbps) + tổng tốc độ của các user đó. Tức là ưu tiên số user đạt sàn trước, rồi mới đến tổng tốc độ.

**Chạy:** `Scenario_Admission_14_12 FAMILY M K`, bảng bằng `Report_Admission_14_12`.
- 6.020 lượt, 20 kênh test, 21 cỡ.
- OPS-DE dùng θ̂ đã chọn cho bài toán sàn dưới nhiễu đầy đủ, **không chọn lại** cho J mới.

**Kết quả** (`ADMISSION.md`):
- OPS-DE (θ cũ) thắng/hoà/thua: DE gốc 19/2/0, GA 18/3/0, HGA 20/1/0, L-SHADE 17/4/0.
- OPS-DE phục vụ nhiều user nhất ở 20/21 cỡ.
- Ở 100/300, tỉ lệ user đạt sàn: OPS-DE 84 %, L-SHADE 69 %, DE 67 %, GA 63 %, HGA 61 %, bật hết 46 %.
- Khoảng cách tăng theo cỡ mạng.

**Giới hạn:**
- Mỗi kênh một lần chạy.
- Chưa chọn θ cho J mới, nên đây là cận dưới của OPS-DE.
- C = 10⁵ là cách gộp thứ tự ưu tiên; chưa thử dạng khác, ví dụ tối đa số user rồi tối đa tổng tốc độ ở hai pha.
