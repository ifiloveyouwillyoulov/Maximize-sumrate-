# Meta-DE Research — Mã nguồn MATLAB / Octave (`matlab` branch)

Nhánh `matlab` này lưu trữ bộ mã nguồn **MATLAB / GNU Octave** của dự án tối ưu hoá liên kết người dùng và điều khiển công suất cho mạng Cell-Free Massive MIMO Vệ tinh–Mặt đất.

> **Lưu ý:** Toàn bộ các thực nghiệm mở rộng từ `PROGRESS §12` trở đi (bao gồm **OPS-DE**, L-SHADE, 21 cỡ mạng `S1` + `S1-small` và bản thảo bài báo GECCO '27 `main6.tex`) được phát triển trên bản **Python** ở nhánh [`main`](../../tree/main).

---

## 1. Cấu trúc thư mục

```text
matlab/                     Bộ code MATLAB khôi phục & dựng lại đầy đủ (chạy độc lập, tương thích Octave)
  ├── startup.m             Thêm toàn bộ thư mục con vào path (chạy đầu tiên)
  ├── README_matlab.md      Ghi chú chi tiết nguồn gốc từng hàm (Recovered vs NEW)
  ├── Algorithms/           GA, HGA, IDE, PSO, SDE, RandomSearch, ExhaustiveSearch, PDE, MetaDE, MetaDE_WithTransfer
  ├── Functions/            Biểu thức tốc độ dạng đóng, Monte-Carlo, Energy Efficiency, QoS, Geomean, Backhaul
  ├── Helpers/              Sinh kênh truyền (generatechannel), toán tử lai ghép/đột biến/chọn lọc, shim normrnd/unifrnd
  ├── Demo_*.m              Các kịch bản kiểm chứng Monte-Carlo, hội tụ Sum-Rate / EE, Landscape Stability
  └── Quick_Test_*.m        Kiểm tra nhanh toàn bộ pipeline trong vài giây

orginal_code_source/        Mã nguồn MATLAB gốc (GECCO '24 / luận văn trước khi dựng lại) giữ nguyên để đối chiếu
```

## 2. Cách chạy (MATLAB hoặc GNU Octave, không cần Toolbox)

Mở MATLAB hoặc Octave, chuyển vào thư mục `matlab/` và chạy:

```matlab
cd matlab
startup                              % nạp Algorithms/, Functions/, Helpers/ vào path
Quick_Test_Convergence               % kiểm tra nhanh GA, HGA, MetaDE (~vài giây)
Quick_Test_NewObjectives             % kiểm tra các hàm mục tiêu mở rộng (QoS, Geomean, Backhaul)
Demo_MonteCarloClosedForm_Letter     % kiểm chứng biểu thức tốc độ dạng đóng so với Monte-Carlo
Demo_Convergence_Rate                % hội tụ bài toán Sum-Rate
Demo_Convergence_EE                  % hội tụ bài toán Energy Efficiency
```
