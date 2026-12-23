# Thuật toán của các biến thể guard V0–V6 (PROGRESS §33)

Viết ngày 24/11/2026. Code: `python/metade/scenario/Scenario_GuardVariants.py` (biến thể, kênh đích cũ),
`Scenario_GuardHoldout.py` (kênh mới, θ ô lân cận), `Plot_GuardVariants.py` (hình),
`Report_GuardVariants.py` (bảng số `NUMERICAL_RESULTS.md`).

- Bổ sung Thứ Tư 25/11/2026: lưu đồ chuẩn của V1 ở `figs_algorithms/5_V1_flowchart.png`.
- Bổ sung Thứ Năm 26/11/2026: tập trung V1. Mọi thứ về V2/V4 gom ở `V2_V4_ARCHIVE.md`.

## 0. Sơ đồ (thêm 24/11/2026)

```
 OFFLINE (1 lần cho mỗi cấu hình M/K)
   5 kênh nguồn h1..h5
     │
     ▼
   ① MetaDE gốc trên từng kênh (Evolver tiến hoá θ, đúng bài báo)
     ├──► 5 θ* tốt nhất ................ = THƯ VIỆN (5 θ)
     └──► 5 × 12 θ quần thể cuối ....... = POOL (~60 θ, gồm thư viện)
   ② Chấm điểm: mỗi θ ứng viên chạy DE 300 thế hệ trên cả 5 kênh nguồn,
      xếp hạng trên từng kênh, lấy thứ hạng trung bình
   ③ Giữ θ #1 (V1, V2) hoặc θ #1, #2 (V4)
                     │ θ đã chọn sẵn
                     ▼
 ONLINE (mỗi kênh mới): chạy DE với θ đã chọn → nghiệm

 V0 (cũ): online, 5 θ thư viện đua 30 thế hệ → θ dẫn đầu chạy tiếp   (chọn sai vì đo quá sớm)

 V1: chấm 5 θ thư viện → θ#1 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 300 thế hệ        6.020 calls
 V2: chấm ~60 θ pool   → θ#1 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 300 thế hệ        6.020 calls
 V4: chấm ~60 θ pool   → θ#1 ━━━━━━━━━━━━━┓
                         θ#2 ━━━━━━━━━━━━━┻ thế hệ 150: giữ θ tốt hơn ━━━━ 300  9.040 calls
                         (trả về nghiệm tốt nhất của cả hai nhánh)
```

## 1. Bài toán và ký hiệu

- Một kịch bản = một cặp (M AP, K user), cùng vệ tinh, diện tích, path loss và hàm mục tiêu.
- Gene = [x_sat (K×S) | x_ap (K×M) | p (K)], độ dài D = K(M + 2). Phần nhị phân được giải mã bằng ngưỡng.
- θ = [F, CR, bl, br, dn, cs] là bộ tham số của executor DE (PDE), với khoảng giá trị theo bài báo MetaDE:
  - F, CR ∈ [0, 1];
  - bl, br ∈ {rand, best, pbest, current};
  - dn ∈ {1, 2, 3, 4};
  - cs ∈ {bin, exp, arith}.
- `E(θ, h, T)` = chạy PDE với θ trên kênh h, quần thể 20, T thế hệ. Trả về đường best-so-far.
  - Chi phí: 20 + 20·T lần gọi hàm mục tiêu. T = 300 cho 6.020 calls.
  - Executor dùng seed = seed kênh + 7000.
- Kênh nguồn: seed 8000–8004. Kênh đích: 8100–8119. Kênh mới (kiểm tra a): 8200–8219.

## 2. Phần chung của mọi biến thể: MetaDE gốc (offline)

Với mỗi kênh nguồn h_s (s = 1..5), chạy MetaDE đúng bài báo (Chen, Feng, Cheng, TEVC 2025; `Alg_MetaDE_Paper.py`):
- Evolver DE/rand/1/bin tiến hoá quần thể 12 θ trong 20 vòng.
- Mỗi θ được chấm bằng `E(θ, h_s, 60)`, one-shot: mọi executor bắt đầu từ cùng quần thể đầu.
- Vòng cuối có power-up: executor chạy 5 × 60 = 300 thế hệ.
- Chi phí: 365.040 calls mỗi kênh, tổng 1.825.200 calls cho 5 kênh.

Đầu ra:
- **Thư viện L** = {θ\*_1, …, θ\*_5}: θ tốt nhất của mỗi lần Evolver.
- **Quần thể cuối P_s** (12 θ mỗi kênh). Gộp L ∪ P_1 ∪ … ∪ P_5 rồi bỏ θ trùng, được **pool C** khoảng 60 θ. Thư viện đứng đầu pool.

