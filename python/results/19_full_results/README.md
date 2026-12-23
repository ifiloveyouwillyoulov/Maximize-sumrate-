# 19_full_results — mọi kết quả hiện có, dạng hình (Thứ Bảy 05/12/2026)

Sum-rate có sàn 4,5 Mbps. Bài 1: OPS-DE vs GA/HGA (cấu hình gốc) vs full MetaDE, mọi thuật toán cùng 6.020 lượt gọi mỗi kênh (GA/HGA đọc ở thế hệ 300; kênh mới từ `Diag_EqualBudget_Unseen_01_12`). Bài 2: full MetaDE (365.040) vs GA/HGA (8.500). Cả hai mô hình nhiễu (`assoc`, `full`). Hình không có chữ giải thích bên trong; chú thích nằm dưới mỗi hình trong `ALL_RESULTS.pdf`.

Lệnh (trong `python/`):
```
python3 -m metade.scenario.Plot_FullResults collect
METADE_INTERFERENCE=all python3 -m metade.scenario.Plot_FullResults collect
python3 -m metade.scenario.Plot_FullResults plot
python3 -m metade.scenario.Plot_FullResults book
```

| File | Nội dung |
|---|---|
| `ALL_RESULTS.pdf` | 15 hình, mỗi trang một hình + chú thích |
| `fig_wtl_all` | thắng/hoà/thua trên 21 cỡ, mọi phép so, hai mô hình |
| `fig_p1_floor_{test,new}_{assoc,full}` | bài 1, số kênh đạt sàn từng cỡ |
| `fig_p1_a12_test_{assoc,full}` | bài 1, A12 của OPS-DE từng cỡ |
| `fig_p1_gain_{assoc,full}` | bài 1, % tổng tốc độ trên kênh cùng đạt sàn |
| `fig_p2_floor_*`, `fig_p2_a12_*`, `fig_p2_gain_*` | bài 2, như trên cho full MetaDE vs GA/HGA |
| `data_associated.json`, `data_all.json` | điểm từng kênh dùng để vẽ |
