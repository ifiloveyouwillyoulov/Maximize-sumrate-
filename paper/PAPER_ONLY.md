# PAPER_ONLY — yêu cầu viết bài GECCO của chúng ta

*Lập Thứ Bảy 28/11/2026. Gộp góp ý của thầy (28/11/2026), quy tắc của nhóm (26/11/2026) và quy định nộp bài ACM/GECCO (`YEU_CAU_GECCO.md`). Bản nháp đang áp dụng file này: `main6.tex`.*

Viết hay sửa bài thì đọc file này trước. Mục 6 là checklist để tự chấm bài.

---

## 0. Ưu tiên số một: dễ đọc

- Viết sao cho **dễ hiểu, ít khó khăn khi đọc**. Người đọc là dân tiến hoá/tối ưu, **không chuyên viễn thông**. Đọc xong phần phát biểu bài toán, họ phải biết ngay ta giải bài gì.
- Câu ngắn. Mỗi đoạn một ý. Thuật ngữ chuyên ngành chỉ dùng khi bắt buộc và phải giải thích ngay lần đầu.
- Công thức mô hình hoá chỉ để **phục vụ việc phát biểu bài toán**, không để khoe mô hình.
- **Độ trùng ≤ 15 %** với các bài GECCO tham chiếu (GECCO '24 `chien2024gecco`, GECCO '26 `thu2026gecco`): diễn đạt lại bằng lời của mình và dùng ký hiệu khác.
- **Ngắn gọn.** Tối đa 8 trang, không tính tài liệu tham khảo, và phải chừa chỗ cho hình.

## 1. Tên bài

- Rõ ràng, dễ hiểu, toát lên **giải bài toán nào bằng phương pháp nào**.
- Mẫu: *"⟨Bài toán⟩ … by/with ⟨Phương pháp⟩"*.
- Bản đang dùng (main6): *Joint User Association and Power Control in Satellite–Terrestrial Cell-Free Massive MIMO by Differential Evolution with Horizon-Matched Configuration Transfer*.

## 2. Cấu trúc (cố định)

Sau Abstract có đúng sáu mục:

1. **Introduction:** *chưa viết* (thầy dặn ngày 28/11/2026). Tạm để khung.
2. **Related works:** phải **bám cực sát vào tiêu đề**.
   - Mỗi đoạn ứng với **một thành phần của tiêu đề**: (i) bài toán liên kết user và điều khiển công suất trên mạng cell-free vệ tinh–mặt đất; (ii) giải thuật tiến hoá/DE cho bài toán đó; (iii) cấu hình DE và chuyển giao cấu hình.
   - Mỗi đoạn phải **giải thích vì sao ta dùng** cái đó (mô hình nào, thuật toán nào, ý tưởng nào), không chỉ liệt kê.
3. **Preliminaries and Problem Formulation:** đúng hai phần:
   - **3.1 Kiến trúc mạng và kênh truyền.** Dùng **ít biến nhất có thể**: chỉ đưa biến nào thật sự cần cho bài toán; phần còn lại mô tả bằng lời và trích dẫn.
   - **3.2 Optimization and Problem Formulation.** Mô tả bài toán **bằng lời và bằng toán**: biến quyết định, hàm mục tiêu, ràng buộc, điểm số khi không khả thi, tính chất của bài toán.
4. **Proposed method:**
   - **Cách biểu diễn lời giải** (thuật toán quần thể): vector nhị phân, số thực hay hỗn hợp; giải mã thế nào.
   - **Cách tính hàm mục tiêu**, từng bước.
   - **Phương pháp và vì sao nó giải được bài toán**, có bằng chứng.
   - **Hình vẽ / lược đồ thuật toán** và **mã giả**.
   - Đã đưa thuật toán thì phải có **công thức toán học**: độ phức tạp **O lớn**, số lần gọi hàm, tính chất hội tụ nếu có. Chỉ khẳng định điều chứng minh được.
5. **Experimental:** phải trả lời được:
   - cài đặt bằng **ngôn ngữ** gì, thư viện gì, trên **máy tính cấu hình** ra sao;
   - trên máy đó **xây dựng dữ liệu thực nghiệm** nào, và sinh ra thế nào;
   - **bộ dữ liệu phải ôm trọn** dữ liệu của các bài ta so sánh (họ thử cỡ mạng nào, diện tích nào thì ta phải có) **và lớn hơn**;
   - **đánh giá thực nghiệm** khẳng định tính hiệu quả: thống kê đúng chuẩn và trả lời từng câu hỏi nghiên cứu.
