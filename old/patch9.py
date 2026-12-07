"""Phản biện vòng 7: Δ từng chỉ số, p tuổi, cơ chế triệt tiêu, độ nhạy đã chuẩn hoá."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:90]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- A: "vì vậy thấp hơn" -> một phần do ----------
rep('"trong 48 cấu hình của một lần kiểm định chéo 5-fold, nên có xu hướng lạc quan do việc chọn giá "\n'
    '     "trị lớn nhất. Giá trị trong Bảng 6 là trung bình của ba lần lặp với tham số cố định, vì vậy "\n'
    '     "thấp hơn: 0,9008 với Hồi quy Logistic và 0,8958 với XGBoost.",',
    '"trong 48 cấu hình của một lần kiểm định chéo 5-fold, nên có xu hướng lạc quan do việc chọn giá "\n'
    '     "trị lớn nhất. Giá trị trong Bảng 6 là trung bình của ba lần lặp với tham số cố định; ngoài "\n'
    '     "việc không còn chọn giá trị lớn nhất, cách chia fold cũng khác, nên kết quả thấp hơn: 0,9008 "\n'
    '     "với Hồi quy Logistic và 0,8958 với XGBoost.",')

# ---------- D: thêm Δ cho ba chỉ số nữa ----------
rep('''        ["McNemar chính xác", "b = 3; c = 1; p = 0,625", "Không bác bỏ H₀"],
        ["DeLong (AUC)", "z = +0,881; p = 0,378", "Không bác bỏ H₀"],
        ["Bootstrap chênh Accuracy (LR − XGB)", "−3,17 pp [−9,84; +3,28]", "CI chứa 0"],
    ],
    widths=[3.2, 3.4, 1.9], size=7.5)''',
'''        ["McNemar chính xác", "b = 3; c = 1; p = 0,625", "Không bác bỏ H₀"],
        ["DeLong (AUC)", "z = +0,881; p = 0,378", "Không bác bỏ H₀"],
        ["Bootstrap ΔAccuracy", "−3,17 pp [−9,84; +3,28]", "CI chứa 0"],
        ["Bootstrap ΔF1", "−2,85 pp [−8,67; +2,91]", "CI chứa 0"],
        ["Bootstrap ΔROC-AUC", "+1,18 pp [−1,52; +4,49]", "CI chứa 0"],
        ["Bootstrap ΔBrier", "−0,0240 [−0,0462; −0,0015]", "CI không chứa 0"],
    ],
    widths=[3.0, 3.4, 2.1], size=7)''')

rep('"trăm. Hiệu số độ nhạy bằng đúng 0 vì cả hai mô hình bỏ sót cùng ba bản ghi.",',
    '"trăm. Hiệu số độ nhạy bằng đúng 0 vì cả hai mô hình bỏ sót cùng ba bản ghi. Trong bốn chỉ số "\n'
    '     "được kiểm định bằng bootstrap có cặp, chỉ Brier có khoảng tin cậy không chứa 0: vì điểm "\n'
    '     "Brier càng thấp càng tốt, kết quả này cho thấy sai số xác suất của Hồi quy Logistic nhỏ hơn "\n'
    '     "XGBoost một cách có ý nghĩa, còn ba chỉ số còn lại thì không tách khỏi nhiễu.",')

# ---------- E: SD qua 20 fold ----------
rep('para("Kiểm định chéo lồng cho ROC-AUC trung bình 0,8868 ± 0,0757 với Hồi quy Logistic và "\n'
    '     "0,8860 ± 0,0742 với XGBoost.',
    'para("Kiểm định chéo lồng cho ROC-AUC trung bình 0,8868 ± 0,0757 với Hồi quy Logistic và "\n'
    '     "0,8860 ± 0,0742 với XGBoost, trong đó độ lệch chuẩn tính trên 20 fold.')

# ---------- F: p < 0,001 + p thô của tuổi ----------
rep('"sau hiệu chỉnh Holm trên năm phép so sánh, chỉ hai tương quan này còn ý nghĩa (p = 6,6 × 10⁻⁴² "\n'
    '     "và 1,7 × 10⁻²⁹), còn oldpeak (p = 0,073), chol (p = 0,177) và tuổi (p = 0,181) thì không. Với "',
    '"sau hiệu chỉnh Holm trên năm phép so sánh, chỉ hai tương quan này còn ý nghĩa (p < 0,001), còn "\n'
    '     "oldpeak (p = 0,073), chol (p = 0,177) và tuổi (p hiệu chỉnh = 0,181; p thô = 0,090) thì "\n'
    '     "không. Với "')

# ---------- F: ghi chú Bảng 6 ----------
rep('    widths=[2.5, 1.0, 1.0, 1.8, 1.8], size=6.5)\n',
    '    widths=[2.5, 1.0, 1.0, 1.8, 1.8], size=6.5)\n'
    'para("Với cấu hình tương tác, cận trên của khoảng tin cậy ở Hồi quy Logistic đúng bằng 0,0000, "\n'
    '     "tức số hạng tương tác gần như không bao giờ tốt hơn cấu hình đầy đủ. Các ô Δ bằng 0,0000 "\n'
    '     "của XGBoost là trường hợp suy biến nên không có khoảng tin cậy.",\n'
    '     size=8, italic=True, space_before=2, indent_first=0)\n')

# ---------- G: thêm đoạn thử KNN trên dữ liệu đã chuẩn hoá ----------
rep('"không quá 0,0009; tính cả phương án loại bản ghi thì mức thay đổi lớn nhất là 0,002.",\n'
    '     indent_first=0.5)',
    '"không quá 0,0009; tính cả phương án loại bản ghi thì mức thay đổi lớn nhất là 0,002.",\n'
    '     indent_first=0.5)\n'
    'para("Ảnh hưởng của việc bộ nội suy chạy trên dữ liệu chưa chuẩn hoá được kiểm tra riêng bằng "\n'
    '     "cách chuẩn hoá MinMax toàn bộ 13 biến trước khi nội suy rồi đưa về thang gốc: ROC-AUC đổi "\n'
    '     "+0,0004 với Hồi quy Logistic (p = 0,258) và không đổi với XGBoost.",\n'
    '     indent_first=0.5)')

# ---------- H: định nghĩa W ----------
rep('"Về mức đóng góp của từng đặc trưng, Hồi quy Logistic cho hệ số lớn nhất ở thal_7.0 với "\n'
    '     "W = 1,295, tương ứng OR = 3,65;',
    '"Về mức đóng góp của từng đặc trưng, Hồi quy Logistic cho hệ số lớn nhất ở thal_7.0 với "\n'
    '     "W = 1,295 (W là hệ số hồi quy), tương ứng OR = 3,65;')

# ---------- I: không cải thiện hiệu năng + cơ chế triệt tiêu ----------
rep('"bình nhưng không mang thêm thông tin khi đã có trestbps và thalach.',
    '"bình nhưng không cải thiện hiệu năng dự báo khi đã có trestbps và thalach.')

rep('"định nghĩa bằng tích hai biến chứ không phải bằng chứng về lượng thông tin bổ sung. Việc thay "',
    '"định nghĩa bằng tích hai biến chứ không phải bằng chứng về lượng thông tin bổ sung. Cơ chế của "\n'
    '     "kết quả này nằm ở hai thành phần: nhóm có bệnh có trestbps cao hơn (d = +0,273) nhưng "\n'
    '     "thalach thấp hơn nhiều (d = −0,889), nên hai thành phần tác động ngược chiều và tích của "\n'
    '     "chúng bị triệt tiêu một phần; đó là lý do ROC-AUC đơn biến của RPP (0,6407) thấp hơn của "\n'
    '     "thalach (0,7373). Thêm vào đó, với XGBoost độ sâu 1, mô hình là tổng của các ngưỡng đơn và "\n'
    '     "RPP là cách duy nhất để biểu diễn một số hạng tích; việc RPP có gain bằng 0 là bằng chứng bổ "\n'
    '     "sung rằng dạng tích không mang tín hiệu thêm. Việc thay "')

rep('"0. Kết luận phù hợp là không phát hiện giảm hiệu năng khi bỏ RPP; với Hồi quy Logistic, mức "\n'
    '     "giảm tối đa còn tương thích với dữ liệu là 0,0017 theo cận dưới của khoảng tin cậy.",',
    '"0. Kết luận phù hợp là không phát hiện giảm hiệu năng khi bỏ RPP; với Hồi quy Logistic, ở cấu "\n'
    '     "hình bỏ RPP, mức giảm tối đa còn tương thích với dữ liệu là 0,0017 theo cận dưới của khoảng "\n'
    '     "tin cậy.",')

# ---------- Hình 2 caption ----------
rep('caption("Hình 2. Đường cong ROC và Precision–Recall; đường chấm ngang là tỷ lệ dương tính của tập kiểm tra (28/61 ≈ 0,459)")',
    'caption("Hình 2. Đường cong ROC và Precision–Recall; đường chấm ngang là tỉ lệ bản ghi có bệnh của tập kiểm tra (28/61 ≈ 0,459)")')

# ---------- Hạn chế thứ năm ----------
rep('"cách giữa các bản ghi chịu ảnh hưởng của các biến có thang đo lớn; phân tích độ nhạy cho thấy "\n'
    '     "ảnh hưởng này không vượt quá 0,002 ROC-AUC. Thứ sáu,',
    '"cách giữa các bản ghi chịu ảnh hưởng của các biến có thang đo lớn; khi chuẩn hoá trước khi nội "\n'
    '     "suy, ROC-AUC thay đổi không quá 0,0004, nên ảnh hưởng của bước nội suy nói chung không vượt "\n'
    '     "quá 0,002. Thứ sáu,')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi")
