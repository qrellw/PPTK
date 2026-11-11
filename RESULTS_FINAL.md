# KẾT QUẢ CUỐI — bản đã sửa theo phản biện (vòng 5)

Sinh ra bởi `model_final.ipynb` + `extra_stats.py` + `sens_train.py`.
Môi trường: Python 3.12.10 · scikit-learn 1.9.1 · xgboost 3.4.1 · pandas 3.0.6 · scipy 1.18.1 · numpy 2.5.3.
Mọi bước ngẫu nhiên dùng seed 42.

> **Lưu ý về tập tính toán:** các chỉ số trong mục 3, 4, 5 dưới đây tính trên **tập huấn luyện (n = 242)**.
> Các chỉ số trong mục 1, 2 tính trên **tập kiểm tra (n = 61)**.

---

## 1. Kết quả trên tập kiểm tra (n = 61: 28 bệnh / 33 khoẻ)

| Chỉ số | LR (C = 2) | CI 95% | XGB (depth 1, 50 cây, lr 0,10) | CI 95% |
|---|---|---|---|---|
| Accuracy | 85,25 % | [77,01; 93,44] | **88,52 %** | [80,33; 95,12] |
| Precision | 80,65 % | [69,70; 92,86] | **86,21 %** | [75,74; 96,43] |
| Recall | 89,29 % | [78,57; 100,0] | 89,29 % | [78,57; 100,0] |
| Specificity | 81,82 % | [66,67; 93,94] | **87,88 %** | [75,76; 96,97] |
| F1 | 84,75 % | [75,47; 93,10] | **87,72 %** | [79,25; 94,95] |
| ROC-AUC | **0,9567** | [0,9004; 0,9968] | 0,9443 | [0,8799; 0,9892] |
| Brier | **0,0847** | [0,0449; 0,1294] | 0,1086 | [0,0746; 0,1462] |
| ECE (5 khoảng phân vị) | 0,1045 | [0,0579; 0,1637] | **0,0857** | [0,0695; 0,1876] |

Ma trận nhầm lẫn: LR `[[27, 6], [3, 25]]` · XGB `[[29, 4], [3, 25]]`

## 2. Kiểm định so sánh (quy ước LR − XGB)

| Kiểm định | Kết quả |
|---|---|
| McNemar chính xác | b = 3, c = 1, **p = 0,6250** |
| DeLong (AUC) | z = +0,8813, **p = 0,3782** |
| Bootstrap chênh Accuracy | trung bình −3,17 pp, CI [−9,84; +3,28]; chênh điểm −3,28 pp |
| Bootstrap chênh ROC-AUC | +1,18 pp, CI [−1,52; +4,49] |
| Bootstrap ΔF1 | −2,85 pp [−8,67; +2,91] |
| Bootstrap ΔROC-AUC | +1,18 pp [−1,52; +4,49] |
| **Bootstrap ΔBrier** | **−0,0240 [−0,0462; −0,0015] — CI không chứa 0** |
| Bootstrap chênh Recall | 0,00 pp (cả hai cùng bỏ sót 3/28 ca) |

→ Không phát hiện khác biệt có ý nghĩa ở cả ba phép kiểm định.

## 3. Độ ổn định

| Phương pháp | LR | XGB |
|---|---|---|
| Nested CV (vòng ngoài 10-fold × 2, vòng trong 5-fold) | **0,8868 ± 0,0757** | 0,8860 ± 0,0742 |

Hiệu số +0,0008; Wilcoxon p = 0,936 (chỉ nên đọc mô tả vì các fold chồng lấn).
ROC-AUC test (0,9567 / 0,9443) cao hơn nested khoảng 0,07 → tập kiểm tra 61 bản ghi có thể đã lạc quan.

## 4. Vai trò của RPP (tập huấn luyện, n = 242)

| | Giá trị |
|---|---|
| RPP nhóm không bệnh (n = 131) | 20.419 ± 3.555 |
| RPP nhóm có bệnh (n = 111) | 18.692 ± 4.165 (thấp hơn) |
| Shapiro–Wilk | nhóm 0: p = 0,153 · nhóm 1: p = 0,0021 |
| Welch t-test | t = −3,435, p = 0,0007 |
| Mann–Whitney | U = 5224, p = 0,0002 |
| Cohen's d | **−0,446** (trung bình) |
| Rank-biserial | −0,281 (nhỏ đến trung bình) |
| VIF | **RPP 111,2** · trestbps 51,4 · thalach 65,2 · **16 biến còn lại < 5** |

**Tương quan (chỉ 5 biến liên tục; Holm trên 5 phép):**

