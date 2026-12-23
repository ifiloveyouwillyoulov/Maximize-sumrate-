# 12 — Sàn rate theo chuẩn: 4,5 Mbps (ITU-R M.2410) thay cho 3 Mbps (05/11/2026)

> **ℹ Kiểm tra Thứ Năm 26/11/2026, 20:10.** Đúng cho 400 km², K = 10. Sàn 4,5 Mbps được dùng tiếp ở 15 km²: `../14_paper_area/` (§32) và `../15_guard_variants/floor45/` (§33).

PROGRESS §29. Bài: sum-rate với sàn cứng R_k ≥ r_min cho mọi user, 1 vệ tinh, 10 AP,
10 user. Dùng 20 kênh đích 3100–3119 và 5 kênh nguồn 3000–3004, giống §14/§25.

## Vì sao 4,5 Mbps

| Nguồn | Mức uplink | Quyết định |
|---|---|---|
| **ITU-R M.2410 (IMT-2020), Rural-eMBB:** hiệu suất phổ của user ở phân vị 5% (5th-percentile user spectral efficiency), uplink, mức tối thiểu 0,045 bit/s/Hz | 0,045 × B = 0,045 × 100 MHz = **4,5 Mbps** | **Chọn.** Đúng uplink, đúng vùng nông thôn, đúng khái niệm "user tệ nhất", và tính theo băng thông của chính mô hình |
| FCC 2015, chuẩn broadband 25/3 Mbps | 3 Mbps | Đây là nguồn có thể trích cho mức 3 Mbps cũ. FCC đã nâng chuẩn lên 100/20 Mbps năm 2024 |
| 3GPP TS 22.261, Bảng 7.4.2-1 (truy cập vệ tinh) | Stationary/Vehicular: 25 Mbps; Public safety: 3,5 Mbps; Video surveillance: 3 Mbps | 25 Mbps không khả thi (xem dưới) |
| FCC 2024, chuẩn 100/20 Mbps | 20 Mbps | Không khả thi |

Nguồn:
- ITU IMT-2020 requirements: https://www.itu.int/en/ITU-R/study-groups/rsg5/rwp5d/imt-2020/Documents/S01-1_Requirements%20for%20IMT%202020_Rev.pdf
- ITU-R IMT.2020 C-0026: https://itu.int/dms_pub/itu-r/md/15/imt.2020/c/R15-IMT.2020-C-0026!P2!MSW-E.docx
- ITU-R WP5D C-0129: https://www.itu.int/dms_pub/itu-r/md/19/wp5d/c/R19-WP5D-C-0129!!MSW-E.docx
- 3GPP TS 22.261 §7.4.2: https://www.itecspec.com/3gpp/22.261/s/7.4.2
- FCC 100/20 Mbps: https://www.benton.org/headlines/federal-communications-commission-increases-broadband-speed-benchmark

Lưu ý khi trích dẫn:
- Con số 0,045 lấy qua các tài liệu ITU trích lại M.2410, chưa đọc trực tiếp báo cáo M.2410.
- Trong ITU, mức này áp cho 5% user tệ nhất. Ở đây áp thành sàn cứng cho **mọi** user, tức là
  chặt hơn yêu cầu gốc.

## Hệ thống đạt được tới đâu (vì sao không có 20 Mbps)

- **Tối ưu riêng cho user tệ nhất (max–min):** dùng GA, HGA và PDE, 600 thế hệ, 3 lần chạy.
  Mức tốt nhất tìm được nằm trong 2,7–14,9 Mbps, trung vị 11 Mbps. Đây là **cận dưới**: ở kênh 6,
  fresh MetaDE còn đạt 3,18 Mbps, cao hơn mức 2,72 Mbps mà lần đo tìm được.
- **Không thiếu công suất:** UE được phát 35 dBm (3,16 W), cao hơn mức 23 dBm của điện thoại
  theo 3GPP.
- **Link AP mặt đất gần như vô dụng.** Mô hình dùng sóng mang 20 GHz cho cả link AP, path loss
  UMa, 2 anten mỗi AP, khoảng cách tới AP gần nhất có trung vị 3,4 km. SNR qua AP tốt nhất có
  trung vị −36 dB.
- **Thực chất là một vệ tinh phục vụ 10 user.** Khi duyệt hết 2.048 tập link cho từng user
  phát một mình, cả 200/200 user đều dùng vệ tinh.
  - Phát một mình (không nhiễu), trần của user tệ nhất trên từng kênh là 9–63 Mbps. Có 8/200
    user không tới nổi 20 Mbps.
  - Khi cả 10 user cùng phát, họ nằm gần như cùng một hướng nhìn từ vệ tinh, nên nhiễu lẫn nhau
    và hệ thống bị giới hạn bởi nhiễu. Tăng công suất không giúp được.
- **Cần đối chiếu với bài báo gốc:** link mặt đất dùng 20 GHz là bất thường, vì cell-free
  massive MIMO thường dùng 1,9–3,5 GHz. Hằng số này bê nguyên từ MATLAB gốc. Nếu đó là lỗi,
  mọi thí nghiệm đều đổi.

