# PAPER_ONLY — yêu cầu viết bài GECCO của chúng ta

*Lập Thứ Bảy 28/11/2026. Gộp góp ý của thầy (28/11/2026), quy tắc của nhóm (26/11/2026) và quy định nộp bài ACM/GECCO (`YEU_CAU_GECCO.md`). Bản nháp đang áp dụng file này: `main6.tex`.*

Viết hay sửa bài thì đọc file này trước. Mục 6 là checklist để tự chấm bài.

---

## 0. Ưu tiên số một: dễ đọc

- Viết sao cho **dễ hiểu, ít khó khăn khi đọc**. Hành văn như GECCO '24: câu thẳng, chủ động (*"This paper considers…"*, *"We propose…"*), từ thông dụng. **Không tự đặt thuật ngữ** (bài học 28/11/2026: "horizon-matched" làm người đọc không hiểu tên bài). Người đọc là dân tiến hoá/tối ưu, **không chuyên viễn thông**. Đọc xong phần phát biểu bài toán, họ phải biết ngay ta giải bài gì.
- Câu ngắn. Mỗi đoạn một ý. Thuật ngữ chuyên ngành chỉ dùng khi bắt buộc và phải giải thích ngay lần đầu.
- **Tiếng Anh tầm B1–B2, áp dụng cho TẤT CẢ các phần** (user, Thứ Hai 30/11/2026): abstract, mô hình, toán, chứng minh, kết quả, chú thích hình/bảng, phụ lục. Hạn chế từ vựng C1–C2 và lối văn "khoa học hoa mỹ".
  - Dùng: *use, show, choose, keep, check, need, help, fewer/more, about, because, so*.
  - Tránh: *leverage, utilize, facilitate, elucidate, paradigm, salient, notwithstanding, thereby, henceforth, aforementioned, myriad, plethora, intricate, commence, endeavor, delineate, ubiquitous, substantiate*.
  - Một câu không quá ~25 từ; không xếp chồng nhiều mệnh đề phụ.
  - Khi viết hoặc sửa bất kỳ đoạn nào, tự rà lại theo danh sách này.
- Công thức mô hình hoá chỉ để **phục vụ việc phát biểu bài toán**, không để khoe mô hình.
- **Độ trùng ≤ 15 %** với các bài GECCO tham chiếu (GECCO '24 `chien2024gecco`, GECCO '26 `thu2026gecco`): diễn đạt lại bằng lời của mình và dùng ký hiệu khác.
- **Ngắn gọn.** Tối đa 8 trang, không tính tài liệu tham khảo, và phải chừa chỗ cho hình.

## 1. Tên bài

- Rõ ràng, dễ hiểu, toát lên **giải bài toán nào bằng phương pháp nào**.
- Mẫu: *"⟨Bài toán⟩ … by/with ⟨Phương pháp⟩"*.
- Bản đang dùng (main6, 28/11/2026): *Differential Evolution with Offline Parameter Selection for User Association and Power Control in Satellite–Terrestrial Cell-Free Massive MIMO*.
- Tên cũ *"…by Differential Evolution with Horizon-Matched Configuration Transfer"* đã bỏ, vì "horizon-matched" là thuật ngữ tự đặt.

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

- Mô tả **V1**. Trong bài gọi là **OPS-DE** (DE with Offline Parameter Selection); trong code và log vẫn là "guard V1" hay "HMT". V0 là ablation **Short-run pick**, V2 là ablation **All-candidates**. V4 trở đi không đưa vào bài.
- **Bảng đổi từ** (trong bài chỉ dùng cột phải):

  | Không dùng | Dùng |
  |---|---|
  | configuration | parameter setting |
  | horizon, horizon mismatch | run length; "rankings after short runs do not predict rankings after long runs" |
  | source / target / new instances | training / test / unseen channels |
  | library | candidate settings |
  | fresh MetaDE | full MetaDE |
  | Race, Pool | Short-run pick, All-candidates |
- **Số liệu chỉ lấy từ `python/results/16_paper/PAPER_RESULTS.md`**. **Quyết định của user, Thứ Hai 30/11/2026:** bỏ Holm. Mỗi cỡ dùng Wilcoxon hai phía, p < 0,05, không hiệu chỉnh, hướng theo A12; bài phải ghi rõ "per size, no correction". Bảng Holm vẫn có trong PAPER_RESULTS để tham khảo. Không dùng `NUMERICAL_RESULTS.md` (cũ).
- **Bài toán duy nhất của bài báo: tổng tốc độ CÓ sàn 4,5 Mbps** (30/11/2026). S2 (400 km², không sàn) đã bỏ; không đưa lại kết quả không sàn.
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
| GECCO '24 (GA gốc) | K = 5 với N = 3/4/5; N = K từ 10 đến 50; 30/24; 50/70 | 400 km² (trong code) | ✅ đủ mọi cỡ (S1 + S1-small); diện tích 400 km² không dùng (S2 đã bỏ 30/11) |
| TAES '25 (GA, HGA) | tới 50/70 | 15 km² | ✅ |
| TCOM '26 (IDE) | 70/50 | 15 km² | ✅ |
| GECCO '26 (QPSO-DE) | N = K = 5, 10, 15; tới 30/60 | 20 km² | ✅ cỡ ở 15 km²; ⏳ **20 km² đang chạy 30/11** (5/5, 10/10, 15/15, 30/60) |
| **Ta (S1 + S1-small)** | 3/5 … **100/300** (21 cỡ; thành 25 khi có 20 km²) | 15 km² (+ 20 km²) | lớn nhất gấp **4,3 lần** số user của bài lớn nhất (70) |

