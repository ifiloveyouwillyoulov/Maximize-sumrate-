# Yêu cầu nộp bài GECCO 2027

Tra 26/11/2026 từ [Call for Papers](https://gecco-2027.sigevo.org/Call+for+Papers),
[Tracks](https://gecco-2027.sigevo.org/Tracks),
[ACM template](https://www.acm.org/publications/article-templates).
🆕 = quy định mới 2027. ⚠️ = chỗ bài ta đang thiếu.

---

## 1. Mốc thời gian

Hội nghị: **Kraków, Ba Lan, 12–16/07/2027**, chỉ trực tiếp.

| Việc | Hạn |
|---|---|
| **Abstract** (bắt buộc trước, bài full) | **18/01/2027** |
| **Nộp bài** (full và poster) | **25/01/2027** |
| Thông báo | 19/03/2027 |
| Camera-ready | 09/04/2027 |
| Đăng ký tác giả | 10/05/2027 |

Hai hạn tháng 1 ghi rõ **non-extensible**. Không nộp abstract ngày 18/01 thì
không được nộp bài ngày 25/01.

---

## 2. Loại bài và số trang

| | Abstract | Trang | Kỷ yếu |
|---|---|---|---|
| **Full paper** | 200 từ | **8, KHÔNG tính refs** | Main Proceedings |
| Poster-only | — | 4, **TÍNH CẢ refs** | Companion Proceedings |

- Bài full trượt vẫn có thể được nhận làm poster; poster **không có trần tỉ lệ nhận**
- Trần tỉ lệ nhận bài full: **≤ CEILING(40 % × số bài nộp vào track)**
- Nội dung quá 8 trang → **supplementary material**, không nhồi vào bài
- Full paper **không giới hạn số tài liệu tham khảo**

---

## 3. Định dạng — căn lề, khổ giấy, font

Dùng **ACM Primary Article Template (`acmart`)**. ACM nói nguyên văn:

> *"Fonts used in the template cannot be substituted; **margin adjustments are
> not allowed**."*
>
> *"Please do not modify the 'acmart' template or attempt to override its
> definitions. **Changing the column and page margins, changing line spacing,
> and the like are not permitted.**"*

Lớp `acmart` đã đặt sẵn khổ giấy, lề, cột, cỡ chữ, giãn dòng. **Không được đụng
vào bất kỳ thông số nào.** Thừa trang thì **cắt chữ**, không có cách khác.

Cấm cụ thể: `geometry`, `fullpage`, `parskip` · đổi cỡ chữ hay `\baselineskip` ·
`\vspace{-...}` quanh hình/bảng/tiêu đề · đổi font (`lmodern`, `ltimes`) ·
nạp tay `hyperref`, `fontenc` · `\section*` · dùng `\\` để ngắt đoạn (phải dùng
một dòng trống) · thêm số trang / header / footer.

| Thông số | Giá trị |
|---|---|
| Khổ giấy | **US Letter 8,5 × 11 inch** (`pdfinfo` → 612 × 792 pts) |
| File PDF | ≤ 25 MB · Supplementary ≤ 10 MB |

### Dòng `\documentclass` — theo GECCO, không theo ACM

⚠️ **Hai nguồn mâu thuẫn nhau.** Trang ACM hướng dẫn chung nói bản nộp phản
biện phải **một cột**, `\documentclass[manuscript, anonymous, review]{acmart}`.
Nhưng CFP của GECCO 2027 ghi rõ phải dùng:

```latex
\documentclass[dvipsnames, format=sigconf, anonymous=true, review=true]{acmart}
```

Trang ACM cũng ghi *"Consult your conference submission page for further
details"* → **theo GECCO**, tức hai cột `sigconf`.

**Camera-ready:** bỏ `anonymous`, `review`; thêm `\acmConference`, `\acmYear`,
`\acmDOI`, `\acmISBN` (ACM cấp sau khi ký rights form). Nguồn nộp qua **TAPS**,
hệ thống tự sinh PDF và HTML5.

### ⚠️ Gói LaTeX — ACM có danh sách duyệt

> *"If your article is prepared with a LaTeX package that is not on this list,
> **it will be returned for correction**."*

**Đã nằm sẵn trong `acmart`, KHÔNG được nạp lại:**

```
amsmath, array, booktabs, caption, fancyvrb, graphicx,
hypdoc, libertine, longtable, newtxmath, tabularx, zi4
```

**Gói thuật toán được duyệt:** `algorithm`, `algorithmic`, `algorithm2e`,
`listings`. **`algpseudocode` KHÔNG có trong danh sách.**

### ⚠️ Không được tự định nghĩa lệnh

> *"Authors should also refrain from defining their own LaTeX commands with the
> `\newcommand` command, as these will also generate a validation error."*

Dùng tạm khi đang soạn thì được, nhưng **phải khai triển hết trước khi nộp
camera-ready**.

### Ngân sách chữ

ACM công bố bảng quy đổi (chưa tính hình, bảng, refs):

| Số từ | Số trang hai cột |
|---|---|
| 4.000 | 5 |
| **7.000** | **8** |
| 8.000 | 9 |

→ Bài 8 trang ≈ **7.000 từ** nếu không có hình. Mỗi hình chiếm chỗ của khoảng
250–400 từ.

### Quy định về tác giả (camera-ready)

- Tên **đầy đủ**, không viết tắt: *"Donald E. Knuth"*, không *"D. E. Knuth"*
- **Mỗi tác giả một `\author{}` riêng, một `\email{}` riêng** — gộp là lỗi
- Bắt buộc có `\institution`, `\city`, `\country`
- Thêm `\renewcommand{\shortauthors}{...}` sau khối `\author` cuối cùng
- Tên/cơ quan/email phải **khớp với rights form**

### Các khối bắt buộc khác

- Acknowledgments phải dùng `\begin{acks}...\end{acks}`, **không phải**
  `\section{}`
- `\bibliographystyle{ACM-Reference-Format}` + `\bibliography{...}` đặt **sau**
  mục cuối / acks, **trước** phụ lục
- Phụ lục đặt **sau** tài liệu tham khảo, mở bằng `\appendix`
- Khối *"Author's Addresses"* và *"ACM Reference Format"* là bắt buộc, **không
  được tắt** ở bản camera-ready

Lấy template: [Overleaf gallery](https://www.overleaf.com/latex/templates/acm-conference-proceedings-primary-article-template/wbvnghjbzwpc) → **Open as Template**.
(Phiên bản `acmart` các nguồn ghi khác nhau: ACM 06/2025, Overleaf v2.19 — lấy
bản mới nhất trên Overleaf.)

## 4. Bắt buộc ở trang 1

**CCS Concepts** và **Keywords** — bắt buộc với mọi bài **từ 3 trang trở lên**.

Sinh từ công cụ CCS tại **<https://dl.acm.org/ccs/ccs.cfm>**: chọn descriptor,
gán mức ưu tiên, bấm **"view CCS TeX Code"**, chép nguyên khối `CCSXML` +
`\ccsdesc` vào bài.

⚠️ Concept trong bài **phải khớp** với concept chọn trên trang nộp bài.

Kiểu trích dẫn mặc định của ACM là **numbered** — đúng cho GECCO. (Chỉ SIGGRAPH
và SIGPLAN dùng author-year.)

---

## 5. Ẩn danh (double-blind, bắt buộc)

- Không tên, cơ quan, email — **kể cả metadata PDF**
- **Bỏ Acknowledgments và thông tin tài trợ** (thêm lại ở camera-ready)
- Tự trích dẫn ở **ngôi thứ ba**: *"Smith et al. showed [12]"*, không bao giờ
  *"our previous work [12]"*
- Không link repo/dataset lộ danh tính → dùng mirror ẩn danh
- Không đường dẫn file, tên người dùng, tên trường trong hình, code listing,
  supplementary, hay comment LaTeX

---

## 6. Hình và bảng

- Hình xuất **PDF vector**; nếu raster thì **300–600 dpi**, tránh JPEG
- matplotlib: `pdf.fonttype = 42`, `ps.fonttype = 42` — **font Type 3 không đạt
  chuẩn ACM**
- Nét kẻ **≥ 0,5 pt**, màu đen; làm phẳng transparency
- **Phải đọc được khi in đen trắng.** ACM ghi rõ: *"It is NOT safe to encode
  information using only variations in color"* — ghép màu với kiểu nét hoặc ký
  hiệu điểm. Công cụ ACM gợi ý: [ColorBrewer](http://colorbrewer2.org/),
  [ACE](http://daprlab.com/ace/)
- **Cả `figure` lẫn `table` phải có `\Description{...}`** (alt-text cho trình
  đọc màn hình)
- Bảng dùng `booktabs`, **không kẻ dọc**
- Không tràn lề cột; hình/bảng rộng dùng `figure*` / `table*`
- **Caption: TRÊN bảng, DƯỚI hình**

⚠️ **Bài ta hiện có 0 hình.** Bài GECCO thường 5–8 hình. Chưa đưa hình nào vào
là đúng kế hoạch, nhưng phải tính vào ngân sách trang từ bây giờ.

---

## 7. Tài liệu tham khảo

- Style **`ACM-Reference-Format`** đi kèm template, không thay
- **Có DOI** — ACM in ra và có kiểm
- Ưu tiên bản xuất bản hơn preprint arXiv
- Bảo vệ chữ hoa: `title = {A {GECCO} Study of {Pareto} Fronts}`
- **Dọn tay** entry xuất từ Google Scholar / ACM DL (sai tên hội nghị, thiếu
  trang, lặp trường)

---

## 8. Thực nghiệm và thống kê

| Yêu cầu | Ta |
|---|---|
| **≥ 30 lần chạy độc lập** mỗi cấu hình | ⚠️ đang **1 seed/kênh** |
| **Trung vị + IQR**, không phải trung bình ± SD | ⚠️ một số bảng dùng trung bình |
| Kiểm định **phi tham số**: Mann–Whitney (độc lập), **Wilcoxon signed-rank** (cặp), Friedman + hậu kiểm (nhiều thuật toán) | ✅ |
| **Hiệu chỉnh đa so sánh** Holm hoặc Bonferroni, ghi rõ dùng cái nào | ⚠️ **chưa có** |
| **Effect size** $A_{12}$ hoặc Cliff's delta, báo cùng p-value | ⚠️ **chưa có** |
| **Cùng ngân sách**, đếm bằng **số lần gọi hàm mục tiêu** | ✅ |
| **Tune baseline** ngang phương pháp đề xuất, mô tả cách tune | ⚠️ 21 cấu hình LHD chỉ có ở setup cũ 400 km² (§7). Ở 15 km², GA/HGA để mặc định (quyết định 20/11/2026). Ghi chú Thứ Năm 26/11/2026 |

> Baseline không được tune là **lý do phổ biến nhất** khiến bài GECCO trượt vì
> lý do thực nghiệm.

Hình thường dùng: đường hội tụ **trung vị + dải IQR** (không phải trung bình ±
thanh sai số), box plot giá trị cuối, critical difference diagram.

---

## 9. 🆕 Nộp code và khai báo AI

**Code.** Bài mà code là phần trung tâm của kết quả **phải kèm code chạy
được** để ban tổ chức kiểm tái lập. Không chấm chất lượng code. **Code cũng
phải ẩn danh.**

**AI.** Bốn quy định:

1. AI hỗ trợ **nghiên cứu** (viết code, thiết kế/phân tích thí nghiệm, sinh
   kết quả hoặc hình liên quan đến kết luận) → khai chi tiết trong **Methods**
2. AI hỗ trợ **viết** → khai trong **Acknowledgments**, nêu tên công cụ
3. AI **không được đứng tên tác giả**; tác giả chịu trách nhiệm toàn bộ
4. **Sinh văn bản hàng loạt bị cấm**, đặc biệt ở related work. **Tài liệu tham
   khảo bịa hoặc trích sai ngữ cảnh → desk reject**

Prompt injection → desk reject.

---

## 10. Nộp trùng, arXiv, phí

- **Cấm** nộp đồng thời nơi khác; **cấm** nộp bài đã xuất bản
- **arXiv được phép** — ngoại lệ nêu đích danh
- Quét chống đạo văn toàn bộ
- **Open Access 100 %.** Nếu cơ quan trong **ACM Open** → miễn phí (~76 % bài
  ACM). Nếu không: **APC 500 USD** (thành viên ACM/SIG) hoặc **750 USD**
  ⚠️ Kiểm HUST có trong ACM Open không, trước khi nộp.

**Nếu được nhận:** nộp camera-ready đúng hạn, đăng ký ≥ 1 tác giả trước
10/05/2027, **dự và trình bày trực tiếp**.

---

## 11. Track

14 track: BBSR 🆕, CS, ECOM, EML, EMO, ENUM, GA, GECH, GP, L4EC 🆕, NE, RWA,
SI, THEORY. Nộp vào **đúng một**. Chọn sai → desk reject hoặc chuyển track.

**Ta có hai đóng góp**, và chúng trỏ về hai track khác nhau:

| Đóng góp | Track hợp |
|---|---|
| **Mô hình bài toán**: thay geometric mean của GECCO '24 bằng **sum-rate + sàn cứng** để không user nào bị bỏ lại | RWA |
| **Thuật toán**: Guarded MetaDE, tái dùng θ giữa các instance | **L4EC** |

**RWA:** mô tả track đòi ứng dụng **"newly modelled"** và nói thẳng không nhận
bài dùng bài toán đã công bố, cũng không khuyến khích dùng ứng dụng *"merely to
promote a novel evolutionary algorithm"*. Điểm yếu của ta: **mô hình hệ thống**
(kênh, rate) lấy từ bài đã xuất bản. Điểm mạnh: **hàm mục tiêu và ràng buộc là
mới** — sàn cứng neo vào ITU-R M.2410 chưa ai dùng trên hệ này. Nộp RWA được,
nhưng phải viết sao cho rõ rằng *bài toán* mới, không chỉ *thuật toán* mới.

**L4EC:** scope liệt kê thẳng *"parameter tuning, parameter control, dynamic
algorithm selection/configuration"* — đúng Guarded MetaDE. Không có điều kiện
"newly modelled" nào. **An toàn hơn.**

Quyết định này đổi **phần mở đầu** (nửa trang), không đổi phần 2–6.

---

## 12. Bị loại thẳng (desk reject)

Vượt trang · nộp trùng · lạc đề · không hợp track đã nộp và từ chối chuyển mà
không rút · vi phạm ẩn danh · sai template (trả lại sửa) · 🆕 sinh văn bản hàng
loạt bằng AI · 🆕 tài liệu tham khảo bịa · 🆕 prompt injection.

---

## 13. Checklist trước khi nộp

- [ ] Đã nộp abstract trước **18/01/2027**
- [ ] 8 trang không tính refs; abstract ≤ 200 từ
- [ ] CCS + Keywords ở trang 1, khớp với trang nộp bài
- [ ] `anonymous=true, review=true` còn nguyên; qua hết checklist §5
- [ ] `pdffonts paper.pdf`: cột `emb` toàn `yes`, **không Type 3**
- [ ] `pdfinfo paper.pdf`: **612 × 792 pts**
- [ ] Không số trang/header/footer; không tràn lề; không dòng goá
- [ ] Mọi hình có `\Description`, đọc được khi in đen trắng
- [ ] Không còn `??` hay `[?]`
- [ ] PDF < 25 MB, supplementary < 10 MB
- [ ] 🆕 Code chạy được, đã ẩn danh
- [ ] 🆕 Khai báo AI: nghiên cứu → Methods; viết → Acknowledgments
- [ ] Track đúng

---

## 14. Trạng thái bài ta

| Mục | |
|---|---|
| 1 Introduction | ✅ |
| 2 Related Work | ⬜ |
| 3 Preliminaries & Problem Formulation | ✅ |
| 4 Proposed Method | ✅ (⚠️ số liệu, xem dưới) |
| 5 Experimental | ⬜ |
| 6 Conclusion | ⬜ |
| Hình | **0** — chưa đưa vào, đúng kế hoạch |

### Lỗi tuân thủ đã sửa trong `main3.tex` (26/11/2026)

| | Lỗi | Đã làm |
|---|---|---|
| 1 | nạp lại `amsmath` — đã có sẵn trong `acmart` | bỏ |
| 2 | nạp lại `booktabs` — đã có sẵn | bỏ |
| 3 | dùng `algpseudocode` — **không nằm trong danh sách duyệt** | đổi sang `algorithmic`, viết lại khối Algorithm 1 |
| 4 | 9 `\newcommand` tự định nghĩa | giữ tạm, đã ghi WARNING trong file; **phải khai triển trước camera-ready** |

### Còn phải làm

- ✅ (Thứ Bảy 28/11/2026) **Bản nháp duy nhất còn lại là `main6.tex`**, viết theo `PAPER_ONLY.md`. `main2–5.tex` đã xoá (chuyển vào Thùng rác). Các ghi chú bên dưới là lịch sử.
- ✅ (Thứ Năm 26/11/2026) **Đã viết `main4.tex`**: mục 1–4 theo V1/HMT (6.020 calls,
  tỉ số 60,6, hoà vốn từ kênh thứ 6). Đã bỏ race và Mệnh đề thời gian; DE/MetaDE
  chuyển sang §3. `main3.tex` (V0) giữ để đối chiếu. Các bước tiếp: biên dịch thử
  trên Overleaf; sinh lại khối CCS; đặt Hình 1–2; chốt tên phương pháp; viết §5–6
  sau khi duyệt kết luận §32–33. Ở §11, "Guarded MetaDE" nay đổi thành HMT.
- Thống kê: thiếu **≥30 lần chạy**, **hiệu chỉnh đa so sánh**, **effect size**
  (§8)
- Hình: 0/5–8. Mỗi hình chiếm chỗ ~250–400 từ trong ngân sách 7.000 từ
- Kiểm HUST có trong **ACM Open** không (§10)
- Chốt track (§11)

---

*Giới hạn kỹ thuật (25 MB, 10 MB) theo hướng dẫn những năm gần đây; kiểm lại
trên trang nộp bài khi hệ thống mở. Trang hướng dẫn LaTeX của ACM ghi `acmart`
2.08/06-2024, trang template ACM ghi 06/2025, Overleaf ghi v2.19 — dùng bản
Overleaf.*