6. **Conclusion:** kết luận ngắn, kèm giới hạn của nghiên cứu.

## 3. Quy tắc nội dung riêng của bài này

- Mô tả **V1 = HMT**. V0 (race) chỉ xuất hiện như ablation "Race". V2 là ablation "Pool". V4 trở đi không đưa vào bài.
- **Số liệu chỉ lấy từ `python/results/16_paper/PAPER_RESULTS.md`** (Wilcoxon hai phía, Holm, A12). **Không** dùng số chưa hiệu chỉnh của `NUMERICAL_RESULTS.md`.
- **Không nói quá:**
  - HMT "không thua" GA/HGA, không phải "luôn thắng";
  - Pool và HMT "không khác biệt có ý nghĩa";
  - "đảm bảo sàn" chỉ đúng **trong mô hình can nhiễu đã nêu**.
- **Mô hình can nhiễu:** hiện giữ mô hình của GECCO '24 / TCOM '26 (trạm chỉ nghe user nó phục vụ). Phải nêu rõ giả định ở §3 và trong Limitations. Thầy chưa xác nhận.
- **GA/HGA để mặc định, chưa tune.** Phải nói rõ trong bài.
- **Không đổi:** toán tử GA, cá thể toàn-1, khoảng θ. **Được đổi:** cách chọn θ, cách dựng thư viện, tầm (horizon) của Evolver.
- **Trích dẫn chỉ dùng khoá có trong `refs.bib`** (bản 28/11/2026, 22 mục; đã bỏ `chien2023ride`).

## 4. Quy định ACM/GECCO (tóm tắt từ `YEU_CAU_GECCO.md`)

- `\documentclass[dvipsnames,format=sigconf,anonymous=true,review=true]{acmart}`.
- Không chỉnh geometry, vspace, font hay page style.
- Không `\newcommand`, không `\renewcommand`.
- **Không nạp lại** amsmath, booktabs, graphicx, caption… (acmart đã nạp sẵn). Gói thuật toán chỉ dùng `algorithm` + `algorithmic`.
- Mọi float có `\Description`. Chú thích bảng đặt **trên** bảng, chú thích hình đặt **dưới** hình.
- Bản phản biện có `\setcopyright{none}` và `\settopmatter{printacmref=false}`. Khối CCS phải sinh bằng công cụ của ACM.
- Hình in đen trắng vẫn đọc được: theo `docs/FIGURE_STYLE.md` (mỗi thuật toán một màu và một ký hiệu cố định).

## 5. Bộ dữ liệu: phải ôm trọn các bài so sánh

| Bài | Cỡ mạng đã thử (AP/user) | Diện tích | Ta có? |
|---|---|---|---|
| GECCO '24 (GA gốc) | 30/24, 50/70 | 400 km² (trong code) | ✅ 30/24, 50/70 ở S1; S2 dùng 400 km² |
| TAES '25 (GA, HGA) | tới 50/70 | 15 km² | ✅ |
| TCOM '26 (IDE) | 70/50 | 15 km² | ✅ |
| GECCO '26 (QPSO-DE) | N = K = 5, 10, 15; tới 30/60 | 20 km² | ⚠️ có 10/10 và 30/60; **thiếu 5/5, 15/15 và 20 km²** |
| **Ta (S1 + S2)** | 10/10 … **100/300** (25 cỡ) | 15 km² và 400 km² | lớn nhất gấp **4,3 lần** số user của bài lớn nhất (70) |

**Việc nên làm để "ôm trọn" hoàn toàn:** chạy thêm 5/5 và 15/15 ở 15 km², và một cỡ ở 20 km². Các cỡ này nhỏ: mỗi cỡ mất khoảng 1 giờ máy cho cả §32 + §33 + kiểm tra kênh mới.

## 6. Checklist tự chấm (trạng thái của `main6.tex`, 28/11/2026)

