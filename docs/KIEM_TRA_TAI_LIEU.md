# Kiểm tra độ cập nhật của các file markdown

> **Thứ Bảy 13/12/2026:** bảng dưới chụp ngày 26–28/11 và chưa được kiểm lại. Trạng thái mới nhất: PROGRESS.md (các mục đến 13/12) và `PAPER_ONLY.md` §17.

**Lần kiểm tra:** Thứ Năm 26/11/2026, 20:10 (user yêu cầu). Mốc so sánh: trạng thái mới nhất là PROGRESS §33. Từ Thứ Năm 26/11/2026, phương án chính là guard **V1**; V2/V4 đã lưu trữ. Kết luận §32 và §33 chờ user duyệt; kết luận §31 đã duyệt Thứ Năm 19/11/2026.

**Cách đọc:**
- "Ngày sửa cuối" lấy theo thời điểm file được ghi lần cuối trên đĩa.
- ✅ = cập nhật.
- 🟡 = đúng cho thời điểm viết, chỉ thiếu trỏ tới kết quả mới.
- 🔴 = có nội dung đã cũ hoặc sai so với kết quả mới.

**Phạm vi:** 138 file `.md`. Bỏ qua 108 file do script tự sinh: các `table.md`, `OVERVIEW*.md`, `VARIANTS_OVERVIEW.md`, `HOLDOUT_OVERVIEW.md`, `FLOOR_FEASIBILITY.md`, `USER_RATES_V1.md` trong `python/results/`. Mỗi file là ảnh chụp của đúng một lần chạy, nên luôn khớp với dữ liệu của nó.

**Quy tắc xử lý:**
- Mọi file 🔴/🟡 được gắn một dòng ghi chú có ngày giờ ở đầu file.
- **Phần chữ cũ chưa được viết lại**, vì cách kể mới (V1) còn chờ duyệt kết luận §33.
- Riêng các chỗ sửa cơ học (ngày, tiêu đề, đường dẫn, mục lục) thì đã sửa luôn, xem cột "Đã làm".

## Tài liệu viết tay