Phần này không đổi so với MetaDE. Ràng buộc của user (22/11/2026) yêu cầu giữ nguyên Evolver, executor PDE, không gian θ, one-shot và power-up.

## 3. Khung tổng quát của guard mới

Offline, một lần cho mỗi (M, K):
1. Lập tập ứng viên C (thư viện L, hoặc cả pool).
2. Chấm mỗi θ ∈ C ở **đúng tầm triển khai**: v(θ, s) = giá trị cuối của `E(θ, h_s, 300)` trên từng kênh nguồn s.
3. Xếp hạng θ trên từng kênh nguồn, rồi lấy thứ hạng trung bình trên 5 kênh. Hoà thì lấy giá trị trung bình cao hơn.
4. Giữ n θ đứng đầu.

Online, cho mỗi kênh mới h:
- n = 1: chạy `E(θ_1, h, 300)`.
- n > 1: successive halving.
  - Mọi θ còn lại chạy song song đến thế hệ g.
  - Tại g, loại θ có best-so-far thấp nhất, cho đến khi còn 1 θ; θ đó chạy tiếp đến 300.
- Trả về nghiệm tốt nhất mà mọi nhánh từng thấy (B4).

Vì sao sửa ở đây: chẩn đoán §32 cho thấy chọn θ là khâu hỏng.
- Cuộc đua 30 thế hệ của guard cũ chọn đúng θ tốt nhất chỉ 3,1/20 lần (0–7, cả 17 ô), còn ngẫu nhiên là 4/20.
- Spearman giữa thứ hạng ở thế hệ 30 và thế hệ 300 (trung bình mỗi ô) nằm trong khoảng −0,67 đến +0,48, âm ở 10/17 ô.
- *(Sửa Thứ Năm 26/11/2026: số cũ 3,5/20 và −0,67…+0,20 chỉ tính trên 8/17 ô.)*
- Thứ hạng ở thế hệ 300 trên kênh nguồn dự báo tốt thứ hạng trên kênh đích: Spearman +0,7 đến +1,0 ở phần lớn các ô.

## 4. Từng biến thể

| | Tập ứng viên C | Cách xếp hạng offline | n | Mốc loại g | Calls online | Calls offline thêm |
|---|---|---|---|---|---|---|
| **V0** guard cũ | L (5 θ) | không xếp hạng | 5 | 30, giữ θ dẫn đầu | 8.500 | 0 |
| **V1** lib5-src | L (5 θ) | thứ hạng TB ở 300 thế hệ trên 5 kênh nguồn | 1 | — | 6.020 | 25 × 6.020 = 150.500 |
| **V2** pool-src | pool (~60 θ) | như V1 | 1 | — | 6.020 | ~60 × 5 × 6.020 ≈ 1,8 triệu |
| **V3** pool-frace | pool | F-Race (Friedman + ngưỡng kiểu Nemenyi), bắt đầu loại từ kênh nguồn thứ 3 | 1 | — | 6.020 | ít hơn V2 0–4 % |
| **V4** top2-150 | pool | như V2 | 2 | 150 | 9.040 | như V2 |
| **V5** top3-60-150 | pool | như V2 | 3 | 60 và 150 | 10.260 | như V2 |
| **V6** top3-guarded | pool | như V2 | 3 | 60 và 150, nhưng kết quả online chỉ được lật thứ tự offline khi hơn trên 2 % | 10.260 | như V2 |

Cách tính calls online:
- V0: 5 θ × 20 × 31 + 20 × 270 = 8.500.
- V4: 2 × 20 × 151 + 20 × 150 = 9.040.
- V5, V6: 3 × 20 × 61 + 2 × 20 × 90 + 20 × 150 = 10.260.

### V0 — guard cũ (đối chứng)
```
offline:  L = {θ*_1..θ*_5}  (MetaDE trên 5 kênh nguồn)
online:   chạy cả 5 θ trên kênh h đến thế hệ 30
          θ_lead = θ có best-so-far cao nhất ở thế hệ 30
          θ_lead chạy tiếp đến 300; trả về nghiệm tốt nhất đã thấy
```

