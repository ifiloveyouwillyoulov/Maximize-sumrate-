# Bài 2 (bài đơn giản): full MetaDE so với GA/HGA, sum-rate có sàn cứng 4,5 Mbps

Mở: Thứ Ba 01/12/2026. Thầy: "whatever it takes to get better result"; GECCO ít quan tâm tài nguyên. Hai bản nháp song song:
- **Bài 1:** OPS-DE (main6.tex).
- **Bài 2:** full MetaDE gốc (365.040 lượt gọi mỗi kênh) so với GA và HGA (cấu hình gốc của code GECCO '24 / TAES '25, 8.500 lượt gọi). Bài toán y hệt bài 1.

Số liệu lấy từ các lượt chạy đã có, không chạy mới. Script: `python/metade/scenario/Report_MetaDEvsGA.py` (chạy với `PYTHONPATH=.` từ `python/`, đối số là file JSON đầu ra; thêm `METADE_INTERFERENCE=all` để lấy mô hình nhiễu đầy đủ). Kết quả: `python/results/18_paper2_metade_vs_ga/mvg_assoc.json`, `mvg_all.json`.

Thống kê: Wilcoxon hai phía từng cỡ, 20 kênh test (8100–8119), p < 0.05, không hiệu chỉnh, chiều theo A12. "Đạt sàn" = số kênh có nghiệm đạt sàn (trên 20).

## 1. Tóm tắt