| # | Yêu cầu | main6 |
|---|---|---|
| 1 | Tên nói rõ bài toán + phương pháp | ✅ |
| 2 | Introduction | ⏸ hoãn theo yêu cầu (có khung) |
| 3 | Related works bám tiêu đề, giải thích vì sao dùng | ✅ 3 đoạn = 3 thành phần của tên |
| 4 | §3.1 mạng và kênh với ít biến nhất | ✅ chỉ còn hằng số α, β, κ, ω, ν cho mỗi instance |
| 5 | §3.2 bài toán bằng lời + toán, có tính chất | ✅ |
| 6 | Biểu diễn lời giải | ✅ §4.1 |
| 7 | Cách tính hàm mục tiêu | ✅ §4.1 + Algorithm 1 |
| 8 | Hình / lược đồ thuật toán | ✅ Hình 2 |
| 9 | Mã giả | ✅ Algorithm 1 (đánh giá J), Algorithm 2 (HMT) |
| 10 | O lớn, số lần gọi hàm, tính chất hội tụ | ✅ §4.5: O(U²A) mỗi lần đánh giá; tiền xử lý O(UN³ + U²N²); online O(nGU²A); best-so-far đơn điệu |
| 11 | Vì sao phương pháp giải được | ✅ §4.3 horizon mismatch + Hình 3 |
| 12 | Ngôn ngữ, máy tính | ✅ Python 3.13.7, NumPy 2.3.3, SciPy 1.16.2; MacBook Pro M1, 8 nhân, 16 GB, macOS 26.1 |
| 13 | Dữ liệu thực nghiệm sinh thế nào | ✅ §5.2 |
| 14 | Ôm trọn dữ liệu bài so sánh + lớn hơn | ⚠️ Bảng 3; thiếu 5/5, 15/15, 20 km² của GECCO '26 |
| 15 | Đánh giá có thống kê | ✅ Wilcoxon + Holm + A12, câu hỏi RQ1–RQ3 |
| 16 | Dễ đọc | cần thầy/bạn đọc thử |
| 17 | ≤ 8 trang | ❓ chưa biên dịch (cần Overleaf) |
| 18 | ≤ 15 % trùng GECCO '24/'26 | ❓ cần chạy kiểm tra trùng lặp |
| 19 | Quy định ACM | ✅ trừ khối CCS (bản giữ chỗ) |

## 7. Góp ý gốc của thầy (nguyên văn, 28/11/2026)

> tên bài báo là phải rõ dễ hiểu, toát lên được phương pháp mình làm (giải bài toán nào bằng phương pháp nào?)
> tập trung vào mô ta bài toán NHƯ THẾ NÀO (bằng lời và toán học)
> Phải trình bày được phương pháp mà chúng ta dùng, và vì sao nó có thể giải quyết được bài toán
> trong nghiên cứu liên quan, giải thích vì sao ta lại dùng nó, related work phải bám cực sát vào tiêu đề
> Phần phát biểu bài toán và problem formulation
> - Phần 1 là liên quan đến kiến trúc mạng và kênh truyền (dùng ít biến nhất có thể, cái gì cần thiết lắm mới cần)
> - Phần 2 là Optimization and Problem Formulation
> Trình bày phương pháp: nếu trình bày thuật toán dựa trên quần thể -> cách trình bày lời giải (nhị phân, số thực, vector,…)
> Mô tả cách tính các hàm mục tiêu
> Phải vẽ hình ảnh, lược đồ thuật toán
> Phải mô tả cả bằng mã giả
> (nếu đưa ra thuật toán, chứng minh được hội tụ hoặc gì gì đó thì phải đưa ra công thức toán học, tính O lớn)
> Phần thực nghiệm phải trả lời câu hỏi là ta định cài đặt thuạt toán thiết kế ở phần 4 bằng ngôn ngữ gì, máy tính (cấu hình) ra sao?
> trên máy tính đó xây dựng dữ liệu thực nghiệm nào?
> Khẳng định tính hiệu quả của nó, khi thiết lập thực nghiệm, nó phải ôm trọn được toàn bộ cái tập dữ liệu mà ta đang so sánh (tác giả so sánh với dữ liệu gì, ta phải làm ôm nó, và phải to hơn)
> trong phần đó thì có đánh giá thực nghiệm
> VIẾT SAO CHO DỄ HIỂU, ÍT KHÓ KHĂN ĐỂ ĐỌC
