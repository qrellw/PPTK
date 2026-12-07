"""Áp phản biện vòng 3 vào build_report.py (chỉ sửa chữ, không đổi số)."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:70]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- I. câu dẫn bố cục: thêm mục C và F ----------
rep('"Phần còn lại của báo cáo gồm ba mục. Mục II trình bày dữ liệu, quy trình tiền xử lý, hai mô "\n'
    '     "hình học máy và phương pháp đánh giá. Mục III trình bày kết quả, các kiểm định thống kê và "',
    '"Phần còn lại của báo cáo gồm ba mục. Mục II trình bày dữ liệu, quy trình tiền xử lý, chỉ số RPP, "\n'
    '     "hai mô hình học máy, phương pháp đánh giá và cách tái lập. Mục III trình bày kết quả, các kiểm định thống kê và "')

# ---------- A. dẫn nguồn dữ liệu ----------
rep('para("Nghiên cứu sử dụng bộ dữ liệu bệnh tim Cleveland do Đại học California, Irvine công bố "\n'
    '     "trên kho dữ liệu UCI. Bộ dữ liệu gồm 303 bệnh nhân độc lập,',
    'para("Nghiên cứu sử dụng bộ dữ liệu bệnh tim Cleveland do Đại học California, Irvine công bố "\n'
    '     "trên kho dữ liệu UCI [12]. Bộ dữ liệu gồm 303 bệnh nhân độc lập,')

# ---------- B3. ghi chú KNN chạy trên dữ liệu chưa chuẩn hoá ----------
rep('"hợp lệ gần nhất.",\n     indent_first=0.5)',
    '"hợp lệ gần nhất. Bộ nội suy chạy trên dữ liệu chưa chuẩn hoá nên khoảng cách giữa các bản ghi "\n'
    '     "chịu ảnh hưởng của những biến có thang đo lớn như chol và thalach; với chỉ sáu ô khuyết, "\n'
    '     "ảnh hưởng của yếu tố này được xem là nhỏ.",\n     indent_first=0.5)')

# ---------- B4. thứ tự RPP ----------
rep('para("4) Xây dựng đặc trưng: bốn biến phân loại cp, restecg, slope và thal được mã hoá one-hot "\n'
    '     "với drop_first; bộ cột được xác định trên tập huấn luyện và áp dụng cho tập kiểm tra. Chỉ "\n'
    '     "số RPP được trình bày riêng ở mục C.",',
    'para("4) Xây dựng đặc trưng: chỉ số RPP được tạo trước tiên từ dữ liệu đã nội suy (xem mục C), "\n'
    '     "sau đó bốn biến phân loại cp, restecg, slope và thal được mã hoá one-hot với drop_first; "\n'
    '     "bộ cột được xác định trên tập huấn luyện và áp dụng cho tập kiểm tra.",')

# ---------- C. bỏ câu diễn giải hạn chế ----------
rep('"gắng sức. Cách tính này không tương ứng với một trạng thái sinh lý duy nhất, và được xem là "\n'
    '     "hạn chế khi diễn giải kết quả.",',
    '"gắng sức. Cách tính này không tương ứng với một trạng thái sinh lý duy nhất.",')

# ---------- C. dời giá trị VIF sang mục III ----------
rep('para("Trên tập huấn luyện, VIF của RPP là 111,2; của trestbps là 51,4; của thalach là 65,2; chín "\n'
    '     "đặc trưng còn lại đều dưới 5. Ba biến này tạo thành một nhóm cộng tuyến mạnh, cần lưu ý khi "\n'
    '     "diễn giải hệ số hồi quy.",\n     indent_first=0.5)',
    'para("Giá trị VIF lớn hơn 10 được coi là đa cộng tuyến nghiêm trọng. Kết quả tính VIF trên tập "\n'
    '     "huấn luyện được trình bày ở Mục III.",\n     indent_first=0.5)')

# ---------- D. bỏ "phi tuyến mạnh" ----------
rep('"một mô hình phi tuyến mạnh.",',
    '"một mô hình cây có khả năng biểu diễn quan hệ phi tuyến.",')

# ---------- D. XGBoost: nêu depth = 1 là mô hình cộng tính + trích dẫn ----------
rep('"XGBoost là mô hình tăng cường độ dốc, xây dựng tuần tự các cây quyết định nhằm hiệu chỉnh "\n'
    '     "phần dư của các cây trước. Vì tập huấn luyện có 131 bản ghi không bệnh và 111 bản ghi có "',
    '"XGBoost là mô hình tăng cường độ dốc, xây dựng tuần tự các cây quyết định nhằm hiệu chỉnh "\n'
    '     "phần dư của các cây trước [13]. Khi độ sâu bằng 1, mỗi cây chỉ là một ngưỡng đơn, nên mô "\n'
    '     "hình trở thành tổng của các ngưỡng và không chứa số hạng tương tác giữa các biến. Vì tập huấn luyện có 131 bản ghi không bệnh và 111 bản ghi có "')

# ---------- D. mở rộng lưới ----------
rep('"{50; 100; 300} và {0,01; 0,03; 0,1}. Tập kiểm tra không tham gia vào bất kỳ bước chọn tham "',
    '"{25; 50; 100; 300} và {0,01; 0,03; 0,1; 0,2}. Tập kiểm tra không tham gia vào bất kỳ bước chọn tham "')

# ---------- D. bỏ đoạn "kết quả chọn tham số" (dời sang III) ----------
rep('para(f"Kết quả chọn tham số là C = 2 cho Hồi quy Logistic (ROC-AUC chéo {LR_CV_AUC}) và "\n'
    '     f"{XGB_PARAMS_TXT} cho XGBoost (ROC-AUC chéo {XGB_CV_AUC}).",\n'
    '     indent_first=0.5)\n\n', '')

# ---------- E. AUC có số hạng hoà ----------
rep('para("Diện tích dưới đường cong ROC tương đương xác suất một bệnh nhân có bệnh được mô hình gán điểm "\n'
    '     "nguy cơ cao hơn một bệnh nhân không bệnh, theo phương trình (4).",',
    'para("Diện tích dưới đường cong ROC tương đương xác suất một bệnh nhân có bệnh được mô hình gán "\n'
    '     "điểm nguy cơ cao hơn một bệnh nhân không bệnh, cộng thêm nửa xác suất hai điểm bằng nhau, "\n'
    '     "theo phương trình (4).",')

rep('para("AUC = P(ŷᵢ > ŷⱼ | yᵢ = 1, yⱼ = 0)   (4)",',
    'para("AUC = P(ŷᵢ > ŷⱼ | yᵢ = 1, yⱼ = 0) + ½ P(ŷᵢ = ŷⱼ | yᵢ = 1, yⱼ = 0)   (4)",')

# ---------- E. McNemar: min{1, ...} ----------
rep('para("p = 2 × min{ P(X ≤ min(b, c)) },  X ~ Bin(b + c; 0,5)   (6)",',
    'para("p = min{ 1, 2 × P(X ≤ min(b, c)) },  X ~ Bin(b + c; 0,5)   (6)",')

# ---------- E. bỏ câu diễn giải kết quả ----------
rep('"Với 61 bản ghi kiểm tra, cả ba phép kiểm định đều có công suất thấp; kết quả vì vậy được "\n'
    '     "diễn giải là không phát hiện khác biệt, không phải hai mô hình tương đương.",',
    '"Với 61 bản ghi kiểm tra, cả ba phép kiểm định đều có công suất thấp.",')

# ---------- E. calibration: định nghĩa ECE + cảnh báo trọng số lớp ----------
rep('para("Độ hiệu chuẩn của xác suất dự báo được đánh giá bằng điểm Brier, sai số hiệu chuẩn kỳ vọng "\n'
    '     "(ECE) với 5 khoảng phân vị và đường cong hiệu chuẩn trên tập kiểm tra.",',
    'para("Độ hiệu chuẩn của xác suất dự báo được đánh giá bằng điểm Brier, sai số hiệu chuẩn kỳ vọng "\n'
    '     "(ECE) với 5 khoảng phân vị và đường cong hiệu chuẩn trên tập kiểm tra. Trong công thức ECE "\n'
    '     "ở Bảng 2, n_b là số mẫu thuộc khoảng thứ b, acc_b là tỉ lệ dương tính thực tế và conf_b là "\n'
    '     "xác suất dự báo trung bình trong khoảng đó. Vì XGBoost dùng trọng số lớp, mức xác suất dự "\n'
    '     "báo của mô hình này bị dịch chuyển, nên Brier và ECE của hai mô hình không hoàn toàn so "\n'
    '     "sánh trực tiếp được.",')

# ---------- E. gộp hai cách đánh giá độ ổn định ----------
rep('para("Độ ổn định được đánh giá theo hai cách, cả hai đều dùng pipeline để tham số tiền xử lý được "\n'
    '     "ước lượng lại trong từng fold. Thứ nhất, kiểm định chéo 10-fold lặp 2 lần, mỗi fold kèm "\n'
    '     "tìm kiếm lưới 5-fold bên trong. Thứ hai, kiểm định chéo lồng với vòng ngoài 10-fold và vòng "\n'
    '     "trong 5-fold dùng để chọn siêu tham số, cho phép ước lượng hiệu năng của toàn bộ quy trình "\n'
    '     "mà không để tham số được chọn trên dữ liệu đánh giá.",',
    'para("Độ ổn định được đánh giá bằng kiểm định chéo lồng: vòng ngoài chia tập huấn luyện thành 10 "\n'
    '     "fold và lặp 2 lần, vòng trong dùng 5-fold để chọn siêu tham số. Toàn bộ tiền xử lý nằm "\n'
    '     "trong pipeline nên được ước lượng lại trong từng fold. Cách này cho phép ước lượng hiệu "\n'
    '     "năng của toàn bộ quy trình mà không để tham số được chọn trên dữ liệu đánh giá.",')

# ---------- E. McNemar / DeLong: trích dẫn ----------
rep('"hình bất đồng. Kiểm định DeLong đánh giá khác biệt giữa hai AUC có tương quan. Hiệu số của "',
    '"hình bất đồng [14]. Kiểm định DeLong đánh giá khác biệt giữa hai AUC có tương quan [15]. Hiệu số của "')

rep('"(ECE) với 5 khoảng phân vị và đường cong hiệu chuẩn trên tập kiểm tra. Trong công thức ECE "',
    '"(ECE) [16] với 5 khoảng phân vị và đường cong hiệu chuẩn trên tập kiểm tra. Trong công thức ECE "')

# ---------- F. phiên bản thư viện + trích dẫn ----------
rep('para("Toàn bộ phân tích được thực hiện bằng Python 3.12 với scikit-learn 1.9.1 và xgboost 3.4.1. "',
    'para("Toàn bộ phân tích được thực hiện bằng Python 3.12.10 với scikit-learn 1.9.1 [17], xgboost "\n'
    '     "3.4.1, pandas 3.0.6, scipy 1.18.1 và numpy 2.5.3. "')

# ---------- thêm 6 tài liệu tham khảo ----------
rep('''    "H. E. Na, G. P. Lee, Y. J. Kim, K. G. Kim, and J. K. Lee, “Machine learning-based risk "
    "stratification model to guide cardiopulmonary exercise training in cardiovascular "
    "patients,” Yonsei Medical Journal, vol. 67, no. 8, pp. 627–638, 2026, "
    "doi: 10.3349/ymj.2025.0361.",
]''',
'''    "H. E. Na, G. P. Lee, Y. J. Kim, K. G. Kim, and J. K. Lee, “Machine learning-based risk "
    "stratification model to guide cardiopulmonary exercise training in cardiovascular "
    "patients,” Yonsei Medical Journal, vol. 67, no. 8, pp. 627–638, 2026, "
    "doi: 10.3349/ymj.2025.0361.",
    "R. Detrano, A. Janosi, W. Steinbrunn, M. Pfisterer, J.-J. Schmid, S. Sandler, K. Guppy, "
    "S. Lee, and V. Froelicher, “International application of a new probability algorithm for "
    "the diagnosis of coronary artery disease,” American Journal of Cardiology, vol. 64, "
    "no. 5, pp. 304–310, 1989, doi: 10.1016/0002-9149(89)90524-9.",
    "T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in Proc. 22nd ACM "
    "SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016, "
    "pp. 785–794, doi: 10.1145/2939672.2939785.",
    "Q. McNemar, “Note on the sampling error of the difference between correlated proportions "
    "or percentages,” Psychometrika, vol. 12, no. 2, pp. 153–157, 1947, "
    "doi: 10.1007/BF02295996.",
    "E. R. DeLong, D. M. DeLong, and D. L. Clarke-Pearson, “Comparing the areas under two or "
    "more correlated receiver operating characteristic curves: A nonparametric approach,” "
    "Biometrics, vol. 44, no. 3, pp. 837–845, 1988, doi: 10.2307/2531595.",
    "C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, “On calibration of modern neural "
    "networks,” in Proc. 34th International Conference on Machine Learning, 2017, "
    "pp. 1321–1330.",
    "F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” Journal of Machine "
    "Learning Research, vol. 12, pp. 2825–2830, 2011.",
]''')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi")