### V1 — chọn trong thư viện theo kênh nguồn, không đua
```
offline:  với mỗi θ ∈ L, mỗi kênh nguồn s: v(θ,s) = E(θ, h_s, 300)[-1]
          θ_1 = argmin_θ  mean_s rank_s(θ)          (rank 1 = tốt nhất)
online:   E(θ_1, h, 300)
```
- Đây là bản sửa nhỏ nhất: chỉ thay cuộc đua bằng một phép chọn offline.
- V1 đã được ghi trong kế hoạch §33 (22/11) trước khi chạy, nên không bị nghi chọn sau khi xem kết quả.
- θ được chọn ổn định: bỏ 2/5 kênh nguồn thì θ giữ nguyên ở 10/10 tổ hợp tại 8/17 ô; kém ổn định ở 10/10, 50/100 và 60/125.

### V2 — chọn trong cả pool Evolver
```
offline:  như V1 nhưng θ chạy trên pool C (~60 θ)
online:   E(θ_1, h, 300)
```
- Lý do: θ\* được Evolver chọn theo kết quả ở 60 thế hệ (lệch tầm, §28).
- Trong quần thể cuối có những θ chạy tốt hơn ở 300 thế hệ. Phần lớn top-3 của pool không phải θ\* của thư viện.
- Rủi ro: 60 ứng viên sát nhau mà chỉ có 5 kênh nguồn, nên dễ chọn trúng θ thắng nhờ may. Bỏ 2/5 kênh nguồn thì θ được chọn đổi ở 6/17 ô (chỉ giữ nguyên 1–5/10 tổ hợp).

### V3 — như V2, xếp hạng bằng F-Race
```
offline:  duyệt kênh nguồn lần lượt; từ kênh thứ 3, nếu Friedman p < 0,05 thì loại
          θ có thứ hạng TB kém hơn θ tốt nhất quá ngưỡng CD (studentized range)
          θ_1 = θ còn lại có thứ hạng TB tốt nhất
online:   E(θ_1, h, 300)
```
Mục đích là tiết kiệm calls offline. Thực tế chỉ tiết kiệm 0–4 % và kết quả không khác V2.

### V4 — 2 θ đầu, giữ θ tốt hơn ở thế hệ 150
```
offline:  như V2, lấy θ_1, θ_2
online:   chạy θ_1 và θ_2 đến thế hệ 150
          giữ θ có best-so-far cao hơn ở thế hệ 150, chạy tiếp đến 300
          trả về nghiệm tốt nhất của cả hai nhánh
```
- θ_2 là dự phòng khi V2 chọn trúng θ "may".
- Thế hệ 150 được chọn vì thứ hạng ở đây đã khá tin cậy (Spearman với thế hệ 300 là +0,55 đến +0,76), trong khi ở thế hệ 30 thì không.
- Cái giá: 9.040 calls, hơn GA/HGA 6 %. Nửa đầu lên chậm vì hai θ chia ngân sách.

### V5 — 3 θ đầu, loại ở 60 và 150
```
online:   θ_1..θ_3 đến thế hệ 60 → bỏ θ kém nhất; 2 θ còn lại đến 150 → bỏ θ kém hơn;
          θ cuối chạy đến 300; trả về nghiệm tốt nhất mọi nhánh
```
Cắt ở thế hệ 60 làm mất θ tốt ở 30/30, 50/70 và 70/70, vì thứ hạng đo sớm không đáng tin.

### V6 — như V5, có ngưỡng 2 %
Khi loại, một θ kém hơn trong xếp hạng offline chỉ được giữ lại thay một θ tốt hơn offline nếu nó dẫn trên 2 % (tương đối). Mục đích là để thứ hạng offline (đo ở tầm dài) thắng nhiễu online. Kết quả gần như V5.

## 5. Hai kiểm tra độ chắc (chỉ V1, V2, V4)

- **(a) Kênh mới:** θ đã chọn giữ nguyên. Chạy trên 20 kênh seed 8200–8219, chưa dùng ở bất kỳ đâu. GA/HGA chạy lại trên chính các kênh này. Không chạy fresh.
- **(b) θ ô lân cận:** dùng θ mà V1 / V2 chọn ở 2 ô gần nhất theo khoảng cách (log M, log K) cho kênh đích của ô đang xét. So với GA/HGA và với θ ô đó tự chọn.

## 6. Thuộc nhóm nào trong ràng buộc MetaDE

Mọi biến thể chỉ đổi những phần "được sửa" (PROGRESS §33):
- cách chọn θ từ thư viện cho kênh đích (V0 → V1, V3, V4–V6);
- cách lập thư viện từ các θ Evolver tìm được (V2–V6 dùng cả quần thể cuối).

Không biến thể nào đổi Evolver, executor PDE, không gian θ hay khoảng của θ. Không biến thể nào thêm toán tử GA hoặc gieo hạt giống toàn 1.

Kết quả số: `NUMERICAL_RESULTS.md`. Kết luận chờ user duyệt.
