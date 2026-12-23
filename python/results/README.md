# results/ — chỉ mục

Mỗi file được xếp vào một thư mục theo tên của nó, do `result_path()` trong
`metade/demo/common.py` quyết định (bảng `RESULT_GROUPS`). Code đọc và ghi đều đi
qua hàm này, nên lần chạy sau tự rơi đúng chỗ. File có tên không khớp bảng sẽ vào `misc/`.

| Thư mục | Nội dung | Script | PROGRESS |
|---|---|---|---|
| `00_slide_figures/` | (Thứ Bảy 13/12/2026: đã chuyển vào Thùng rác, vẽ lại được bằng `run_all.py figs`) Mọi `fig_*.png`, tức hình nhúng vào deck | `run_all.py figs` (`Demo_SlideFigures`), cùng `Demo_ComputeCost` và `Demo_ResourceProof` | §16–20, §24 |
| `01_model_validation/` | Kiểm chứng closed-form bằng Monte Carlo (kết nối toàn phần; **thêm Thứ Năm 26/11/2026: kết nối từng phần, 2 mô hình nhiễu**), baseline probe | `Demo_MonteCarloClosedForm_Letter`, `Demo_MonteCarloPartial`, `Demo_BaselineProbe` | §5, §33 |
| `02_thesis_metade_convergence/` | Hội tụ sum-rate và EE của MetaDE **bản luận văn**, có cả trục FE (`*_fe.png`) và thử nghiệm `current` (đã loại) | `Demo_Convergence_Rate/EE`, `Plot_Convergence_FE`, `Demo_Convergence_Rate_Current` | §5, §11, §15 |
| `03_blind_transfer/` | Mất mát khi transfer θ\* mù (sum-rate, EE) và landscape cũ | `Demo_BlindTransferLoss`, `Demo_LandscapeStability` | §12, §13.1 |
| `04_transfer_guard_ablation/` | Ablation guard (đua k θ\*), guard trên trục calls | `Demo_TransferGuard`, `Demo_GuardEqualBudget` | §13.2, §18 |
| `05_paper_metade_equal_budget/` | MetaDE đúng bài báo so với GA/HGA và bản luận văn, cùng ngân sách | `Demo_PaperMetaDE` | §14 |
| `06_full_pipeline_new_channels/` | Pipeline đầy đủ trên kênh mới 3100+, gồm `equal_channels_*` (thư viện θ) và hội tụ guard k=5 | `Demo_FullPipeline`, `Demo_ConvergenceEqualChannels`, `Demo_Convergence_Rate_Guard` | §14, §16, §19 |
| `07_tuned_ga_hga/` | GA/HGA đã tune: sum-rate và sàn 3 Mbps | `Demo_Convergence_Rate_Tuned`, `Demo_Convergence_MinRate` | §23, §25 |
| `08_cost_and_resource/` | Chi phí CPU, lưới c_op, chứng minh tài nguyên kiểu COCO | `Demo_ComputeCost`, `Demo_ResourceProof` | §20, §24 |
| `09_other_objectives/` | P3–P5 (QoS, GeoMean, BackhaulCap…). Hiện **trống** vì chưa chạy | `Demo_Convergence_NewObjective*` | §8.1 |
| `10_scenario_users/` | 1 vệ tinh, 10/15 AP, K = 10…200 user. Mỗi scenario một folder `S1_M<M>_K<K>/` (bảng + 2 hình riêng); `scaled_generations/` = thế hệ tăng theo gene. Có README riêng | `metade/scenario/Scenario_Grid`, `Scenario_GridScaled` | §27 |
| `11_diagnose_metade/` | Chẩn đoán vì sao MetaDE yếu ở K lớn (10 AP, K = 50/100/200): độ sâu của fresh, gieo all-ones / DE nhị phân, horizon của θ (thư viện long). Mỗi K một folder (bảng + 3 hình riêng). Có README riêng | `metade/scenario/Scenario_Diagnose`, `run_diagnose.sh` | §28 |
| `12_floor_itu/` | Sàn rate theo chuẩn 4,5 Mbps (ITU-R M.2410): nguồn trích dẫn, phân tích khả thi, README và log. Dữ liệu nằm ở `06_` (`full_pipeline_sumrate_minrate45.*`) và `07_` (`convergence_minrate45*`, `ga_tuning_minrate45.json`) | `Demo_FullPipeline sumrate_minrate45`, `Demo_Convergence_MinRate sumrate_minrate45` | §29 |
| `13_paper_scale/` | Quy mô các bài tham chiếu (M/K = 10/10, 30/24, 30/60, 50/70) × hai path loss AP (UMa @ 20 GHz kế thừa, UMi của GECCO '26) × hai objective (`sumrate/`, `floor45/` = sàn 4,5 Mbps); bảng kiểu phục vụ từng user và số kênh khả thi | `Scenario_PaperScale <M> <K> <uma\|umi> [floor45]`, `run_paper_scale.sh [floor45]` | §31 |
| `14_paper_area/` | Diện tích theo các bài báo (15 km², TAES '25 / TCOM '26) thay cho 20 × 20 km²; N/K = 30/24, 30/60, 50/70, 70/50, 50/100, 70/150; sum-rate có sàn cứng 4,5 Mbps; GA/HGA mặc định | `Scenario_PaperArea <M> <K> [floor45]`, `run_paper_area.sh [floor45]` | §32 |
| `15_guard_variants/` | Guard: siết thư viện θ và cách chọn θ (V0–V6), kiểm tra kênh mới và θ ô lân cận; trên §32 (`floor45/`) và §27 (`users400_sumrate/`) — PROGRESS §33 (23–26/11/2026). Từ 26/11 tập trung V1; V2/V4 lưu ở `V2_V4_ARCHIVE.md` |
| `16_paper/` | Số liệu và hình cho bài GECCO `main6.tex`: thắng/hoà/thua theo Wilcoxon từng cỡ (từ 30/11 không Holm; bảng Holm giữ để tham khảo), A12, so trực tiếp HMT–Pool, số kênh trượt sàn, horizon mismatch; 6 hình PDF (chép sang `figures/` ở gốc). Không chạy tối ưu mới (Thứ Bảy 28/11/2026) | `metade.scenario.Report_Paper`; `SELECTION_CHECK.md` (Chủ Nhật 06/12/2026: hạng của θ được chọn trên kênh test) từ `metade.scenario.Check_Selection_06_12` | §32, §33 |
| `17_full_interference/` | **Xong (Thứ Ba 01/12/2026).** Toàn bộ §32–§34 làm lại với mô hình nhiễu đầy đủ (mỗi user tới mọi trạm thu, `METADE_INTERFERENCE=all`); cùng cấu trúc con (`14_paper_area/`, `15_guard_variants/`, `10_scenario_users/`, `16_paper/`). Không thay số trong main6 | `metade.scenario.run_pending_30_11` | §34 (30/11) |
| `20_system_view/` | Lời giải (tốc độ từng user, vệ tinh/AP, công suất, thời gian) của OPS-DE, GA, HGA ở 6.020 lượt trên 20 kênh test, 21 cỡ; fig_box, fig_time, fig_cdf, bảng hệ thống (Chủ Nhật 06/12/2026; bảng đã vào main6 `tab:system`) | `metade.scenario.Scenario_SystemView`, `Report_SystemView` | PROGRESS 06/12 |
| `21_baselines/` | Mốc đơn giản trên 20 kênh test × 21 cỡ: nối hết + công suất tối đa, tìm kiếm ngẫu nhiên 6.020 lượt; hình độ nhạy 5 θ (`fig_sens`), `fig_floor_base`, `BASELINES.md` (Chủ Nhật 06/12/2026; chưa vào main6) | `metade.scenario.Scenario_Baselines_06_12`, `Report_Extra_06_12` | PROGRESS 06/12 (tối) |
| `22_classic_de/` | DE gốc (Storn & Price, DE/rand/1/bin, F 0,5, CR 0,9), 6.020 lượt, cùng quần thể đầu với OPS-DE; 20 kênh test + 20 unseen × 21 cỡ; `CLASSIC_DE.md` (Thứ Tư 09/12/2026; đã vào main6) | `metade.scenario.Scenario_ClassicDE_09_12`, `Report_ClassicDE_09_12` | PROGRESS 09/12 (tối) |
| `23_lshade/` | L-SHADE (Tanabe & Fukunaga 2014, quần thể 20→4), 6.020 lượt, cùng quần thể đầu với OPS-DE; 20 kênh test + 20 unseen × 21 cỡ; `LSHADE.md` (Thứ Năm 10/12/2026; đã vào main6) | `metade.alg.Alg_LSHADE`, `metade.scenario.Scenario_LSHADE_10_12`, `Report_LSHADE_10_12` | PROGRESS 10/12 (tối) |
| `24_cross_size/` | Hướng tương lai mục 3 (Chủ Nhật 14/12/2026): θ cho cỡ mạng chưa từng chọn — θ̂ cỡ gần nhất, quy tắc `median` / `trend` (F theo ln(A·U)), bỏ-một-cỡ, kênh test + kênh mới. `trend` không thua GA/HGA ở cỡ nào | `metade.scenario.Scenario_CrossSize_14_12`, `Report_CrossSize_14_12` | PROGRESS §35.3 |
| `17_full_interference/25_admission/` | Hướng tương lai mục 2 (14/12/2026): nhận/từ chối user dưới nhiễu đầy đủ (`admission45`), 6 phương pháp × 21 cỡ; OPS-DE thắng GA 18/3/0, HGA 20/1/0 | `metade.scenario.Scenario_Admission_14_12`, `Report_Admission_14_12` | PROGRESS §35.4 |
| `26_metade_ph/` | Hướng tương lai mục 4 (14/12/2026): MetaDE chạy dài dần (30 → 90 → 300 thế hệ) so với full MetaDE cùng ngân sách; hoà 0/7/0 | `metade.alg.Alg_MetaDE_PH`, `metade.scenario.Scenario_MetaDEPH_14_12` | PROGRESS §35.5 |
| `27_dynamic/` | Hướng tương lai mục 5 (14/12/2026): kênh đổi theo thời gian (10 khung × 30 s); khởi động ấm thuần TỆ, giữ 2 lời giải cũ + 18 ngẫu nhiên giúp ít | `metade.scenario.Scenario_Dynamic_14_12`, `Scenario_DynamicMix_14_12` | PROGRESS §35.6 |
| `18_paper2_metade_vs_ga/` | Bài 2 (01/12/2026): full MetaDE so với GA/HGA, sàn 4,5 Mbps, 25 cỡ, hai mô hình nhiễu (`mvg_assoc.json`, `mvg_all.json`). Gom từ dữ liệu có sẵn | `metade.scenario.Report_MetaDEvsGA` | PAPER2_METADE_VS_GA.md |
| `19_full_results/` | Mọi kết quả hiện có dạng hình (05/12/2026): bài 1 cùng 6.020 lượt, bài 2, hai mô hình nhiễu; `ALL_RESULTS.pdf` gộp 15 hình có chú thích | `metade.scenario.Plot_FullResults` | PROGRESS 05/12 |
| `logs_30_11/` | Log từng job của đợt chạy 30/11 (20 km², GA/HGA tinh chỉnh + 10 lần lặp ở `15_guard_variants/<họ>/robustness/`, nhiễu đầy đủ); `runner.log` ghi job xong/hỏng | `metade.scenario.run_pending_30_11` | 30/11 |

Các file `.npz` và `.json` là dữ liệu gốc. File `.png` vẽ lại được từ chúng.