## Kết quả, 20 kênh

**Pipeline** (`full_pipeline_sumrate_minrate45.json`, nhóm 06), % thua so với fresh:

| Thuật toán | Calls | Thua TB | Trung vị | Kênh thua > 5% | Đạt sàn |
|---|---|---|---|---|---|
| Fresh MetaDE | 365.040 | — | — | — | 100% |
| **Guard k=5** | 8.500 | **3,63%** | 2,23% | 35% | **100%** |
| Guard k=3 | 7.260 | 4,23% | 1,78% | 34% | 100% |
| Blind reuse | 6.020 | 5,16% | 2,30% | 34% | 89% |
| GA / HGA (mặc định) | 8.500 | 10,19 / 10,14% | 7,1 / 8,0% | 65% | 100% |
| GA / HGA (mặc định) | 6.020 | 11,04 / 11,08% | 7,6 / 8,2% | 74 / 79% | 95% |

**Guard so với GA/HGA đã tune** (`convergence_minrate45_summary.json`, nhóm 07). Tune theo
§23: 21 cấu hình, chọn trên 5 kênh nguồn. GA chọn cấu hình 12. **HGA giữ cấu hình mặc định**,
vì không cấu hình nào có hạng trung bình tốt hơn.

| So với | Calls | Guard hơn | Guard thắng/thua | Wilcoxon p |
|---|---|---|---|---|
| GA đã tune | 6.020 | +5,58% | 15/5 | 0,002 |
| **GA đã tune** | **8.500** | **+4,92%** | **14/6** | **0,017** |
| HGA đã tune (= mặc định) | 8.500 | +7,85% | 17/3 | 0,002 |

**Cùng phép đo ở sàn 3 Mbps** (`convergence_minrate_summary.json`, chạy lại 05/11 với
GA/HGA cũng được 8.500 calls):

| So với | Calls | Guard hơn | Guard thắng/thua | Wilcoxon p |
|---|---|---|---|---|
| GA đã tune | 6.020 | +5,72% | 16/4 | 0,008 |
| **GA đã tune** | **8.500** | **+4,97%** | **14/6** | **0,076 (không có ý nghĩa)** |
| HGA đã tune | 8.500 | +7,94% | 15/5 | 0,030 |

## Nhận xét

1. **Ở sàn 4,5 Mbps, Guard hơn mọi GA/HGA có ý nghĩa thống kê, kể cả khi GA/HGA đã tune và
   cùng 8.500 calls.** Đây là kết quả bám chuẩn và đứng vững nhất hiện có.
2. **Đính chính §25:** ở sàn 3 Mbps, khi GA đã tune được cùng 8.500 calls thì Guard chỉ hơn
   +5% với p = 0,076, không có ý nghĩa thống kê. Kết luận "Guard hơn GA đã tune, p ≤ 0,02" của
   §25 có được một phần nhờ chênh lệch budget (6.020 so với 8.500 calls).
3. **Sàn chặt hơn thì Guard xa fresh hơn:** Guard thua fresh 3,6% (trung vị 2,2%) ở sàn 4,5,
   so với 1,6% (trung vị 0,05%) ở sàn 3. Sum-rate trung bình giảm từ khoảng 210 xuống
   khoảng 178 Mbps.
4. **Ở 8.500 calls, mọi thuật toán đều đạt sàn 4,5 trên 20/20 kênh.** Ở 6.020 calls, GA/HGA
   trượt 1 kênh.

## Bài học

1. Sàn rate phải có nguồn trích dẫn **và** được kiểm tra tính khả thi trên chính hệ thống trước
   khi chạy. Các mức "đẹp" như 20–25 Mbps không đạt được ở đây.
2. Phép so "đã tune" và phép so "cùng budget" phải làm cùng lúc. Làm riêng từng phép thì claim
   có thể đứng nhờ chênh budget (bài học từ §25).
3. Phân tích khả thi làm lộ ra một nghi vấn về mô hình (20 GHz cho link AP), cần đối chiếu với
   bài báo gốc.

## Hình (00_slide_figures, phiên bản hình mới)

- `fig_minrate45.png`: cột sum-rate, và user tệ nhất trên từng kênh.
- `fig_minrate45_convergence.png`: hội tụ của Guard so với GA/HGA đã tune.
- `fig_minrate_convergence.png`: hình tương tự ở sàn 3 Mbps.

Hình kiểu cũ do demo vẽ: `07_tuned_ga_hga/convergence_minrate45_{default,tuned}.png`.

## Lệnh (trong `python/`)

```
python3 -m metade.demo.Demo_FullPipeline sumrate_minrate45          # ~9 phút
python3 -m metade.demo.Demo_Convergence_MinRate sumrate_minrate45   # tune + so 6.020/8.500, ~6 phút
python3 -m metade.demo.Demo_SlideFigures minrate45                  # fig_minrate45.png
python3 -m metade.demo.Demo_SlideFigures minrate_convergence        # 2 hình hội tụ có sàn
```
Log nằm trong `logs/`.
