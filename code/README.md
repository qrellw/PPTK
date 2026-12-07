# Code tái lập báo cáo

Báo cáo: *Dự đoán bệnh mạch vành: vai trò của chỉ số huyết động RPP và so sánh các mô hình học máy*

## Môi trường

| Thành phần | Phiên bản dùng khi chạy |
|---|---|
| Python | 3.12.10 |
| scikit-learn | 1.9.1 |
| xgboost | 3.4.1 |
| pandas | 3.0.6 |
| scipy | 1.18.1 |
| numpy | 2.5.3 |
| python-docx | dùng cho phần dựng báo cáo |

Cài đặt:

```bash
pip install -r requirements.txt
```

Mọi bước có yếu tố ngẫu nhiên dùng `random_state = 42`.

## Dữ liệu

`../Book1.xlsx` — bộ dữ liệu Cleveland gốc, 303 dòng × 14 cột.

Quy ước: cột `target` được nhị phân hoá (`target > 0`), ký tự `?` đổi thành `NaN`.

## Thứ tự chạy

### 1. Sinh toàn bộ số liệu chính

```bash
python build_notebook_v2.py
```

Tạo và thực thi `model_final.ipynb` (38 cell). Notebook sinh ra:

- bảng hiệu năng trên tập kiểm tra (Bảng 4 của báo cáo)
- khoảng tin cậy bootstrap 1.000 lần
- kiểm định McNemar, DeLong
- kiểm định chéo lồng
- hệ số hồi quy và gain của XGBoost
- các file `final_table_*.csv`

### 2. Các phân tích bổ sung

| Script | Sinh ra |
|---|---|
| `extra_stats.py` | VIF, tương quan Holm, ECE kèm CI, AUC theo từng độ sâu |
| `delta_and_scale.py` | Hiệu số từng chỉ số (Accuracy, F1, ROC-AUC, Brier) kèm CI; kiểm tra KNN trên dữ liệu đã chuẩn hoá |
| `sens_train.py` | Độ nhạy của phép nội suy, tính trên tập huấn luyện |
| `no_imaging.py` | Cấu hình bỏ hai đặc trưng hình ảnh (ca, thal) — mục III.H |
| `sensitivity_rpp.py` | Thực nghiệm đối chứng vai trò RPP |
| `check_recall_tuning.py` | Khảo sát ngưỡng và tinh chỉnh theo Recall |

### 3. Vẽ hình

```bash
python fig_regen.py
```

Sinh 4 hình dùng trong báo cáo: `final_01a_confusion.png`, `final_01b_roc_pr.png`,
`final_03_calibration.png`, `final_05_feature_importance.png`.

Hình dùng dấu phẩy thập phân và nhãn tiếng Việt.

### 4. Dựng báo cáo

```bash
python build_report.py     # dựng toàn bộ văn bản, bảng, hình
python build_final.py      # lắp bản cuối: bảng/hình trải rộng + công thức
```

`build_report.py` sinh `_build_report.docx` với đầy đủ 6 phần, 6 bảng, 4 hình, 17 tài liệu.

`build_final.py` xử lý bố cục cuối: mỗi bảng và mỗi cặp hình nằm trong một section
một cột để trải rộng hết trang; công thức (4), (6), (7) cũng được đưa ra full chiều
rộng; đồng thời áp ba chỉnh sửa văn bản (cách trích [10], [11], đoạn so sánh cách đo RPP).

## Hạn chế đã biết

`build_final.py` đọc file đầu vào `[pptk]report_backup_12trang.docx` — đây là bản báo
cáo đã được chỉnh tay (bố cục 1 cột, tiêu đề, tên tác giả). File này **không còn trong
repo**, nên `build_final.py` hiện không chạy lại được nếu thiếu nó.

Muốn dựng lại từ đầu: chạy `build_report.py` để có bản gốc, rồi chỉnh tay phần tiêu đề
theo mẫu, sau đó chạy `build_final.py`.

## Cấu trúc thư mục

```
code/    các script của quy trình cuối
old/     các script trung gian (patch văn bản, thử bố cục) — giữ để tra lịch sử
```

Thư mục `old/` gồm các bước đã dùng để sửa báo cáo qua từng vòng phản biện
(`patch3.py` … `patch13.py`) và các phương án bố cục đã thử (`variant_*.py`,
`build_wide*.py`). Không cần chạy lại để tái lập kết quả.
