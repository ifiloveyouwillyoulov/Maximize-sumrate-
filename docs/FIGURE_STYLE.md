# Kiểu hình chuẩn — "phiên bản hình mới" (05/11/2026)

Khi được yêu cầu **"sửa theo phiên bản hình mới"**, hãy làm theo đúng file này, không cần
hỏi lại. Hình mẫu: `python/results/00_slide_figures/fig_sumrate_convergence_gen.png`.

Code dùng chung: `BW`, `BW_ORDER` và `bw_plot(ax, x, y, arm, logx=False)` trong
`python/metade/demo/Demo_SlideFigures.py`. Mọi hình mới hoặc hình sửa lại đều vẽ đường
bằng `bw_plot`, không tự đặt màu hay nét riêng.

## Quy tắc

1. **Mỗi thuật toán có một màu và một ký hiệu cố định ở mọi hình**, để in đen trắng vẫn
   phân biệt được:

   | Thuật toán | Nhãn chú thích | Màu | Nét | Ký hiệu |
   |---|---|---|---|---|
   | Fresh MetaDE | `MetaDE, fresh Evolver` | navy `#0A2D5E` | liền, dày 2,4 | không có |
   | Guard k=5 | `Guarded transfer, k = 5` | đỏ `#C8102E` | liền, dày 2,4 | ★ đặc |
   | GA | `GA` | xám `#6B7583` | liền, dày 1,9 | ▲ đặc |
   | HGA | `HGA` | xám đậm `#5B6B7C` | liền, dày 1,9 | ○ rỗng (lõi trắng) |

   Các biến thể guard của PROGRESS §33 (24/11/2026), trong `BW`, ngoài `BW_ORDER`:

   | Thuật toán | Nhãn | Màu | Nét | Ký hiệu |
   |---|---|---|---|---|
   | Guard V1 | `Guard V1` | đỏ sẫm `#8B0A1E` | liền, dày 2,2 | ■ đặc |
   | Guard V2 | `Guard V2` | cam `#E07B00` | liền, dày 2,2 | ◆ đặc |
   | Guard V4 | `Guard V4` | tím `#7B3FA0` | liền, dày 2,2 | ▼ đặc |

   Trong các hình này, guard cũ (V0) giữ ★ đỏ, nhãn `Guard V0 (race)`. Fresh là đường tham chiếu nét đứt, vì fresh chạy tới 365.040 calls. Chú thích đặt dưới trục, vì nằm trong trục sẽ che đường GA/HGA ở các ô có sàn.

2. **Mọi đường đều là nét liền.** Khác nhau ở ký hiệu, không dùng nét đứt để phân biệt.
3. **Ký hiệu cách đều theo trục**: 0,3 decade một ký hiệu trên trục log, 30 điểm một ký
   hiệu trên trục tuyến tính. Ký hiệu của các đường đặt lệch nhau để không chồng lên nhau
   (`bw_plot` tự làm việc này).
4. **Chú thích chỉ ghi tên**, không ghi số calls. Thứ tự: MetaDE, Guard, GA, HGA. Đặt ở
   góc dưới phải, có khung.
5. **Mỗi hình một panel.** Không ghép panel cột equal budget vào cạnh hình hội tụ.
6. Hình theo từng kênh (ít điểm): `bw_plot(..., every_point=True)` đặt ký hiệu ở mọi điểm,
   thu nhỏ ký hiệu và đặt ○ của HGA lên trên ★ để không bị che. Đường tham chiếu (sàn
   3 Mbps, trường hợp không có sàn) được phép là nét đứt/chấm và đưa vào chú thích.
7. **Không có chữ chú thích trong vùng vẽ** (không annotate, không mũi tên, không dòng kiểu
   "stops at 8,500 calls"). Lời giải thích để ở bullet của slide. Điểm đánh dấu riêng (ví dụ
   điểm Guard dừng ở 8.500 calls) chỉ là ★ lớn màu đỏ, **không dùng chấm tròn**, vì chấm tròn
   dễ nhầm với ○ của HGA.
8. Giữ font Times/serif, lưới ngang nhạt và bỏ khung trên/phải như các hình slide khác
   (`_frame`).

## Hình đã theo kiểu này

| File | Trục x | Lệnh vẽ lại (trong `python/`) |
|---|---|---|
| `fig_sumrate_convergence_gen.png` | executor generation | `python3 -m metade.demo.Demo_SlideFigures sumrate_convergence_gen` |
| `fig_sumrate_convergence.png` | objective calls (log) | `python3 -m metade.demo.Demo_SlideFigures sumrate_convergence` |
| `fig_guard_budget.png` | objective calls (log) | `python3 -m metade.demo.Demo_SlideFigures guard_budget` |
| `fig_minrate.png` (panel phải; panel trái là cột, không có đường) | channel realization | `python3 -m metade.demo.Demo_SlideFigures` (vẽ lại cả bộ hình cũ) |
| `fig_minrate45.png` (sàn 4,5 Mbps) | channel realization | `python3 -m metade.demo.Demo_SlideFigures minrate45` |
| `fig_minrate45_convergence.png`, `fig_minrate_convergence.png` (Guard so với GA/HGA đã tune) | executor generation | `python3 -m metade.demo.Demo_SlideFigures minrate_convergence` |
| `results/15_guard_variants/<kịch bản>/figs_convergence/M<MMM>_K<KKK>_sumrate_convergence.png` (24/11/2026) | objective calls | `python3 -m metade.scenario.Plot_GuardVariants all` |

Lưu ý: chạy `python3 -m metade.demo.Demo_SlideFigures` mà không có đối số chỉ vẽ lại các hình
cũ (`fig_sumrate`, `fig_minrate`, `fig_cost`, `fig_blind_loss`, `fig_race_regret`), chưa theo
kiểu này (trừ `fig_minrate`) và không gồm ba hình đầu ở bảng trên. Khi đổi một hình cũ sang kiểu này, thêm nó vào bảng trên.
