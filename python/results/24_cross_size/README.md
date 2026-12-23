# 24_cross_size — θ cho một cỡ mạng chưa từng chọn (Chủ Nhật 14/12/2026)

Hướng tương lai, mục 3 (PROGRESS §35.3). Câu hỏi: cỡ mạng mới có cần bước chọn θ của OPS-DE không? Bước chọn tốn Φ_sel ≈ 1,98 triệu lượt mỗi cỡ.

| File | Nội dung |
|---|---|
| `step1_nearest.md/.json` | θ̂ của một trong hai cỡ gần nhất (dữ liệu `cross.npz` có sẵn) so với θ̂ riêng, GA, HGA, full MetaDE; 20 kênh test |
| `step2_loso.md/.json` | Bỏ ra một cỡ: θ lấy từ 20 cỡ còn lại theo quy tắc `median` hoặc `trend`; 20 kênh test |
| `step3_unseen.md` | Hai quy tắc trên 20 kênh mới (8200–8219) |
| `<family>/S1_M*_K*.npz` | `thetas` (2 × 6), `final` (2 × 20), `rules`; `_unseen.npz` là kênh mới |

Chạy:
- `python3 -m metade.scenario.Scenario_CrossSize_14_12 FAMILY M K [unseen]`
- `python3 -m metade.scenario.Report_CrossSize_14_12` (bước 1)
- `step2()` / `step3()` trong cùng module.

**Kết quả (thắng/hoà/thua, Wilcoxon từng cỡ):**

| | S1 test vs GA / HGA | S1 unseen vs GA / HGA | S1 vs θ̂ riêng (test / unseen) | Đạt sàn (test / unseen, /420) |
|---|---|---|---|---|
| θ̂ riêng (OPS-DE) | 11/6/0, 10/7/0 | 14/3/0, 14/3/0 | — | 346 / 353 |
| `trend` | **14/3/0, 14/3/0** | **13/4/0, 15/2/0** | 4/10/3, 2/12/3 | 332 / 343 |
| `median` | 9/8/0, 9/8/0 | 9/8/0, 13/4/0 | 1/9/7, 1/11/5 | 334 / 337 |
| θ̂ cỡ gần nhất (34 cặp) | 22/12/0, 25/9/0 | — | 4/26/4 | — |

S1-small: cả hai quy tắc thắng GA/HGA 4/0/0 ở cả hai bộ kênh.

**Quy tắc `trend`** (khớp trên 21 cỡ):
- F = −0,095 ln(A·U) + 1,070 (cắt về [0, 1]), Cr = 0,31;
- vector gốc rand, vector đích pbest, 3 vector hiệu, lai ghép nhị thức;
- tương quan F với ln(A·U) là −0,78.

**Đọc:**
- Quy tắc một dòng không tốn lượt chọn nào ở cỡ mới và không thua GA/HGA ở cỡ nào (42 lần kiểm: 21 cỡ × 2 bộ kênh).
- Nó đạt sàn ít hơn θ̂ riêng 10–14 kênh.
- Nó vẫn cần θ̂ của các cỡ khác để khớp đường thẳng.
- Một θ chung (`median`) kém hơn hẳn: thua θ̂ riêng ở 5–7 cỡ.