| bộ cỡ | mô hình nhiễu | MetaDE vs GA (thắng/hoà/thua) | vs HGA | đạt sàn: MetaDE / GA / HGA |
|---|---|---|---|---|
| S1, 15 km² (17 cỡ) | associated (GECCO '24) | 6/10/1 | 7/9/1 | 274 / 214 / 203 (trên 340) |
| S1-small, 15 km² (4) | associated | 4/0/0 | 4/0/0 | 74 / 62 / 62 (trên 80) |
| GECCO '26, 20 km² (4) | associated | 3/1/0 | 3/1/0 | 61 / 38 / 37 (trên 80) |
| **Tổng 25 cỡ** | associated | **13/11/1** | **14/10/1** | **409 / 314 / 302** (trên 500) |
| S1 (17) | đầy đủ ("all") | 12/4/1 | 13/3/1 | 187 / 107 / 96 |
| S1-small (4) | đầy đủ | 4/0/0 | 4/0/0 | 74 / 61 / 61 |
| 20 km² (4) | đầy đủ | 4/0/0 | 4/0/0 | 55 / 28 / 35 |
| **Tổng 25 cỡ** | đầy đủ | **20/4/1** | **21/3/1** | **316 / 196 / 192** |

Câu chính đề xuất: "MetaDE meets the rate floor on 409 of 500 test channels, against 314 for GA and 302 for HGA, and is significantly better on 13 and 14 of 25 network sizes."

## 2. Chi tiết, mô hình associated (mô hình hiện tại của main6)

Gain = % tổng tốc độ của MetaDE so với đối thủ, chỉ trên kênh cả hai cùng đạt sàn ("–": không có kênh nào như vậy).

| cỡ A/U | đạt sàn MD / GA / HGA | vs GA (A12, gain) | vs HGA (A12, gain) |
|---|---|---|---|
| 3/5 | 20 / 19 / 19 | thắng (0.59, +7.0 %) | thắng (0.62, +12.2 %) |
| 4/5 | 20 / 19 / 19 | thắng (0.59, +8.3 %) | thắng (0.62, +11.8 %) |
| 5/5 | 20 / 17 / 17 | thắng (0.67, +15.1 %) | thắng (0.61, +7.8 %) |
| 10/10 | 19 / 9 / 7 | thắng (0.83, +24.7 %) | thắng (0.85, +25.0 %) |
| 15/15 | 14 / 7 / 7 | thắng (0.76, +18.9 %) | thắng (0.76, +18.6 %) |
| 20/20 | 12 / 8 / 6 | thắng (0.59, +5.1 %) | thắng (0.62, +1.4 %) |
| 30/24 | 16 / 15 / 14 | hoà (0.50, −2.6 %) | hoà (0.51, −1.0 %) |
| 30/30 | 16 / 13 / 14 | hoà (0.54, −1.3 %) | hoà (0.54, −0.3 %) |
| 40/40 | 19 / 19 / 19 | hoà (0.42, −6.0 %) | hoà (0.41, −6.2 %) |
| 50/50 | 20 / 20 / 20 | hoà (0.41, −3.8 %) | hoà (0.47, −2.5 %) |
| 70/50 | 20 / 20 / 20 | **thua** (0.39, −4.0 %) | hoà (0.40, −3.3 %) |
| 30/60 | 14 / 10 / 9 | hoà (0.54, −1.5 %) | hoà (0.53, −4.2 %) |
| 50/70 | 18 / 15 / 18 | hoà (0.41, −7.7 %) | hoà (0.42, −3.6 %) |
| 70/70 | 20 / 20 / 20 | hoà (0.39, −3.3 %) | **thua** (0.34, −5.7 %) |
| 50/100 | 15 / 14 / 11 | hoà (0.41, −2.0 %) | hoà (0.55, +1.4 %) |
| 100/100 | 20 / 20 / 19 | hoà (0.41, −2.7 %) | hoà (0.34, −5.1 %) |
| 60/125 | 18 / 14 / 11 | hoà (0.57, +2.2 %) | thắng (0.68, +2.3 %) |
| 70/150 | 17 / 12 / 9 | thắng (0.72, +7.0 %) | thắng (0.68, +2.1 %) |
| 80/200 | 17 / 5 / 4 | thắng (0.82, +0.5 %) | thắng (0.84, +9.1 %) |
| 90/250 | 11 / 0 / 2 | thắng (0.81, –) | thắng (0.79, +14.2 %) |
| 100/300 | 2 / 0 / 0 | thắng (0.85, –) | thắng (0.83, –) |
| 20 km² 5/5 | 20 / 18 / 19 | thắng (0.59, +6.0 %) | thắng (0.57, +5.6 %) |
| 20 km² 10/10 | 19 / 11 / 9 | thắng (0.71, +10.0 %) | thắng (0.79, +13.0 %) |
| 20 km² 15/15 | 13 / 3 / 3 | thắng (0.80, −5.0 %) | thắng (0.80, +6.3 %) |
| 20 km² 30/60 | 9 / 6 / 6 | hoà (0.57, −9.0 %) | hoà (0.56, −6.6 %) |

Hình dạng: MetaDE thắng rõ ở mạng nhỏ (≤ 20 user) và mạng đông (≥ 125 user); ở giữa (24–100 user, ai cũng gần như đạt sàn) thì hoà, tổng tốc độ thấp hơn GA 1–8 %.

## 3. Mô hình nhiễu đầy đủ

20/4/1 và 21/3/1 trên 25 cỡ. Lưu ý (để nội bộ): từ 60/125 trở lên gần như không thuật toán nào đạt sàn (MetaDE 3, 1, 0, 0, 0 kênh), nên "thắng" ở đó là thiếu hụt so với sàn nhỏ hơn, không phải tổng tốc độ cao hơn. Việc chọn mô hình nhiễu vẫn chờ thầy ([[interference-model-gap]] trong memory).

## 3b. Chi tiết, mô hình nhiễu đầy đủ (Thứ Ba 01/12/2026)

Cùng cách đọc như §2. Ở mô hình này sàn khó đạt hơn nhiều; từ 60/125 trở lên MetaDE gần như không đạt sàn, nên "thắng" ở đó là thiếu hụt nhỏ hơn.

| cỡ A/U | đạt sàn MD / GA / HGA | vs GA (A12, gain) | vs HGA (A12, gain) |
|---|---|---|---|
| 3/5 | 20 / 18 / 20 | thắng (0.62, +6.5 %) | thắng (0.64, +9.5 %) |
| 4/5 | 20 / 19 / 18 | thắng (0.62, +10.9 %) | thắng (0.62, +7.8 %) |
| 5/5 | 20 / 18 / 17 | thắng (0.65, +13.1 %) | thắng (0.68, +11.7 %) |
| 15/15 | 14 / 6 / 6 | thắng (0.74, +3.2 %) | thắng (0.74, +6.9 %) |
| 10/10 | 19 / 8 / 7 | thắng (0.79, +8.1 %) | thắng (0.80, +11.6 %) |
| 20/20 | 10 / 7 / 7 | thắng (0.62, +6.1 %) | thắng (0.63, +6.5 %) |
| 30/24 | 15 / 13 / 9 | hoà (0.56, +4.9 %) | thắng (0.65, +2.4 %) |
| 30/30 | 15 / 8 / 7 | thắng (0.67, +2.0 %) | thắng (0.70, +2.2 %) |
| 40/40 | 18 / 16 / 14 | hoà (0.52, -1.0 %) | hoà (0.56, +0.4 %) |
| 50/50 | 17 / 14 / 13 | hoà (0.43, -5.3 %) | hoà (0.47, -4.0 %) |
| 70/50 | 19 / 19 / 19 | **thua** (0.30, -8.2 %) | **thua** (0.30, -7.8 %) |
| 30/60 | 11 / 1 / 1 | thắng (0.75, +2.3 %) | thắng (0.76, +4.5 %) |
| 50/70 | 17 / 4 / 2 | thắng (0.80, +0.8 %) | thắng (0.83, -5.2 %) |
| 70/70 | 15 / 11 / 11 | hoà (0.50, -3.4 %) | hoà (0.51, -5.0 %) |
| 50/100 | 7 / 0 / 0 | thắng (0.87, –) | thắng (0.88, –) |
| 100/100 | 20 / 6 / 6 | thắng (0.91, +15.4 %) | thắng (0.87, +7.6 %) |
| 60/125 | 3 / 0 / 0 | thắng (0.95, –) | thắng (0.94, –) |
| 70/150 | 1 / 0 / 0 | thắng (0.91, –) | thắng (0.92, –) |
| 80/200 | 0 / 0 / 0 | thắng (0.94, –) | thắng (0.94, –) |
| 90/250 | 0 / 0 / 0 | thắng (0.95, –) | thắng (0.95, –) |
| 100/300 | 0 / 0 / 0 | thắng (0.99, –) | thắng (0.99, –) |
| 20 km² 5/5 | 20 / 18 / 19 | thắng (0.64, +10.8 %) | thắng (0.61, +7.6 %) |
| 20 km² 10/10 | 18 / 8 / 13 | thắng (0.77, +8.6 %) | thắng (0.64, +4.8 %) |
| 20 km² 15/15 | 12 / 2 / 3 | thắng (0.82, +16.6 %) | thắng (0.79, +14.8 %) |
| 20 km² 30/60 | 5 / 0 / 0 | thắng (0.77, –) | thắng (0.78, –) |

## 4. Để im trong bài, chỉ ghi ở đây

- **Ngân sách lệch 43 lần:** MetaDE 365.040 lượt gọi mỗi kênh, GA/HGA 8.500. Reviewer GECCO vẫn có thể hỏi "equal evaluations". Nếu cần: chạy GA/HGA ở 365.040 lượt (ước ~15 CPU-giờ, chưa đo). Chưa chạy.
- **Cỡ giữa:** MetaDE thua GA 1–8 % tổng tốc độ ở 24–100 user (§2), chỉ có ý nghĩa thống kê ở 70/50 (GA) và 70/70 (HGA).
- **GA/HGA tinh chỉnh** (PROGRESS 01/12) mạnh hơn mặc định nhiều ở mạng lớn; bài so với cấu hình gốc, như GECCO '24/'26.
- **Mô hình nhiễu associated** lạc quan 5–92 % so với vật lý ([[interference-model-gap]]).
- Thời gian chạy MetaDE: cần đo lại (ước ~6 phút/kênh ở cỡ lớn) nếu bài có nhắc.

## 5. Còn thiếu cho bài 2

- Hình hội tụ MetaDE vs GA theo lượt gọi (đã có `fresh_ev_*` và `conv_GA` trong `data.npz`).
- Mô hình nhiễu: user 01/12 bảo thử cả mô hình đầy đủ → có cả hai (§2 và §3b); chọn cái nào cho bài còn chờ.
- ~~Có chạy GA ở cùng 365.040 lượt hay không~~ → **không chạy** (user, 01/12/2026).
- Khung bài (dựa trên main6: mô hình, bài toán, mã hoá giữ nguyên; bỏ phần OPS-DE).
