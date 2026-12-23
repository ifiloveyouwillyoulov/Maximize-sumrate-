# 26_metade_ph — MetaDE chạy dài dần (Thứ Hai 14/12/2026)

Hướng tương lai mục 4. Chi tiết và kết luận: PROGRESS §35.5.

- Code: `metade/alg/Alg_MetaDE_PH.py` (chặng 30/90/300 thế hệ; 364.800 lượt), `metade/scenario/Scenario_MetaDEPH_14_12.py`, `metade/scenario/Report_MetaDEPH_14_12.py`.
- Lệnh: `cd python && OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_MetaDEPH_14_12 FAMILY M K`, rồi `python3 -m metade.scenario.Report_MetaDEPH_14_12`.
- File: `<family>/S1_M*_K*.npz` gồm `ph` (20 điểm cuối), `theta` (20 × 6), `time` (s). `REPORT.md` / `REPORT.json` là bảng so sánh.
- So với: full MetaDE đã lưu (`fresh`, seed+50), OPS-DE (θ̂ của main6), GA/HGA ở 6.020 lượt; 20 kênh test 8100–8119; Wilcoxon theo cỡ, 0,05.
- Kết quả: hoà full MetaDE ở cả 7 cỡ. Ở 100/300 đạt sàn 8/20 kênh so với 2/20 của full MetaDE, nhưng không có ý nghĩa thống kê. Không hơn OPS-DE.