| Biến | Pearson r | Holm p | Spearman ρ |
|---|---|---|---|
| thalach | +0,736 | < 0,001 | +0,720 |
| trestbps | +0,647 | < 0,001 | +0,607 |
| oldpeak | −0,145 | 0,073 | −0,223 |
| chol | +0,087 | 0,177 | +0,077 |
| age | −0,109 | 0,181 (p thô 0,090) | −0,093 |

cp, thal, restecg bị loại vì là biến phân loại không có thứ tự tự nhiên.

**Sức mạnh đơn biến (giải thích chiều của RPP):**

| Biến | ROC-AUC đơn biến | Cohen's d |
|---|---|---|
| thalach | **0,7373** | −0,889 |
| RPP | 0,6407 | −0,446 |
| trestbps | 0,5724 | +0,273 |

## 5. Ablation (CV 5-fold × 3, tham số cố định, tập huấn luyện)

| Cấu hình | LR | XGB | Δ so với đầy đủ (LR; XGB) | CI 95% của Δ |
|---|---|---|---|---|
| Đầy đủ | 0,9008 | 0,8958 | — | — |
| Bỏ RPP | 0,9012 | 0,8958 | +0,0005; 0,0000 | [−0,0017; +0,0046] |
| Chỉ giữ RPP | 0,8971 | 0,9008 | −0,0036; +0,0050 | [−0,0218; +0,0140]; [−0,0071; +0,0212] |
| Tương tác z(trestbps)×z(thalach) | 0,8956 | 0,8955 | −0,0052; −0,0002 | [−0,0198; 0,0000] |
| log(RPP) | 0,9004 | 0,8958 | −0,0003; 0,0000 | [−0,0035; +0,0040] |

Cột XGB trùng ở bốn dòng vì cây bất biến với biến đổi đơn điệu (log) và RPP không được chọn làm điểm chia.

## 6. Độ nhạy của phép nội suy (tập huấn luyện)

| Cách xử lý | LR | XGB | Chênh so với KNN |
|---|---|---|---|
| KNN k = 5 | 0,9008 | 0,8958 | — |
| Trung vị | 0,9007 | 0,8949 | −0,0001; −0,0009 |
| Bỏ bản ghi khuyết | 0,9000 | 0,8938 | −0,0007; −0,0019 |

Mức thay đổi lớn nhất: **0,002** (phương án bỏ bản ghi, XGB); với hai phương án nội suy là **0,0009**.
Phương án bỏ bản ghi làm thay đổi chính tập đánh giá nên chỉ nên xem là tham khảo.

**Kiểm tra riêng ảnh hưởng của việc chưa chuẩn hoá:** chuẩn hoá MinMax toàn bộ 13 biến trước khi nội suy
rồi đưa về thang gốc → ROC-AUC đổi **+0,0004** (LR, p = 0,258) và **0,0000** (XGB).

## 7. Siêu tham số

| Mô hình | Lưới | Chọn | CV AUC |
|---|---|---|---|
| LR | C ∈ {0,05 … 10} | C = 2 | 0,9079 |
| XGB | 48 tổ hợp (3 độ sâu × 4 số cây × 4 tốc độ học) | depth 1 · 50 cây · lr 0,10 | 0,8995 |

AUC tốt nhất theo độ sâu: **0,8995 (sâu 1) · 0,8934 (sâu 2) · 0,8785 (sâu 3)**.

## 8. Hệ số và mức quan trọng

**LR (W; OR):** `thal_7.0` 1,295; 3,65 · `ca` 1,193; 3,30 · `sex` 1,180; 3,25 · `cp_4.0` 1,117; 3,05 ·
`slope_2.0` 0,874; 2,40

**XGB gain:** `thal_7.0` 0,234 · `cp_4.0` 0,196 · `ca` 0,156 · `exang` 0,107 · `oldpeak` 0,083 · **RPP = 0**

## 9. Kết luận

1. Không phát hiện mô hình nào vượt trội: ba kiểm định đều không bác bỏ H₀; nested CV chênh 0,0008.
2. Recall bằng nhau 89,29 % nhưng cận dưới CI là 78,57 % → độ nhạy thực có thể thấp hơn.
3. RPP khác biệt rõ giữa hai nhóm (d = −0,446) nhưng không thêm thông tin khi đã có thalach và
   trestbps; phần lớn tín hiệu của RPP đến từ thalach (AUC đơn biến 0,7373 so với 0,6407).
4. Chiều của RPP **ngược** với [10] vì [10] đo lúc nhập viện trên bệnh nhân hội chứng vành cấp.
5. Giới hạn: một lần chia 61 bản ghi, ngưỡng 0,5; Cleveland là quần thể chụp mạch chứ không phải
   sàng lọc; gộp nhãn 1–4; không có kiểm chứng ngoài; ECE rất nhiễu.