| File | Ngày sửa cuối | Trạng thái | Cũ ở đâu | Đã làm (Thứ Năm 26/11/2026) |
|---|---|---|---|---|
| `PROGRESS.md` | Thứ Năm 26/11/2026 | 🔴→✅ một phần | Dòng "Cập nhật" ở đầu ghi 22/11. Tiêu đề §33 ghi "chưa làm". §8 "Việc còn mở" là danh sách từ tháng 9 (nhiều mục đã xong). §10 "Bản đồ thư mục" chỉ có `results/` 00–09, thiếu `metade/scenario/` và phần lớn `docs/`. | Sửa dòng cập nhật và tiêu đề §33. Thêm ghi chú trạng thái vào §8. Vẽ lại sơ đồ thư mục §10. |
| `README.md` (gốc) | Thứ Năm 26/11/2026 | 🔴→✅ một phần | Hai khung "đọc trước" trỏ tới `RUN_FOR_SLIDES.md` (04/10) và `RUI_RO_CAN_SUA.md` (08/11). Cây thư mục ghi "grouped 00–09". Lệnh §33 nằm lẫn dưới tiêu đề §32. Câu "identical in behaviour" chỉ còn đúng tới khoảng §14 (MATLAB không có code §27–§33). | Thêm ghi chú trạng thái ở đầu. Sửa cây thư mục. Tách lệnh §33 ra tiêu đề riêng. Ghi rõ MATLAB dừng ở đâu. |
| `docs/RUI_RO_CAN_SUA.md` | Chủ Nhật 08/11/2026 | 🔴 | Không có cột trạng thái. R1: câu "kết luận không phụ thuộc mô hình kênh" bị §31 kết luận 4 (đã duyệt 19/11) xác định là **sai**, chưa sửa. R2 đã có dữ liệu trả lời (§31, §32: K tới 300). R5, R8: §33 thay vòng đua bằng chọn θ offline (V1); R5 mới so với GA/HGA mặc định, chưa so GA tune. R7 (một seed mỗi kênh) vẫn mở. | Gắn ghi chú trạng thái từng rủi ro ở đầu file. |
| `docs/SO_SANH_MO_HINH.md` | Chủ Nhật 08/11/2026 | 🔴 | §2b cùng lỗi với R1 (§31 kết luận 4). Diện tích 400 km² so với 15 km² của các bài (đã chạy ở §32). | Gắn ghi chú. |
| `docs/CAU_TRUC_BAI_GECCO.md` | Chủ Nhật 22/11/2026 | 🔴 | Mục 6 "Proposed" mô tả cơ chế race của guard cũ; V1 không còn race. Ghi R5 là điểm yếu nhất. | Gắn ghi chú. |
| `docs/BANG_CHI_PHI.md` | Thứ Hai 26/10/2026 | 🔴 | Bảng chi phí của guard cũ: k = 5, 8.500 calls, tỉ số 42,95. V1: 6.020 calls online (tỉ số 60,6), offline 1.975.700 calls cho mỗi (M, K). | Gắn ghi chú. |
| `docs/CONG_THUC_SLIDE.md` | Thứ Tư 21/10/2026 | 🔴 một mục | Công thức hệ thống vẫn đúng (đã đối chiếu code). Riêng §2.5 dùng chi phí guard cũ (N_guard = 8.500, tỉ số 42,9). | Gắn ghi chú. |
| `docs/FIGURES_TO_BUILD.md` | Thứ Tư 18/11/2026 (nội dung ghi "trạng thái 12/10/2026") | 🔴 | Kế hoạch hình A/B/C cho guard k = 5, đã dựng ở §17. Hình mới của V1 nằm ở `python/results/15_guard_variants/`. | Gắn ghi chú. |
| `docs/PAPER_DRAFT_EN.md` | Chủ Nhật 27/09/2026 (bản nháp tháng 7) | 🔴 lịch sử | Bản nháp trước khi dựng lại. Mạch Landscape Learning, K = 10, chưa có guard. | Gắn ghi chú: chỉ để tham khảo lịch sử. |
| `docs/PROJECT_SUMMARY_FOR_REPORT.md` | Chủ Nhật 27/09/2026 (ghi "June 2026") | 🔴 lịch sử | Như trên. Công thức đã được `CONG_THUC_SLIDE.md` thay thế. | Gắn ghi chú. |
| `matlab/README_matlab.md` | Chủ Nhật 27/09/2026 | 🟡 | Đúng cho cây MATLAB. Thiếu một câu nói rằng mọi kịch bản từ khoảng §12 (kể cả §27–§33, guard V0–V6) chỉ có bản Python. | Gắn ghi chú. |
| `docs/PAPER_V1_METHOD.md` | Thứ Năm 26/11/2026 | ✅ mới | Mô tả thuật toán V1 (tên tạm HMT) để viết paper; kết quả số trong đó chờ duyệt. | Tạo mới. |
| `main4.tex` (gốc repo) | Thứ Năm 26/11/2026 | 🗑 đã xoá 28/11/2026 | Bài GECCO, mục 1–4 theo V1/HMT; mục 5–6 chờ. `main3.tex` (V0) giữ để đối chiếu, coi là cũ. | Tạo mới. |
| `main5.tex` (gốc repo) | Thứ Bảy 28/11/2026 | 🗑 đã xoá 28/11/2026 (Introduction chép vào main6 dạng comment) | Bài GECCO đầy đủ mục 1–6, có hình (`figures/`) và kết quả Holm/A12 (`python/results/16_paper/`). main4 = chỉ mục 1–4. | Tạo mới. |
| `main6.tex` + `PAPER_ONLY.md` (gốc repo) | Thứ Bảy 28/11/2026 | ✅ mới nhất | Bài viết lại theo góp ý của thầy (PAPER_ONLY.md); Introduction hoãn. | Tạo mới. |
| `docs/RELATED_WORK_2025_2026.md` | Thứ Bảy 07/11/2026 | ✅ | Phần tra cứu tài liệu vẫn đúng. Chỉ nhắc "guarded transfer" chung chung. | Không sửa. |
| `docs/FIGURE_STYLE.md` | Thứ Ba 24/11/2026 | ✅ | Đã có kiểu nét V1/V2/V4. | Không sửa. |
| `papers/README.md` | Thứ Tư 18/11/2026 | ✅ | Mục lục bài báo. | Không sửa. |

## Đã xoá (user yêu cầu Thứ Năm 26/11/2026: "file nào cổ quá, không có thông tin hữu ích thì xoá")

| File | Ngày sửa cuối | Vì sao xoá | Xoá thế nào |
|---|---|---|---|
| `docs/RUN_FOR_SLIDES.md` | Chủ Nhật 08/11/2026 (nội dung: trạng thái 04/10/2026) | Checklist cho deck v9 với guard cũ (kịch bản 400 km², K = 10). Mọi kết quả trong đó đã ghi ở PROGRESS §16–§25, deck v9 không còn dùng. | Chuyển vào Thùng rác macOS, tên `RUN_FOR_SLIDES_xoa_26-11-2026.md` (khôi phục được). Đã sửa các chỗ trỏ tới nó: README gốc, `python/run_all.py`, PROGRESS §15. |

