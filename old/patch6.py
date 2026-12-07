"""Chèn mục III (Kết quả và Thảo luận) vào build_report.py."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:80]!r}"
    s = s.replace(old, new)
    n += 1

# ---- 1. Mục II.E: hứa phân tích độ nhạy nội suy (để III có cơ sở báo cáo) ----
rep('"năng của toàn bộ quy trình mà không để tham số được chọn trên dữ liệu đánh giá.",',
    '"năng của toàn bộ quy trình mà không để tham số được chọn trên dữ liệu đánh giá. Độ nhạy của "\n'
    '     "phép nội suy được kiểm tra bằng cách so sánh với nội suy trung vị và với phương án loại bỏ "\n'
    '     "sáu bản ghi khuyết.",')

III = r'''
# ================= III. KET QUA VA THAO LUAN =================
heading("III. KẾT QUẢ VÀ THẢO LUẬN")

heading("A. Siêu tham số được chọn")
para("Bảng 3 trình bày cấu hình được chọn cho mỗi mô hình cùng lưới đã khảo sát. Với Hồi quy "
     "Logistic, C = 2 cho ROC-AUC chéo cao nhất là 0,9079. Với XGBoost, cả 48 tổ hợp của ba tham số "
     "đều được đánh giá; cấu hình tốt nhất là độ sâu 1, 50 cây và tốc độ học 0,10 với ROC-AUC chéo "
     "0,8995, cao hơn cấu hình xếp thứ hai 0,0037.",
     indent_first=0.5)
para("Độ sâu 1 nằm ở biên dưới của lưới, nhưng đây là giá trị nhỏ nhất có nghĩa vì một cây quyết "
     "định không thể có độ sâu nhỏ hơn 1. Hai tham số còn lại không nằm ở biên: phương án 25 cây và "
     "tốc độ học 0,20 đều cho kết quả thấp hơn.",
     indent_first=0.5)

caption("Bảng 3. Siêu tham số được chọn và ROC-AUC chéo tương ứng")
table(
    ["Mô hình", "Lưới khảo sát", "Cấu hình chọn", "CV AUC"],
    [
        ["LR", "C ∈ {0,05 … 10}", "C = 2", "0,9079"],
        ["XGB", "48 tổ hợp: 3 × 4 × 4", "depth 1 · 50 cây · lr 0,10", "0,8995"],
    ],
    widths=[1.3, 3.6, 3.4, 1.3], size=7.5)

heading("B. Đa cộng tuyến của RPP")
para("Trên tập huấn luyện, hệ số phóng đại phương sai của RPP là 111,2; của trestbps là 51,4 và của "
     "thalach là 65,2. Mười sáu đặc trưng còn lại đều dưới 5. Ba biến này vì vậy tạo thành một nhóm "
     "cộng tuyến mạnh, và hệ số hồi quy của từng biến trong nhóm không nên được diễn giải riêng lẻ.",
     indent_first=0.5)

heading("C. Hiệu năng trên tập kiểm tra")
para("Bảng 4 trình bày bảy chỉ số trên 61 bản ghi kiểm tra, kèm khoảng tin cậy 95% từ bootstrap. "
     "XGBoost cao hơn ở độ chính xác, độ chính xác dương tính, độ đặc hiệu và F1; Hồi quy Logistic "
     "cao hơn ở diện tích dưới đường cong ROC và điểm Brier. Độ nhạy của hai mô hình bằng nhau ở "
     "89,29%, tương ứng việc cả hai cùng bỏ sót 3 trong 28 bản ghi có bệnh.",
     indent_first=0.5)
para("Độ rộng khoảng tin cậy của độ chính xác là 16,4 điểm phần trăm với Hồi quy Logistic và 14,8 "
     "điểm phần trăm với XGBoost. Với 61 bản ghi, mỗi bản ghi tương ứng 1,64 điểm phần trăm, nên "
     "khoảng tin cậy rộng là hệ quả trực tiếp của cỡ mẫu chứ không phải dấu hiệu mô hình bất ổn.",
     indent_first=0.5)

caption("Bảng 4. Hiệu năng trên tập kiểm tra (n = 61) kèm khoảng tin cậy 95%")
table(
    ["Chỉ số", "LR", "CI 95%", "XGB", "CI 95%"],
    [
        ["Accuracy", "85,25", "[77,01; 93,44]", "88,52", "[80,33; 95,12]"],
        ["Precision", "80,65", "[69,70; 92,86]", "86,21", "[75,74; 96,43]"],
        ["Recall", "89,29", "[78,57; 100,0]", "89,29", "[78,57; 100,0]"],
        ["Specificity", "81,82", "[66,67; 93,94]", "87,88", "[75,76; 96,97]"],
        ["F1", "84,75", "[75,47; 93,10]", "87,72", "[79,25; 94,95]"],
        ["ROC-AUC", "95,67", "[90,04; 99,68]", "94,43", "[87,99; 98,92]"],
        ["Brier", "0,0847", "[0,0449; 0,1294]", "0,1086", "[0,0746; 0,1462]"],
    ],
    widths=[1.7, 1.3, 2.2, 1.3, 2.2], size=7.5)

caption("Hình 1. Ma trận nhầm lẫn của hai mô hình trên tập kiểm tra")
doc.add_picture("final_01a_confusion.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

caption("Hình 2. Đường cong ROC và Precision–Recall của hai mô hình")
doc.add_picture("final_01b_roc_pr.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

heading("D. Kiểm định so sánh hai mô hình")
para("Bảng 5 tổng hợp ba phép kiểm định. Không phép kiểm định nào bác bỏ giả thuyết không: hai mô "
     "hình không khác nhau về tỉ lệ dự đoán đúng, không khác nhau về diện tích dưới đường cong ROC, "
     "và khoảng tin cậy của hiệu số đều chứa 0. Hiệu số độ nhạy bằng đúng 0 vì cả hai mô hình bỏ sót "
     "cùng ba bản ghi.",
     indent_first=0.5)

caption("Bảng 5. Kiểm định so sánh hai mô hình trên cùng 61 bản ghi kiểm tra")
table(
    ["Kiểm định", "Giá trị", "Kết luận"],
    [
        ["McNemar chính xác", "b = 3; c = 1; p = 0,625", "Không bác bỏ H₀"],
        ["DeLong (AUC)", "z = +0,881; p = 0,378", "Không bác bỏ H₀"],
        ["Bootstrap chênh Accuracy", "−3,17 pp [−9,84; +3,28]", "CI chứa 0"],
    ],
    widths=[3.2, 3.4, 1.9], size=7.5)

heading("E. Độ ổn định")
para("Kiểm định chéo lồng cho ROC-AUC trung bình 0,8868 ± 0,0757 với Hồi quy Logistic và "
     "0,8860 ± 0,0742 với XGBoost. Hiệu số trung bình là 0,0008 và kiểm định Wilcoxon trên 20 cặp "
     "fold cho p = 0,936. Hai mô hình vì vậy không khác nhau về độ ổn định.",
     indent_first=0.5)

heading("F. Vai trò của RPP")
para("RPP trung bình ở nhóm không mắc bệnh là 20.419 ± 3.555 (n = 131) và ở nhóm có bệnh là "
     "18.692 ± 4.165 (n = 111). Kiểm định Shapiro–Wilk cho thấy nhóm không bệnh phù hợp với phân "
     "phối chuẩn (p = 0,153) còn nhóm có bệnh thì không (p = 0,0021), nên cả hai phép kiểm định "
     "đều được báo cáo. Welch t-test cho p = 0,0007 và Mann–Whitney cho p = 0,0002. Cỡ hiệu ứng "
     "theo Cohen's d là −0,446 và hệ số rank-biserial là −0,281, tức mức khác biệt trung bình.",
     indent_first=0.5)
para("RPP tương quan mạnh với hai biến cấu thành: Pearson r = 0,736 với thalach và 0,647 với "
     "trestbps. Sau hiệu chỉnh Holm cho ba phép so sánh, hai tương quan này vẫn có ý nghĩa "
     "(p = 3,9 × 10⁻⁴² và 8,4 × 10⁻³⁰), còn tương quan với tuổi không có ý nghĩa (p = 0,090).",
     indent_first=0.5)
para("Bảng 6 trình bày thực nghiệm đối chứng với năm cấu hình, dùng cùng bộ tham số để so sánh chỉ "
     "phản ánh khác biệt về đặc trưng. Với Hồi quy Logistic, bỏ RPP làm ROC-AUC tăng 0,0003; với "
     "XGBoost, bỏ RPP không làm thay đổi kết quả. Thay RPP bằng số hạng tương tác của hai biến đã "
     "chuẩn hoá hoặc bằng log của tích đều không tốt hơn. Ngược lại, chỉ giữ RPP thay cho cả "
     "trestbps và thalach làm giảm 0,0043 với Hồi quy Logistic nhưng tăng 0,0038 với XGBoost.",
     indent_first=0.5)

caption("Bảng 6. Thực nghiệm đối chứng về vai trò của RPP (ROC-AUC, CV 5-fold × 3)")
table(
    ["Cấu hình", "LR", "XGB"],
    [
        ["Đầy đủ", "0,9100", "0,9086"],
        ["Bỏ RPP", "0,9103", "0,9086"],
        ["Chỉ giữ RPP", "0,9057", "0,9124"],
        ["Tương tác z(cp) × z(thalach)", "0,9092", "0,9086"],
        ["log(RPP)", "0,9095", "0,9086"],
    ],
    widths=[4.4, 1.9, 1.9], size=7.5)

heading("G. Độ nhạy của phép nội suy")
para("Thay KNN Imputer bằng nội suy trung vị làm ROC-AUC chéo đổi từ 0,9100 thành 0,9115 với Hồi "
     "quy Logistic và từ 0,9086 thành 0,9112 với XGBoost. Loại bỏ sáu bản ghi khuyết, chỉ còn 297 "
     "bản ghi, làm giảm ROC-AUC xuống 0,9009 và 0,9038. Mức thay đổi lớn nhất là 0,011, nhỏ hơn "
     "nhiều so với độ rộng khoảng tin cậy trên tập kiểm tra.",
     indent_first=0.5)

heading("H. Hiệu chuẩn và giải thích mô hình")
para("Điểm Brier của Hồi quy Logistic là 0,0847 và của XGBoost là 0,1086; sai số hiệu chuẩn kỳ "
     "vọng tương ứng là 0,1045 và 0,0857. Hai chỉ số này xếp hạng hai mô hình theo hai chiều ngược "
     "nhau, và do XGBoost dùng trọng số lớp nên mức xác suất của mô hình này bị dịch chuyển; vì vậy "
     "so sánh trực tiếp độ hiệu chuẩn giữa hai mô hình chỉ nên xem là tương đối. Hình 3 biểu diễn "
     "đường cong hiệu chuẩn của cả hai.",
     indent_first=0.5)
para("Về mức đóng góp của từng đặc trưng, Hồi quy Logistic cho hệ số lớn nhất ở thal_7.0 "
     "(OR = 3,65), tiếp theo là ca (3,30), sex (3,25) và cp_4.0 (3,05). XGBoost xếp hạng thal_7.0, "
     "cp_4.0 và ca ở ba vị trí đầu với gain lần lượt 0,234; 0,196 và 0,156. RPP không nằm trong "
     "nhóm mười đặc trưng quan trọng nhất của XGBoost. Hình 4 biểu diễn hai danh sách này.",
     indent_first=0.5)

caption("Hình 3. Đường cong hiệu chuẩn và phân bố xác suất dự báo trên tập kiểm tra")
doc.add_picture("final_03_calibration.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

caption("Hình 4. Trọng số Hồi quy Logistic và mức quan trọng theo gain của XGBoost")
doc.add_picture("final_05_feature_importance.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

heading("I. Thảo luận")
para("Kết quả chính của nghiên cứu là không có mô hình nào vượt trội. Ba phép kiểm định trên cùng "
     "tập kiểm tra đều không bác bỏ giả thuyết không, và kiểm định chéo lồng cho hai giá trị "
     "ROC-AUC chênh nhau 0,0008. Độ nhạy bằng nhau ở 89,29% là điểm đáng chú ý về mặt lâm sàng: "
     "hai mô hình bỏ sót đúng cùng ba bản ghi, nên lựa chọn giữa chúng không làm thay đổi số ca "
     "bệnh bị bỏ sót.",
     indent_first=0.5)
para("Việc XGBoost không vượt Hồi quy Logistic có thể giải thích từ cấu hình được chọn. Với độ sâu "
     "1, mỗi cây chỉ là một ngưỡng đơn, nên mô hình trở thành tổng của các ngưỡng và không chứa số "
     "hạng tương tác giữa các biến. Các lưới sâu hơn đều cho kết quả thấp hơn, gợi ý rằng với 242 "
     "bản ghi huấn luyện, dữ liệu chưa đủ tín hiệu tương tác để mô hình cây phức tạp hơn có lợi. "
     "Kết quả này phù hợp với các nghiên cứu trên cùng bộ dữ liệu gốc, nơi độ chính xác thường nằm "
     "trong khoảng 76–90% [7], [8].",
     indent_first=0.5)
para("Đối với RPP, chỉ số này khác biệt rõ giữa hai nhóm bệnh nhân với cỡ hiệu ứng trung bình, "
     "nhưng không mang thêm thông tin khi đã có trestbps và thalach. Điều này phù hợp với hệ số "
     "phóng đại phương sai 111,2 và với tương quan 0,736 cùng 0,647 với hai biến gốc. Việc dùng "
     "số hạng tương tác của hai biến đã chuẩn hoá hoặc log của tích đều không cải thiện kết quả, "
     "nên giá trị của RPP không nằm ở dạng hàm mà ở chỗ nó gộp hai phép đo thành một biến duy nhất. "
     "Trên XGBoost, cấu hình chỉ giữ RPP còn cao hơn cấu hình đầy đủ 0,0038, tức có thể giảm một "
     "đặc trưng mà không mất hiệu năng.",
     indent_first=0.5)
para("Kết quả này cần được đọc trong bối cảnh hai nghiên cứu tham chiếu. Nghiên cứu [10] đo RPP "
     "trên bệnh nhân hội chứng vành cấp tại thời điểm nhập viện và xem RPP là yếu tố tiên lượng tử "
     "vong; nghiên cứu [11] dùng RPP cực đại trong một mô hình phân tầng nguy cơ tập luyện gồm 46 "
     "biến. Cả hai đặt RPP trong một bối cảnh lâm sàng khác với bài toán sàng lọc trên dữ liệu "
     "Cleveland, nên việc RPP không bổ sung thông tin ở đây không mâu thuẫn với các kết quả đó.",
     indent_first=0.5)
para("Nghiên cứu có bốn hạn chế. Thứ nhất, RPP trong báo cáo là một xấp xỉ vì huyết áp được đo "
     "lúc nghỉ còn nhịp tim là giá trị tối đa khi gắng sức, hai đại lượng không cùng trạng thái "
     "sinh lý. Thứ hai, bộ nội suy chạy trên dữ liệu chưa chuẩn hoá nên khoảng cách giữa các bản "
     "ghi chịu ảnh hưởng của các biến có thang đo lớn; phân tích độ nhạy cho thấy ảnh hưởng này "
     "không vượt quá 0,011 ROC-AUC. Thứ ba, tập kiểm tra chỉ có 61 bản ghi, nên công suất của cả "
     "ba phép kiểm định đều thấp và kết quả chỉ nên đọc là không phát hiện khác biệt, không phải "
     "hai mô hình tương đương. Thứ tư, XGBoost dùng trọng số lớp nên độ hiệu chuẩn của hai mô hình "
     "không so sánh trực tiếp được.",
     indent_first=0.5)

'''

anchor = "# ================= TAI LIEU THAM KHAO ================="
assert s.count(anchor) == 1
s = s.replace(anchor, III.strip("\n") + "\n\n" + anchor)

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi + chen muc III")