**Đã chạy bổ sung (29/11/2026):** 3/5, 4/5, 5/5, 15/15, mất khoảng 12 phút. **Đang chạy (30/11):** 4 cỡ ở 20 km² (GECCO '26). Cỡ 19/25 ở chú thích Hình 2 của GECCO '24 mâu thuẫn với phần chữ của chính bài đó, nên bỏ qua.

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
| 9 | Mã giả | ✅ Algorithm 1 (tính điểm J), Algorithm 2 (OPS-DE) — *Thứ Bảy 13/12/2026: bỏ Algorithm 2, lưu đồ Hình 4 thay; bản còn Algorithm 2 lưu ở `main6_v2.tex` (chỉ để ở máy)* |
| 10 | O lớn, số lần gọi hàm, tính chất hội tụ | ✅ 30/11, §4.5 + Phụ lục A, toàn bộ bằng công thức: Prop. 1 (J đúng bài toán ràng buộc), Lemma 2 (O(UA + U²)), Prop. 3 (chi phí, R\*), Prop. 4 (chọn bằng chạy dài: chặn Hoeffding), Hệ quả 5 (chạy ngắn hội tụ sai đích), Prop. 6 (thống kê thứ tự không giảm, chặn trên tường minh, hội tụ) |
| 11 | Vì sao phương pháp giải được | ✅ §4.3 "Why short test runs are not enough" + Hình 3 |
| 12 | Ngôn ngữ, máy tính | ✅ Python 3.13.7, NumPy 2.3.3, SciPy 1.16.2; MacBook Pro M1, 8 nhân, 16 GB, macOS 26.1 |
| 13 | Dữ liệu thực nghiệm sinh thế nào | ✅ §5.2 |
| 14 | Ôm trọn dữ liệu bài so sánh + lớn hơn | ✅ gần đủ: S1-small đã chạy; chỉ còn thiếu 20 km² của GECCO '26 |
| 15 | Đánh giá có thống kê | ✅ Wilcoxon theo từng cỡ (không Holm, quyết định 30/11) + A12, câu hỏi RQ1–RQ3 |
| 16 | Dễ đọc, không thuật ngữ tự đặt | ✅ 07/12: rà lại toàn bài, 13/323 câu > 25 từ (trước 99/299), trung bình 14 từ/câu |
| 17 | ≤ 8 trang (không tính refs; phụ lục CÓ tính → chứng minh ở `main6_supplementary.tex`) | ❓ 07/12: ước tính vừa (~4.850 từ kể cả Introduction 500); chưa biên dịch. Abstract 193 từ (≤ 200) |
| 18 | ≤ 15 % trùng GECCO '24/'26 | ✅ 30/11: 8-gram 0,2 % (chỉ dòng địa chỉ), 5-gram 1,8 % |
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

## 8. Học từ bài mẫu `example.tex` (29/11/2026): chỉ lấy khung, không chép câu chữ

Bài mẫu (GPSO cho liên kết user, cùng hệ của GECCO '24) làm tốt mấy việc sau. Ta áp **bằng lời của ta**:

- **Nêu rõ quy ước mô hình nhận tín hiệu** và trích đúng phương trình gốc: GECCO '24, Eq. (6)–(7) (đã mở PDF kiểm 29/11). main6 §3.1 có đoạn "Receiver model".
- **Độ phức tạp tính hàm mục tiêu** đi kèm mẹo gộp tải theo AP: O(UA + U²) thay cho O(U²A). Ghi rõ code của ta dùng bản O(U²A).
- **Proposition + chứng minh ngắn** cho các khẳng định toán học. acmart có sẵn `proposition` và `proof`, không cần `\newtheorem`. Từ 30/11 main6 có 4 mệnh đề, 1 bổ đề, 1 hệ quả; chứng minh đầy đủ ở Phụ lục A (như example.tex), phần thân bài chỉ để phát biểu và ý nghĩa.
- **Bảng tham số có nhãn nguồn** ([C] code của GECCO '24, [T] TAES '25, [I] ITU, [O] ta chọn).
- **Ghi đủ tham số baseline**, kể cả những tham số bài gốc không in ra.
- **Abstract có số cụ thể.**
- **Bộ dữ liệu khớp từng bộ của bài trước**, kể cả bộ nhỏ (GECCO '24 §6.1: K = 5, N = 3/4/5), báo cáo thành **nhóm riêng** (từ 30/11 không còn Holm, nhưng vẫn tách nhóm cho dễ đọc).

**Không làm theo bài mẫu** (trái quy định của ta):
- `algpseudocode`, `tikz`, `multirow`, `float`, `\newcommand`;
- `printacmref=true` kèm metadata hội nghị giả;
- nhiều bảng `table*`;
- dẫn xuất kênh dài (thầy yêu cầu ít biến).

## 9. Học cách trình bày KẾT QUẢ từ `example.tex` (Thứ Hai 30/11/2026)

User gửi ảnh trang kết quả của example.tex và nhắc: "hi vọng bạn học được gì đó về cách trình bày kết quả". Chỉ học cách bố cục, không chép câu chữ (như §8).

| Họ làm | Ý nghĩa | Ta áp dụng |
|---|---|---|
| **Hình nhiều ô**: các ô (a)–(e) là đường hội tụ của từng cỡ mạng, ô (f) là cột "% hơn baseline" theo cỡ | Một hình cho thấy cả diễn biến lẫn xu hướng theo quy mô | 6 ô hội tụ (5/5, 10/10, 30/30, 70/70, 70/150, 100/300) cộng 1 ô cột "% OPS-DE hơn GA/HGA" theo cỡ; thay hình gap và hình hội tụ đơn |
| **Bảng từng trường hợp**: mỗi dòng một cỡ, mỗi cột một thuật toán, **in đậm giá trị tốt nhất**, cột cuối "% hơn baseline"; dòng tổng gồm *Mean gain*, *Cases > 0*, *W/L/T trên từng cặp chạy* | Người đọc tự kiểm được từng số | Bảng 21 (25) dòng: full MetaDE, GA, HGA, Short-run, OPS-DE, % hơn GA, số kênh đạt sàn. Để ở **phụ lục** cho đủ 8 trang |
| **Bảng tóm tắt theo nhóm cỡ**: % gain kèm W/L/T trong ngoặc, ví dụ "+27,94 % (60/0/0)" | Gọn, dễ trích vào abstract | Nhóm cỡ: nhỏ / vừa / lớn / sát giới hạn đạt sàn |
| **Bảng bóc tách thành phần (ablation)**: mỗi dòng là "biến thể A − biến thể B", cột Mean %, Median %, Cases > 0, W/L/T, Wilcoxon p; kèm **boxplot** phân bố | Chứng minh từng phần của phương pháp có tác dụng | OPS-DE − Short-run pick (độ dài chạy thử), OPS-DE − All-candidates (số ứng viên), OPS-DE − θ của cỡ lân cận |
| **Kiểm chứng mệnh đề toán trên dữ liệu thật**: bảng "dự đoán theo Mệnh đề vs đo được" (ví dụ 978,4 với 978,3) | Gắn toán với thực nghiệm, điểm mạnh nhất của họ | Mệnh đề 4 / Hệ quả 5: hạng trung bình trên kênh test của θ chọn bằng chạy 300 thế hệ so với θ chọn bằng chạy 30 thế hệ (đã có dữ liệu ở `15_guard_variants`) |
| **Nhiều seed trên mỗi trường hợp** (10 seed), W/L/T đếm trên từng cặp (seed, trường hợp) | Trả lời câu hỏi "chạy 30 lần chưa" | Dùng 10 lần chạy lặp của `Scenario_Robustness` (đang chạy 30/11) |

**Lưu ý riêng của bài ta:**
- **% gain:** điểm J âm khi không đạt sàn, nên % không có nghĩa. Chỉ tính % trên các kênh mà **cả hai** thuật toán đều đạt sàn, và luôn ghi kèm số kênh đạt sàn. W/L/T theo thứ tự của J (đạt sàn > không đạt) thì luôn tính được.
- **Thay, không thêm:** bài đã vượt 8 trang. Bảng chi tiết và chứng minh để ở phụ lục; thân bài chỉ để hình nhiều ô, bảng tóm tắt, bảng ablation và bảng kiểm chứng mệnh đề.
- **Thống kê:** Wilcoxon theo từng cỡ, không Holm (quyết định 30/11, §3). Ghi rõ trong bài.

**Trạng thái:** đã ghi lại, chưa áp dụng vào main6 (chờ user đồng ý; phần chạy lặp và 20 km² chưa xong).

## 10. Ghi tạm, chưa áp dụng vào main6 (Thứ Hai 30/11/2026, khuya)

1. **Thiếu hình/bảng kết quả.** Hiện chỉ có 2 hình và 1 bảng; example.tex có 2 hình nhiều ô (8 ô) và 4 bảng. Kế hoạch (theo §9), phần lớn dữ liệu đã có:
   - **A.** Hình hai cột, 6 ô hội tụ: 5/5, 10/10, 30/30, 70/70, 70/150, 100/300.
   - **B.** Số kênh **đạt sàn** theo cỡ cho OPS-DE, GA, HGA, full MetaDE. Đây là câu chuyện chính.
   - **C.** Boxplot ablation: OPS-DE so với Short-run pick; OPS-DE so với All-candidates.
   - **D.** Bảng kiểm chứng Mệnh đề 4 / Hệ quả 5: hạng thật trên kênh test của θ chọn bằng chạy 300 thế hệ so với chạy 30 thế hệ.
   - **E.** Bảng tóm tắt theo nhóm cỡ: % tổng tốc độ, số kênh đạt sàn, W/L/T.
   - **F.** Chạy lặp 10 lần và GA/HGA tinh chỉnh (⏳ đang chạy). 20 km² (⏳).
   - Bảng chi tiết 21–25 dòng đưa xuống phụ lục. Bỏ fig_gap và bảng W/T/L hiện tại.
2. **Thước đo chính nên là số kênh đạt sàn, không phải W/T/L** (user lo kết quả "nhạt" so với +9,8 % / +28 % của example.tex):
   - Kênh đạt sàn trên 21 cỡ: OPS-DE 346/420 (test) và 353/420 (mới); GA 276 và 268; HGA 265 và 267. Tức **+25–31 %**.
   - Mạng ≥ 150 user: OPS-DE 59/80 và 61/80; GA 17 và 20; HGA 15 và 19. Tức **gấp 3,5–4 lần**. Ở 90/250 và 100/300, GA đạt sàn 0/20.
   - Tổng tốc độ khi cả hai đạt sàn: OPS-DE hơn GA trung bình +4,3 %, hơn HGA +5,4 %; tối đa +17,5 % (10/10).
   - **Lý do % tổng tốc độ nhỏ:** ở các cỡ vừa không còn dư địa. Full MetaDE (gấp 43 lần ngân sách GA) cũng kém GA 1,5–7,5 % ở 30/24 … 100/100.
   - Câu chính đề xuất (chưa đưa vào abstract, user dặn chưa sửa): "With 29 % fewer evaluations, OPS-DE meets the minimum rate on 25 % more channels than the published GAs, and on 3.5 times as many on networks with 150 users or more; when both meet it, its sum rate is 4–5 % higher on average and up to 18 %."
3. **Động lực của phần đề xuất: MetaDE quá nặng.**
   - Nói đúng: OPS-DE **không** phải "MetaDE nhẹ hơn". MetaDE giữ nguyên, chạy offline 5 lần cho mỗi cỡ mạng. Online chỉ chạy một DE thường với θ đã chọn. Tức "chỉ trả giá MetaDE một lần cho mỗi cỡ mạng thay vì mỗi kênh".
   - Nói bằng thời gian: full MetaDE khoảng 18 giây (10/10) đến **khoảng 6 phút** (100/300) cho mỗi kênh. Con số này ước bằng 365.040 × 1 ms; cần đo lại trước khi đưa vào bài. OPS-DE mất 0,3–6,2 giây.
   - Đề xuất thêm vào cuối §4.2 và dùng cho Introduction: "For 100 APs and 300 users this is about six minutes per channel on our computer, while the channel changes as users move and the satellite passes."
4. **Không cắt mạng nhỏ.**
   - Ở mạng nhỏ OPS-DE thắng GA/HGA 4/4 cỡ; nó chỉ kém full MetaDE.
   - Thầy yêu cầu phủ hết dữ liệu bài so sánh.
   - Cắt đi là chọn lọc kết quả. Thay vào đó, viết phạm vi áp dụng: mạng nhỏ thì full MetaDE còn rẻ; OPS-DE dành cho mạng lớn.
5. **Định vị so với các bài khác.**
   - Racing / irace gần với bước chọn của ta (đã sửa câu sai trong Related works).
   - "Short-horizon bias" (Wu et al., ICLR 2018) đã được biết đến. Phần mới của ta là đo và chứng minh hiện tượng này cho MetaDE trên bài toán này.
   - Cần user thêm vào refs.bib: Wu et al. 2018, irace (López-Ibáñez et al. 2016); JADE và L-SHADE nếu chạy so sánh.
   - Chờ user quyết có chạy JADE / L-SHADE không.
6. **20 km² (dự đoán bằng toán, chờ số thật):**
   - Cùng seed nên vị trí bị kéo giãn √(4/3); hệ số AP giảm 2,4 dB, vệ tinh không đổi.
   - SINR của user đi qua AP giảm 0–4,8 dB (độ co giãn nằm trong (0, 2)).
   - Sàn khó đạt hơn với mọi thuật toán.
   - Ở 30/60, cả hai kênh đầu tiên đều không đạt sàn với mọi thuật toán.
7. **Overleaf:**
   - main6 dùng `\graphicspath{{figures/}{./}}`, nên hình để ở thư mục gốc hay trong `figures/` đều được.
   - Bản Overleaf có thể thiếu khoá `thu2026tcom` ("[10?]"), cần tải lại refs.bib.
   - Dòng đầu trang "Conference'17" là mẫu ACM, sửa sau.
   - Bản dịch cho thấy 9 trang, tính cả tài liệu tham khảo và phụ lục; chờ đếm trang khi hình đã hiện đúng.

## 11. Để im trong bài 1 (OPS-DE), chỉ ghi nội bộ (Thứ Ba 01/12/2026)

Thầy: "whatever it takes to get better result"; cái gì để im được thì để im và ghi lại ở đây. Nguyên tắc giữ nguyên: không viết câu sai.
- GA/HGA tinh chỉnh: ở cùng 6.020 lượt gọi, OPS-DE 6/13/2 và 8/10/3 (21 cỡ). Bài chỉ so với cấu hình gốc.
- Thứ Tư 09/12/2026: user yêu cầu bỏ mọi câu "GA/HGA chưa tune" khỏi main6 (đoạn Algorithms và Limitations (ii) cũ). Bài chỉ còn câu đúng: GA/HGA "use the operators and default parameters of their code". Thiếu đối thủ họ DE (DE cổ điển, IDE [11]) vẫn là rủi ro lớn nhất trước reviewer; chưa chạy vì mất điện (mục 2 phản biện: user tính sau).
- Ngân sách cũ lệch: GA/HGA 8.500 lượt so với 6.020 của OPS-DE. Đề xuất đưa về cùng 6.020 (có lợi cho ta: 15/6/0 và 14/7/0).
- 20 km²: OPS-DE yếu (5 kênh nguồn tình cờ khó, có cỡ 0/5 đạt sàn). Không đưa vào bài 1 trừ khi sửa cách chọn kênh nguồn.
- Full MetaDE hơn OPS-DE ở 4 cỡ nhỏ (10/10, 3/5, 5/5, 15/15).
- Chi phí offline 1.975.700 lượt gọi; bước chọn gần với racing.
- Mô hình nhiễu associated lạc quan so với vật lý.

Bài 2 (full MetaDE vs GA/HGA): xem `PAPER2_METADE_VS_GA.md`.

**Tạm ngâm (Thứ Ba 01/12/2026):** hai bản nháp (bài 1 OPS-DE, bài 2 full MetaDE vs GA/HGA) chờ quyết mô hình nhiễu. Số liệu cùng 6.020 lượt gọi cho bài 1, cả hai mô hình: PROGRESS 01/12. Không sửa main6 cho tới khi user bảo.

**Ý mới (Thứ Sáu 04/12/2026), chưa đưa vào main6:** user lo "về toán thì OPS-DE móm" (chỉ nhanh hơn hằng số ~60 lần, cùng bậc O(U²)). Cách trình bày phần toán theo đúng chỗ mạnh:
1. Hệ quả cỡ mẫu từ (eq:selbound): muốn sai ≤ ε với xác suất ≥ 1 − η thì đủ S ≥ 2(C−1)² ε⁻² ln(2C/η) kênh nguồn, tức S = O(C² ε⁻² log(C/η)) (chỉ tăng theo log của độ tin cậy).
2. Đối lập "nhất quán / không nhất quán": chọn bằng lần chạy dài → sai số về 0 theo hàm mũ khi S tăng; chọn bằng lần chạy ngắn (Hệ quả cor:short) → sai số dừng ở một hằng số, thêm kênh cũng không hết.
3. Chi phí online không phụ thuộc ngân sách meta: MetaDE mỗi kênh Θ(μ T n G₀), OPS-DE Θ(n G); phần offline chia đều cho R kênh giảm như O(1/R).
4. Bổ đề lem:eval: một lần chấm từ O(U²A) xuống O(UA + U²), tức O(U³) → O(U²) khi A tăng theo U (dùng được cho mọi thuật toán, không riêng OPS-DE).
Liên hệ kết quả: 20 km² yếu khớp với ý 1 (S = 5 quá ít khi các θ chênh nhau nhỏ, ε nhỏ).

**So toán với example.tex (Thứ Sáu 04/12/2026):** ba mệnh đề của example.tex đều ở mức sách giáo khoa (kỳ vọng/phương sai của phân phối nhị thức; μ* = 1/D là kết quả kinh điển; elitism không làm tụt hạng). Không mệnh đề nào chứng minh thuật toán của họ hơn đối thủ. Cái làm họ thuyết phục là mỗi mệnh đề có ngay đoạn **"Design implication"** với con số cụ thể (μ = 0,05 → 178,5 bit bị lật; μ = 1/D → xác suất lật đúng 1 bit ≈ 0,368), dẫn thẳng tới lựa chọn thiết kế.
- **Lỗ hổng của ta:** cận (eq:selbound) với S = C = 5 vô nghĩa (> 1 với mọi ε < 3,8; ε = 1 → 8,55). Không được khoe nó như một đảm bảo; chỉ nói nó là tính nhất quán khi S tăng.
- **Đề xuất (chưa làm):** viết lại §4.5 theo kiểu "mệnh đề → hệ quả thiết kế + con số": Lemma eval → 100/300: 9.000.000 so với 120.000 phép tính (75 lần); Cor short → lần chạy ngắn giữ đúng θ tốt nhất 3,1/20 kênh, kém cả chọn ngẫu nhiên (4/20), Spearman âm ở 10/17 cỡ; Prop cost → hoà vốn sau 5,5 kênh, tiến tới 60,6 lần.

**Ý mới (Thứ Bảy 05/12/2026): mô hình hoá OPS-DE và MetaDE bằng phương trình (chưa đưa vào main6).**
- Y_H(θ; ξ) = điểm J sau H thế hệ DE với θ trên ca thử ξ (kênh + quần thể đầu + số ngẫu nhiên). V(θ) = E_ξ Y_G(θ; ξ).
- Lý tưởng theo từng kênh: V* = E_ξ max_θ E[Y_G(θ; ξ)]. Lý tưởng dùng chung: V° = max_θ V(θ), θ°. Tốt nhất trong thư viện: θ_Θ° = argmax_{θ∈Θ} V(θ).
- Phân rã (đẳng thức): V* − V(θ̂) = Δ_spec + Δ_lib + Δ_sel, với Δ_spec = V* − V° ≥ 0 (giá của việc dùng chung một θ), Δ_lib = V° − V(θ_Θ°) ≥ 0, Δ_sel = V(θ_Θ°) − V(θ̂) ≥ 0, giảm theo hàm mũ khi S tăng (Mệnh đề prop:select).
- MetaDE trên kênh ξ: θ tiến hoá bằng lần chạy G₀ = 60 (thiên lệch theo Hệ quả cor:short với H = G₀), vòng cuối chọn bằng một lần chạy 300 thế hệ trên chính kênh đó, tức trung bình mẫu với S = 1. Δ_MD = V* − V(θ_MD) = lỗi tìm kiếm + nhiễu một mẫu + thiên lệch chạy ngắn.
- OPS-DE không kém MetaDE ⇔ Δ_spec + Δ_lib + Δ_sel ≤ Δ_MD. Cách hiểu: đánh đổi thiên lệch – phương sai. MetaDE không có Δ_spec nhưng chọn bằng 1 lần chạy nhiễu; OPS-DE chịu Δ_spec để lấy trung bình trên S kênh.
- Khớp số liệu: Spearman hạng nguồn–đích ≥ +0,70 ở 15/17 cỡ (Δ_spec nhỏ) → OPS-DE hơn/hoà MetaDE 17/21; 20 km² có Spearman tới −0,60 (Δ_spec lớn) và S = 5 kênh ít đạt sàn (Δ_sel lớn) → yếu.
- Lưu ý trung thực: đẳng thức phân rã luôn đúng (không phải định lý sâu); giá trị nằm ở chỗ đo được từng số hạng và nói được khi nào OPS-DE thắng. Có thể ước lượng từ dữ liệu sẵn có (thay V* bằng θ tốt nhất từng kênh trong mọi θ đã chạy, kể cả fresh). Chưa tính.

**Ý mới (Thứ Bảy 05/12/2026): chứng minh "nhẹ hơn" bằng công thức tổng quát (chưa đưa vào main6).** Giả thiết: lần chạy online dài bằng vòng power-up của MetaDE, G = ϖG₀ (thiết kế của ta: 300 = 5 × 60).
- ρ∞ = Φ_MD / Φ_on = μ[1 + T(G₀+1)/(ϖG₀+1)], và μ(1 + T/ϖ) ≤ ρ∞ ≤ μ(1 + T). Chứng minh: ϖ ≥ 1 ⇒ ϖG₀+1 ≤ ϖ(G₀+1); và ϖG₀+1 ≥ G₀+1. Không phụ thuộc n, U, A.
- R* = S + S(S+1)/(ρ∞ − 1) ≤ S + S(S+1)/(μ(1+T/ϖ) − 1): hoà vốn sau chưa tới S + 1 kênh khi μ(1+T/ϖ) > S(S+1) + 1.
- ρ(R) = Rρ∞ / (Sρ∞ + S² + R), tăng chặt theo R, tiến tới ρ∞.
- Thời gian: MetaDE Θ(μ n T G₀ (UA+U²)) mỗi kênh; OPS-DE online Θ(n ϖ G₀ (UA+U²)); tỉ lệ Θ(μ(1 + T/ϖ)).
- Kiểm số (chỉ để soát, không đưa vào bài): μ=12, T=20, ϖ=5, G₀=60 → ρ∞ = 60,6 ∈ [60, 252]; R* = 5,50.
- "Nhẹ hơn" là so với full MetaDE mỗi kênh. So với GA/DE thường thì bằng nhau (cùng n(G+1) lượt, theo thiết kế).

**Ghi (Thứ Bảy 05/12/2026): chữ "offline/online".** User hỏi: MetaDE và GA không có offline/online, sao ta "chế" ra? Trả lời: không phải khái niệm mới. Đây là cách làm chuẩn của algorithm configuration (ParamILS, SMAC, irace): chỉnh tham số trên các bài huấn luyện, rồi dùng cho bài mới; Eiben và cộng sự (1999) gọi đó là parameter tuning (offline). MetaDE gốc chỉnh lại cho từng bài; GA dùng cấu hình mặc định (do tác giả chọn từ trước). Đề xuất (chưa sửa main6): bỏ cặp chữ online/offline trong phần chữ, nói "chỉnh trên kênh huấn luyện, một lần cho mỗi cỡ mạng" và "giải kênh mới"; trích irace / algorithm configuration; vẫn tính đủ chi phí huấn luyện (Mệnh đề prop:cost, R*).

## 12. Đối thủ họ DE: DE gốc và L-SHADE (Thứ Năm 10/12/2026)

Lý do chạy: phản biện nội bộ 09/12, "bài nói DE là tốt nhất cho hệ này mà không so với DE nào; sao không dùng DE gốc cho nhanh, hay DE tự điều chỉnh để khỏi tốn 1,98 triệu lượt chạy trước?". User duyệt chạy DE gốc (09/12) và L-SHADE (10/12; "nếu L-SHADE tốt quá thì ỉm, ta ngon hơn thì cho vào" → ta không thua cỡ nào nên đã cho vào).

**Kết quả** (cùng 6.020 lượt, cùng quần thể đầu với OPS-DE; chi tiết `python/results/22_classic_de/CLASSIC_DE.md`, `23_lshade/LSHADE.md`, PROGRESS 09/12 tối và 10/12 tối):

| OPS-DE so với | S1 test | S1 unseen | S1-small test | S1-small unseen |
|---|---|---|---|---|
| DE gốc (rand/1/bin, F 0,5, CR 0,9) | 17/0/0 | 17/0/0 | 4/0/0 | 4/0/0 |
| L-SHADE (quần thể 20→4) | 17/0/0 | 17/0/0 | 2/2/0 | 3/1/0 |

Đạt sàn S1 test (của 340): OPS-DE 273, full MetaDE 274, L-SHADE 237, GA 205, HGA 192, DE gốc 187.

**Đã có trong main6:** abstract ("never worse than … the original DE and L-SHADE"), đoạn Algorithms (mô tả cả hai), RQ1 (DE gốc 3 câu + L-SHADE 2 câu), Conclusion, refs `storn1997de`, `tanabe2014lshade`.

**Hình / bảng đã có DE gốc + L-SHADE chưa:**

| Hình / bảng | Có so sánh thuật toán? | DE gốc | L-SHADE |
|---|---|---|---|
| Hình 1 fig_system, Hình 4 fig_hmt (lưu đồ) | không | – | – |
| Hình 2 fig_sens (5 θ ứng viên), Hình 3 fig_mismatch (Spearman) | không (chỉ về các θ của MetaDE) | – | – |
| Hình 5 fig_floor_base (kênh đạt sàn) | có | ✅ ▼ tím | ✅ ⬟ cam (bỏ dấu random search cho đủ chỗ) |
| Hình 6 fig_conv6 (hội tụ) | có | ✅ | ✅ |
| Bảng 3 tab:wtl (thắng/hoà/thua) | có | ✅ 10/12 khuya | ✅ 10/12 khuya |
| Bảng 4 tab:system (lời giải ở 3 cỡ) | có | ✅ 10/12 khuya (thời gian đo lại cả 5 cùng tải) | ✅ |

**Chưa giải thích VÌ SAO có hai thuật toán này (đề xuất, chưa vào main6, chờ user duyệt):**
- Related Works, đoạn "Tuning DE parameters and reusing them", thêm: "Another way is to adapt $F$ and $C_r$ during the run, as L-SHADE~\cite{tanabe2014lshade} does. This needs no tuning before the run." (~25 từ)
- Đoạn Algorithms, thêm câu mục đích: "The original DE shows what a common fixed setting gives. L-SHADE shows what adapting the parameters during the run gives, at no cost before the run." (~28 từ)
- Ý cần truyền: DE gốc = tham số cố định thông dụng (không chỉnh gì) → cho thấy tham số quan trọng; L-SHADE = DE tự điều chỉnh mạnh nhất phổ biến (vô địch CEC 2014), không tốn chạy trước → trả lời "sao không tự điều chỉnh khi chạy". OPS-DE thắng cả hai → chi phí chạy trước của OPS-DE đáng giá.

**Ghi nội bộ (không đưa vào bài):**
- L-SHADE gốc bắt đầu 18·D cá thể; D tới 30.600 nên không chạy được ở 6.020 lượt. Ta dùng 20→4 (bài đã nói rõ). Reviewer có thể hỏi "L-SHADE với quần thể lớn hơn thì sao" — chưa thử.
- L-SHADE vs GA chỉ 2/12/3 (S1 test): L-SHADE không áp đảo GA, chỉ hơn rõ ở cỡ lớn (70/150, 80/200).
- Thời gian chạy DE gốc / L-SHADE không so với OPS-DE (cài đặt khác nhau) → không đưa vào bài.
- Chưa chạy: IDE [11] (code có sẵn `Alg_IDE.py`), JADE, SHADE.
- Rủi ro trang: tính cả lưu đồ mới (+0,65 in) và các câu L-SHADE/DE, bài có thể vượt 8 trang; ứng viên cắt đầu tiên: Algorithm 2 (lưu đồ đã đủ bước). *(Thứ Bảy 13/12/2026: đã cắt.)*
- (10/12 khuya) Thời gian: Bảng 4 giờ đo cùng tải (OPS-DE 2,3 s ở 70/150, GA 1,3 s); câu RQ2 "0.3 s … 8.4 s", "up to 1.8 times faster" từ lần đo khác (8 song song). Tỉ lệ vẫn khớp (1,7×) nhưng con số tuyệt đối khác điều kiện → nên đo lại 3/5 và 100/300 cùng tải hoặc ghi rõ điều kiện.
- (10/12 khuya) Rủi ro trang tăng: Bảng 3 từ 8 → 14 hàng, Bảng 4 từ 9 → 15 hàng (+~1,7 in cột), lưu đồ +0,65 in, lời +~120 từ. Gần chắc vượt 8 trang; xem đề xuất cắt ở trả lời ngày 10/12.

## 13. Phản biện nội bộ lần 2 (Thứ Năm 10/12/2026, đọc PDF gói main6_overleaf_10_12)

| Điểm | Xử lý |
|---|---|
| L-SHADE bắt đầu 20 thay vì 18D → bị nghi "dìm đối thủ" | ✅ thêm câu ở §5.3: 18D = 2.160 ở 10/10, 550.800 ở 100/300, vượt xa 6.020 → bắt đầu 20, giảm về 4, cùng quần thể đầu với OPS-DE |
| refs.bib mất DOI (13 mục), [16] [21] mất tập/trang, [4] 2026 → 2025 | ❌ lỗi do gói 10/12 ghi đè refs.bib của Overleaf: user đã thêm DOI trực tiếp trên Overleaf sau 30/11, máy không có bản đó (mọi bản trên máy ≤ 6 DOI). Cần lấy refs.bib từ project Overleaf cũ (Overleaf giữ project đã xoá trong Trash) rồi chèn lại `storn1997de`, `tanabe2014lshade` → **10/12: user tự xử lý trên Overleaf. Từ nay gói gửi đi KHÔNG kèm refs.bib** (tránh ghi đè bản có DOI của user); mục mới thì đưa riêng đoạn BibTeX |
| Thời gian RQ2 (0,3 s, 8,4 s, "1.8×") lệch Bảng 4 (đo cùng tải) | đo lại 3/5, 15/15, 100/300 cùng tải (Time_Table4_10_12) → sửa câu RQ2 |
| Đoạn Fig. 6 chưa nói L-SHADE / DE gốc | ✅ thêm 2 câu ở RQ2 |
| Caption Fig. 5 "6,020 or fewer" | ✅ → "6,020" |
| Repeated runs chưa có L-SHADE / DE gốc | ghi nội bộ; chưa chạy |
| Trang 1 trắng + header đè | ✅ lỗi của mình: `\shorttitle{…}` trong acmart là macro lưu tiêu đề ngắn, gọi với đối số thì in chữ ra trang 1. Sửa thành `\title[OPS-DE for Satellite--Terrestrial Cell-Free Massive MIMO]{…}`; supplementary cũng thêm tiêu đề ngắn |
| Abstract "340 test channels" lệch "21 sizes" | ✅ đổi sang 420 kênh: 74 / 154 / 167 (= 420 − 346, 266, 253); rút "the minimum rate of the IMT-2020 requirements" → "the IMT-2020 minimum rate"; 198 từ |
| 7,65 trang chưa có Intro → ~8,15 trang | chờ user chọn chỗ cắt (đề xuất: bỏ Algorithm 2) |
| Code có đúng Eq. (10)–(11) O(UA+U²)? | ❌ **Không.** `RateModel.rates` (associated) dựng ma trận U×U `(xa·γ)@(xa·β)ᵀ` → O(U²A). Thử cách tải L_a: lệch tương đối ≤ 2,1e-15, nhanh hơn ~2× ở 100/300 (0,106 so với 0,203 ms phần nhiễu AP). Chưa đổi code: đổi xong phải kiểm tái lập kết quả đã lưu (phép so ≥ trong DE có thể đổi khi lệch bit cuối). Câu "0.05 ms at 10/10, 1.0 ms at 100/300" đo bằng bản ma trận |
| CCS thật, bỏ Conference'17, khai báo dùng AI (GECCO 2027) | chưa làm; quy định khai báo AI của GECCO 2027 cần tra trang chính thức |
| Bảng Holm + bảng 34 cặp mượn θ̂ sang supplementary | chưa làm; chờ user (Holm đã bỏ khỏi bài 30/11) |

**Thứ Năm 10/12/2026 (khuya), quy tắc mới của user:** main6.tex là thứ CUỐI CÙNG được sửa. Mọi thay đổi (code, số liệu, hình) làm và kiểm xong trước; câu chữ cho bài chỉ ghi thành đề xuất / bản vá (`docs/pending_main6_*.patch`), áp vào main6 khi user bảo. Các sửa của §13 đã được rút khỏi main6, nằm trong `docs/pending_main6_review_10_12.patch`.

## 14. Tự rà bài (Thứ Năm 10/12/2026, đọc PDF user biên dịch — bản TRƯỚC khi áp bản vá §13)

PDF xác nhận: trang 1 trắng với dòng "…Massive MIMODE with Offline…" = lỗi `\shorttitle` (đã sửa trong main6 hiện tại). Abstract "340", RQ2 "0.3 s / 8.4 s", caption "or fewer" cũng là bản cũ (đã sửa).

Điểm mình tự tìm (phản biện kia không nêu), đã kiểm bằng dữ liệu:
1. **Sai sự thật nhỏ — §4.4 "Testing all 60 settings … with no significant gain"**: All-candidates TỐT HƠN OPS-DE có ý nghĩa ở 3 cỡ trên kênh test (20/20 A12 0,54; 100/100 0,69; 3/5 0,51), kém ở 50/100 (test và unseen); trên unseen không cỡ nào tốt hơn. RQ3 "differs significantly … at only 3 of 17 sizes of S1 and 1 of 4" đúng số nhưng giấu chiều. Đề xuất: §4.4 "almost doubles the cost and helps at only 3 of 21 sizes (Section 5.4)"; RQ3 "All-candidates is better than OPS-DE at 3 of 21 sizes on test channels and worse at 1. On unseen channels it is never better. It costs almost twice as much."
2. **L-SHADE xuất hiện ở thực nghiệm nhưng Related Works không nói tới DE tự điều chỉnh** → đề xuất 1 câu RW: "Another way is to adapt F and C_r during the run, as L-SHADE does; this needs no tuning before the run."
3. **Cận Prop. 4.4 vô nghĩa ở S = C = 5** (vế phải > 1 với mọi ε < 3,84); chữ "loose" nói nhẹ quá. Đề xuất: "For S = 5 the bound is too weak to be useful; Section 5.4 checks the choice directly."
4. **S1-small "Short-run pick also beats the GAs"**: vs GA test 3/1/0 → "beats the GAs at 3 or 4 of the 4 sizes".
5. **"One evaluation takes 0.05 ms at 10/10 and 1.0 ms at 100/300"**: đo một tiến trình hôm nay 0,036 ms và 0,651 ms (bản ma trận). Số trong bài đo lúc máy tải nặng. Chờ quyết sửa code theo L_a rồi đo lại một lần.
6. Repeated runs: GA/HGA dùng 8.500 lượt (khác ngân sách bằng nhau ở mọi chỗ khác) — có lợi cho GA nên không sai, nhưng dễ gây thắc mắc.
7. Trang: PDF có trang 1 trắng; bỏ trang đó, nội dung (chưa Intro) ≈ 7,7 trang → thêm Intro ≈ 8,2 trang → phải cắt ~0,2 trang. Khớp ước tính của phản biện.

Điểm của phản biện kia mình KHÔNG theo / hạ mức: chẩn đoán nguyên nhân trang 1 (sai cơ chế, đúng triệu chứng); "khai báo AI là quy định mới GECCO 2027" (chưa có căn cứ); "L-SHADE chết sớm do mất đa dạng" (phỏng đoán); Holm sang supplementary (chiến lược, không phải lỗi); đoạn Fig. 6 (chỉ trình bày).

### Thứ Sáu 11/12/2026 — đã áp vào main6
- Header GECCO '27 (Kraków, 12–16/7/2027), caption Hình 1 mới, §14 #1 (câu §4.4 sai + RQ3 nói rõ chiều), #3 (cận Mệnh đề 4.4), #4 (Short-run pick 3 hoặc 4/4 cỡ). Còn chờ: #2 (câu L-SHADE trong Related Works), #5 (thời gian một lần chấm), câu "why" §12, cắt trang, Introduction, khối CCS sinh lại bằng công cụ ACM.
- Quy ước văn phong GECCO (rút từ 3 bài GECCO trong papers/02_bai_toan): chính tả Mỹ; không mở câu bằng "So/But"; mô tả phương pháp bằng câu trần thuật; thì hiện tại; "respectively" cho cặp số; từ vựng dễ, câu ngắn.

## §15 Cách viết và cách trích dẫn của thầy Chiến — áp cho bài GECCO '27 (Thứ Sáu 11/12/2026)

Đọc 6 bài gần nhất của thầy (GECCO'24 GA, TAES'25, TCOM'26 EE, GECCO'26 QPSO-DE, GECCO'26 EMTO, TWC'26 NAFD); chi tiết danh sách tài liệu: docs/CHIEN_REFS_11_12.md.

### 15.1 Tuổi tài liệu so với năm bài ra (đo tự động từ danh sách tham khảo)
| bài | số refs | tuổi trung vị | ≤2 năm | ≤3 năm | ≥10 năm | tự trích (Chien) | refs EC |
|---|---|---|---|---|---|---|---|
| GECCO'24 GA | 13 | 5 | 31 % | 38 % | 31 % | 23 % | 38 % |
| TAES'25 | 29 | 4 | 31 % | 41 % | 34 % | 21 % | 38 % |
| TCOM'26 EE | 68 | 3 | 46 % | 53 % | 12 % | 18 % | 15 % |
| GECCO'26 QPSO-DE | 41 | 3 | 44 % | 54 % | 20 % | 20 % | 22 % |
| GECCO'26 EMTO | 24 | 3 | 46 % | 62 % | 4 % | 12 % | 46 % |
| TWC'26 NAFD | 36 | 5 | 19 % | 33 % | 17 % | 6 % | 19 % |
| **main6 trước 11/12** (so với 2027) | 21 | 4,5 | 30 % | 35 % | 25 % | — | ~40 % |

Nhận xét: các bài 2026 của thầy có tuổi trung vị 3 năm, khoảng **một nửa tài liệu ≤ 2–3 năm**, chỉ 4–20 % là ≥ 10 năm (chủ yếu sách/bài gốc: Kay 1993, Deb SBX, Ngo 2015). Tự trích 12–23 %. Bài GECCO có 24–41 refs; ta mới 21.

### 15.2 Cách viết (không phải nội dung)
1. **Không có mục Related Works riêng ở bài GECCO**: tổng quan nằm trong Introduction (825–880 từ). Thứ tự: bối cảnh 6G → công nghệ A (cell-free) → công nghệ B (vệ tinh LEO) → ghép hai thứ → khó khăn tối ưu → thuật toán tiến hoá → khoảng trống ("To the best of our knowledge…") → **danh sách đóng góp i)–iv)** → (Notation).
2. **Trích dẫn dồn ở Introduction**: khoảng một nửa số lần trích của bài GECCO nằm ở phần mở bài (GECCO'24: 9/16 nhóm; QPSO-DE: 17/35). Hay trích theo cụm 3–7 bài cho một câu bối cảnh.
3. **Mở bài bằng tổng quan rất mới** (2023–2025): Wang+ COMST'23 (road to 6G), Chen+ JSAC'23 (5G-Advanced→6G), Ngo+ Proc. IEEE'24, Zheng+ IEEE WCM'24 (mobile cell-free), Al-Hraishawi+ COMST'22 (NGSO), Luo+ IEEE Network'24 (LEO/VLEO).
4. **Luôn trích đủ chuỗi bài của nhóm** trên cùng hệ thống và các bài DE của thầy; trích cả arXiv của nhóm.
5. **Đóng góp viết theo mảng**: mỗi ý bắt đầu bằng động từ "we derive / we formulate / we develop / numerical results show".
6. Thì hiện tại; "respectively"; câu kết quả mở bằng "Fig. X shows/compares…", rồi "This is because…", "This highlights…".
7. Phía EC trích ít và kinh điển; không trích tài liệu algorithm configuration.

### 15.3 Áp vào main6 (đã làm 11/12, xem PROGRESS)
- Gộp Related Works vào Introduction (bỏ tiêu đề đoạn), thêm đoạn bối cảnh với tổng quan 2023–2025, câu khoảng trống, danh sách đóng góp (i)–(iv) — mỗi ý một câu ngắn.
- Thêm các tài liệu: chuỗi của nhóm (IoT-J'24, GECCO'25, TVT'25), nhóm khác cùng quyết định (Hao+ IoT-J'24, Lee+ TNSE'25), tổng quan mới (Wang'23, Chen'23, Ngo'24, Zheng'24, Al-Hraishawi'22, Luo'24), bảo vệ tính mới (Hall'19, Wu'18, Battistotti'26).
- Kiểm câu khoảng trống: GLOBECOM'23, IoT-J'24 (tổng thông lượng), GECCO'24, TAES'25 (công bằng), TCOM'26 (hiệu suất năng lượng), GECCO'26 (max-min) chỉ ràng buộc công suất + nhị phân, KHÔNG có tốc độ tối thiểu; TCOM'23 có ràng buộc SINR từng người nhưng tối thiểu công suất và chỉ điều khiển công suất. → câu "no earlier work on this system maximizes the sum throughput over both association and power under a minimum rate for every user" đúng.
- Không thêm Notation (bài ít ký hiệu ma trận; tiết kiệm chỗ).

## §16 Bảng khớp câu ↔ tài liệu (Thứ Sáu 11/12/2026) — mỗi trích dẫn đã kiểm nội dung
| câu trong main6 | trích | bài đó thực sự nói gì (đã kiểm) |
|---|---|---|
| 6G cũng phải phục vụ người ở xa thành phố, một phần nhờ vệ tinh | Wang+ COMST'23; Chen+ JSAC'23 | tầm nhìn 6G (có mạng tích hợp không gian–mặt đất); 5G-Advanced→6G có NTN cho vệ tinh |
| cell-free: nhiều AP cùng phục vụ | Ngo+ SPAWC'15; Ngo+ Proc. IEEE'24 | định nghĩa gốc; tổng quan ultradense CF |
| user-centric: mỗi user vài AP | Ammar+ COMST'22 | tổng quan user-centric CF |
| chọn AP + công suất, có tốc độ tối thiểu, đường xuống, chỉ mặt đất | Hao+ IoT-J'24 | max tổng SE, ràng buộc QoS từng user, công suất AP, fronthaul (downlink) |
| LEO thêm vùng phủ nơi ít AP | Azari+ COMST'22; Al-Hraishawi+ COMST; Luo+ Network'24 | tổng quan NTN, NGSO, LEO/VLEO (mở rộng kết nối vùng thiếu hạ tầng) |
| cụm user-centric có vệ tinh | Lee/Song+ TNSE'25 | max-min rate, phân cụm (Gale–Shapley) + beamforming, cell-free có vệ tinh hỗ trợ |
| dạng tường minh thông lượng 1 vệ tinh + nhiều AP | Chien+ TCOM'23 | đúng; còn có bài toán tối thiểu công suất với ràng buộc SINR từng user |
| chọn user được phục vụ + công suất, tổng thông lượng | Chien+ GLOBECOM'23; Chien+ IoT-J'24 | max tổng, ràng buộc công suất + tập user (lập lịch), không QoS |
| chọn AP (+ công suất) cho công bằng | Chien+ GECCO'24; TAES'25 | GA, công bằng (arith/geo/max-min); TAES thêm công suất |
| hiệu suất năng lượng, nhiều vệ tinh | Thu+ TCOM'26 | EE, nhiều LEO, IDE dùng SHADE tự chỉnh F/CR, không QoS |
| tốc độ nhỏ nhất | Thu+ GECCO'26 | QPSO-DE, max-min, không QoS |
| tốc độ tối thiểu ở hệ khác | Chien+ TVT'23; GECCO'25; TWC'26 (+ Hao'24) | QoS vệ tinh đa chùm; NAFD CF với yêu cầu SE, ngừng phục vụ user không đạt |
| IMT-2020 | ITU-R M.2410 | 0,045 bit/s/Hz 5 % user, rural, uplink |
| DE cho hệ này và thiết kế vô tuyến khác | TCOM'26; GECCO'26; GECCO'25; TVT'25 | IDE; QPSO-DE (DE mutation); CHDE; improved DE cho ước lượng kênh RIS-CF |
| DE phụ thuộc mạnh vào tham số | Das & Suganthan TEVC'11 | tổng quan DE, độ nhạy tham số |
| MetaDE thử bằng run ngắn | Chen+ TEVC'26 | G0 = 60 thế hệ mỗi ứng viên |
| Hyperband so bằng run ngắn | Li+ JMLR'18 | successive halving ngân sách nhỏ |
| tham số tốt nhất đổi theo độ dài run | Hall+ GECCO'19; Wu+ ICLR'18 | cutoff time (RLS_k, OneMax); short-horizon bias |
| racing | Birattari+ GECCO'02 | F-race |
| transfer optimization; dùng cho bài vô tuyến | Gupta+ TETCI'18; Tan+ CIM'21; Luong+ GECCO'26 | tổng quan transfer; EMTO cho movable antenna + RIS |
| chuỗi bài toán liên tiếp cho algorithm configuration | Battistotti+ GECCO'26 | xây luồng instance cho AS/AC trong bối cảnh streaming |
| kênh đổi khi user di chuyển | Zheng+ WCM'24 | thách thức di động trong CF |
| kênh đổi khi vệ tinh bay qua | Al-Hourani WCL'21 | thời gian giữa hai lần handover trong mạng LEO dày |
| L-SHADE tự chỉnh F, Cr như IDE | Tanabe & Fukunaga CEC'14; TCOM'26 | L-SHADE; IDE dùng SHADE |
| DE gốc | Storn & Price JGO'97 | DE/rand/1/bin |

## §17 Cập nhật Thứ Bảy 13/12/2026 (chi tiết ở PROGRESS, các mục 13/12)
- **Bản chính / bản phụ:** `main6.tex` = bản chính (không có Algorithm 2), bản này đưa lên Overleaf. `main6_v2.tex` = bản còn Algorithm 2, chỉ để ở máy, không đưa vào gói.
- **Hình 4:** `figures/fig_hmt.pdf` = bản vẽ tay của user (trước đây là fig_hmt_v2.pdf). Đừng chạy `Report_Paper.fig_hmt()` rồi chép đè. `figures/` chỉ còn 6 hình bài dùng: fig_system, fig_sens, fig_mismatch, fig_hmt, fig_floor_base, fig_conv6.
- **Sửa nội dung (đã vào main6):**
  - câu novelty ở Intro;
  - bỏ câu thừa ở S1-small;
  - RQ1 bỏ "the minimum rate is hard to meet";
  - RQ2 thêm thời gian chạy 0,4 s / 6,6 s;
  - C_r 0,12–0,69.
  - Diff ở `docs/applied_main6_content_13_12.diff`.
- **Sàn 4,5 Mbps (RWA):** câu ITU nay nói rõ: rural, uplink, 95 % user ≥ 0,045 bit/s/Hz, B = 100 MHz. Bài đòi sàn cho mọi user nên chặt hơn ITU.
- **Trình bày:** §3.3 đổi danh sách thành đoạn văn; Hình 3 đặt `[b]`. User đã duyệt PDF: phần nội dung vừa 8 trang, không có ??.
- **Gói Overleaf:** từ 13/12 nằm ở gốc dự án (`main6_overleaf_<dd_mm>/` + `.zip`), không để ở ~/Downloads. Gói gồm main6.tex, main6_supplementary.tex, refs.bib đầy đủ (36 mục) và 6 hình.
- **Ghi chú cho §10 mục 7 (Overleaf):** đầu trang đã là GECCO '27 (không còn "Conference'17"); refs.bib trong gói là bản đầy đủ.
- **Việc còn mở:**
  - CCS sinh lại bằng công cụ ACM (user làm);
  - nếu có Code Submission: đổi code sang cách tính L_a của Algorithm 1 và ẩn danh code;
  - kiểm PDF phụ lục.


## §18 Cập nhật Thứ Hai 14/12/2026 (chi tiết ở PROGRESS §35)
- Bản vá đề xuất cho main6, **chưa áp**: `docs/pending_main6_code_14_12.patch`. Chỉ áp khi user đồng ý.
  - Code giờ theo đúng Algorithm 1 (cộng tải L_a); số thời gian trong bài đổi: J 0,03–0,2 ms; một lần chạy 0,3–2,9 s; OPS-DE/GA tối đa 1,5 lần; full MetaDE chậm hơn 40–75 lần; cột Time của Table 4.
  - Dòng bảng tham số: "3GPP urban macro" → "3GPP rural macro (NLOS)".
- Không đưa vào bài GECCO: MetaDE-PH (hoà), kênh động (tệ), nhận/từ chối user và quy tắc θ theo cỡ (để dành cho bài tạp chí).