**Các file cũ được giữ lại**, vì vẫn còn phần dùng được:
- `PAPER_DRAFT_EN.md`, `PROJECT_SUMMARY_FOR_REPORT.md`: 4 lỗi công thức đã sửa tại chỗ (PROGRESS §6). Còn văn bản tiếng Anh về mô hình hệ thống và hằng số công suất, dùng lại được khi viết luận văn.
- `FIGURES_TO_BUILD.md`: đặc tả và "số để đối chiếu" của hình A/B/C, mà `Demo_SlideFigures.py` đang trỏ tới. Có danh sách hình còn thiếu (08/11).
- `BANG_CHI_PHI.md`, `CONG_THUC_SLIDE.md`: mô hình chi phí và cận vẫn đúng; chỉ cần thay số của guard cũ bằng số của V1.
- `RUI_RO_CAN_SUA.md`, `SO_SANH_MO_HINH.md`, `CAU_TRUC_BAI_GECCO.md`: phần lớn nội dung còn hiệu lực, chỉ vài mục cần sửa.

## README của thư mục kết quả (`python/results/`)

| File | Ngày sửa cuối | Trạng thái | Ghi chú | Đã làm |
|---|---|---|---|---|
| `README.md` (mục lục) | Thứ Năm 26/11/2026 | ✅ | | — |
| `10_scenario_users/README.md` | Thứ Tư 04/11/2026 | 🟡 | Đúng cho §27. Chưa trỏ tới lần chạy lại guard V0–V6 trên chính lưới này (`15_guard_variants/users400_sumrate/`). | Thêm dòng trỏ. |
| `11_diagnose_metade/README.md` | Thứ Tư 04/11/2026 | 🟡 | Chẩn đoán θ-horizon. Cách sửa đã thử ở §33 (V1 chấm θ ở 300 thế hệ). | Thêm dòng trỏ. |
| `12_floor_itu/README.md` | Thứ Năm 05/11/2026 | 🟡 | Sàn 4,5 Mbps ở 400 km², K = 10. Sàn này được dùng lại ở 15 km² (§32, §33). | Thêm dòng trỏ. |
| `13_paper_scale/README.md` | Thứ Năm 19/11/2026 | 🟡 | Kết luận §31 đã duyệt. Diện tích 400 km², được §32 (15 km²) thay thế. | Thêm dòng trỏ. |
| `14_paper_area/README.md` | Chủ Nhật 22/11/2026 | 🔴 nhẹ | Dòng cuối ghi kế hoạch §33 như việc sắp làm. Đã làm xong ở `15_guard_variants/`. | Thêm dòng trỏ. |
| `15_guard_variants/README.md` | Thứ Năm 26/11/2026 | ✅ | | — |
| `15_guard_variants/ALGORITHMS.md` | Thứ Ba 24/11/2026 | 🟡 | Thiếu lưu đồ V1 (`5_V1_flowchart.png`, thêm 25/11) và quyết định tập trung V1 (26/11). | Thêm hai dòng. |
| `15_guard_variants/NUMERICAL_RESULTS.md` | Thứ Tư 25/11/2026 | 🟡 | Dòng đầu ghi "24/11/2026" nhưng Bảng 4 được thêm 25/11. | Sửa chữ trong script sinh bảng, tạo lại (số không đổi). |
| `15_guard_variants/V2_V4_ARCHIVE.md` | Thứ Năm 26/11/2026 | ✅ | | — |
| `15_guard_variants/figs_algorithms/README.md` | Thứ Tư 25/11/2026 | ✅ | Có lưu đồ V1. | — |
| `15_guard_variants/*/figs_convergence/README.md` | Thứ Ba 24/11/2026 | 🟡 | Không nhắc bản hình 3 thuật toán bên cạnh (`figs_convergence_3arms/`, 25/11). | Thêm dòng trỏ. |
| `15_guard_variants/*/figs_convergence_3arms/README.md` | Thứ Tư 25/11/2026 | ✅ | | — |
| `14_paper_area/floor45/figs_compare/README.md` | Chủ Nhật 22/11/2026 | ✅ | Hình §32 (guard cũ), đúng cho thời điểm đó. | — |

## Việc còn lại (chờ user)

1. Viết lại phần chữ của các file 🔴 trong `docs/` theo V1. Nên làm sau khi user duyệt kết luận §33.
2. Sửa R1 trong `RUI_RO_CAN_SUA.md` và §2b trong `SO_SANH_MO_HINH.md`. Kết luận §31 đã duyệt (19/11), nên phần này sửa được ngay nếu user đồng ý.
