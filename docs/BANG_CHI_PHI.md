# Bảng chi phí — trả lời "thêm tính năng thì phải tốn hơn chứ?"

> **⚠ Kiểm tra Thứ Năm 26/11/2026, 20:10 — CHƯA cập nhật.** Sửa lần cuối Thứ Hai 26/10/2026. Bảng dưới là của guard cũ: k = 5, 8.500 calls, tỉ số 42,95. Guard V1 (PROGRESS §33):
> - online 6.020 calls mỗi kênh, tỉ số với fresh 365.040 / 6.020 ≈ 60,6;
> - offline 1.825.200 + 150.500 = 1.975.700 calls, một lần cho mỗi (M, K);
> - hoà vốn so với chạy fresh từ kênh thứ 6.
>
> Danh sách đầy đủ: `docs/KIEM_TRA_TAI_LIEU.md`.

Hình: `results/00_slide_figures/fig_percall.png` (sinh bởi
`Demo_SlideFigures.build_percall()`, đọc file, không gõ tay số nào).

---

## 1. Bảng công thức

Đơn vị: **mọi thứ chia cho $\tau_f$**, nên không còn giây, không còn máy.

| Ký hiệu | Công thức | Nghĩa | Vào đâu |
|---|---|---|---|
| $\tau_f$ | — | chấm điểm một ứng viên | `Alg_PDE.py:120` `obj_func(trial)` |
| $\tau_{op}$ | $\tau_{op}(D,n,\theta)$ | DE đẻ ra ứng viên đó | `Alg_PDE.py:107–119` |
| $\tau_{ctrl}$ | — | phần điều khiển, **ngoài** vòng lặp | guard: một `argmax` trên $k=5$ |
| $\alpha$ | $\tau_{op}/\tau_f$ | giá toán tử, không thứ nguyên | |
| $\gamma$ | $\tau_{ctrl}/\tau_f$ | giá điều khiển, không thứ nguyên | |

$$T=\tau_f\big[\,{\rm FE}\,(1+\alpha)+\gamma\,\big]$$

$$\frac{T_{\rm fresh}}{T_{\rm guard}}=\frac{{\rm FE}_f(1+\alpha)+\gamma}{{\rm FE}_g(1+\alpha')+\gamma'}$$

$\tau_f$ **triệt tiêu**. Chỉ còn FE và hai hệ số không thứ nguyên.

---

## 2. Bảng số — chạy xong điền vào

Nguồn: `results/08_cost_and_resource/compute_cost_sumrate.json` (Demo_ComputeCost)
và `ctrl_cost.json` (Demo_CtrlCost).

| | Fresh Evolver | Guard k=5 | Tỉ số |
|---|---|---|---|
| $\tau_f$ (µs) | 35,60 | 35,54 | **1,002** — cùng hàm mục tiêu |
| $\alpha=\tau_{op}/\tau_f$ | 0,638 | 0,659 | **1,033** |
| $1+\alpha$ | 1,638 | 1,659 | **1,013** |
| $\gamma=\tau_{ctrl}/\tau_f$ | — | *(chạy Demo_CtrlCost)* | — |
| **FE / kênh** | **365.040** | **8.500** | **42,95** |
| $T/\tau_f$ | 597.936 | 14.102 | **42,40** |

**Đọc bảng:** ba dòng đầu đều ≈ 1. Chỉ dòng FE là 43. Đó là toàn bộ câu chuyện.

---

## 3. Cận cho mọi máy, mọi θ

$\theta$ có phần rời rạc hữu hạn: $b_l,b_r,d_n\in\{1..4\}$, $c_s\in\{1..3\}$ →
**192 nhánh code**. $CR$ liên tục nhưng chỉ đổi độ dài vòng lặp lai ghép mũ,
đơn điệu → quét $CR\in\{0,1\}$ là bao trọn → **384 điểm đo**.

$$\alpha,\alpha'\in[\alpha_{\min},\alpha_{\max}]
\;\Longrightarrow\;
\frac{T_{\rm fresh}}{T_{\rm guard}}\ \ge\ \frac{{\rm FE}_f}{{\rm FE}_g}\cdot
\frac{1+\alpha_{\min}}{1+\alpha_{\max}}$$

Không phải ước lượng thống kê — là **quét vét cạn** toàn bộ nhánh code khả dĩ.

---

## 4. Vì sao $\alpha'\approx\alpha$ — bốn dòng

1. $\tau_{op}=\tau_{op}(D,n,\theta)$ — `generations` không vào, nó là vòng ngoài.
2. Fresh và guard truyền **cùng** $D=120$, $n=20$, `jitter=0.0` vào **cùng** `run_pde`.
3. → chênh lệch chỉ có thể đến từ $\theta$.
4. $\Theta_{\rm guard}\subseteq\operatorname{decode}(\Theta_{\rm fresh})$ — thư viện
   **chính là đầu ra** của fresh (`Alg_MetaDE_Paper.py:85` →
   `Demo_ConvergenceEqualChannels.py:65,99` → `Demo_ComputeCost.py:74`).
   Cùng θ thì $\alpha'=\alpha$ **đồng nhất**.

---

## 5. Phải chạy

```bash
python3 -m metade.demo.Demo_CtrlCost     # ~30 s, sinh op_cost_grid.json + ctrl_cost.json
python3 run_all.py figs                  # vẽ lại, nay có fig_percall.png
```

`Demo_CtrlCost` tồn tại vì `Demo_ComputeCost` gộp $\tau_{op}\!\cdot\!{\rm FE}+\tau_{ctrl}$
thành một cục (`Demo_ComputeCost.py:102`), không tách được $\tau_{ctrl}$.

> **Lưu ý về luận văn §4.3.2:** phương trình (10) hiện ghi
> $\tau_{ctrl}=20\,875$ ns và $T_{\rm guard}=2{,}05$ s. **Không có artefact nào
> trong repo sinh ra hai số đó**, và 2,05 s mâu thuẫn với 0,50 s/kênh ở bảng
> ngay trên. Chạy `Demo_CtrlCost` rồi thay bằng số thật, hoặc bỏ (10) — lập luận
> không cần nó.
