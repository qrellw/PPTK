"""Phản biện vòng 6: viết lại mục III + căn chỉnh Methods."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:90]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- Methods E: mở rộng đoạn RPP cho khớp Kết quả ----------
rep('''para("Vai trò của RPP được đánh giá trên tập huấn luyện theo ba hướng. Thứ nhất, khác biệt giữa "
     "hai nhóm bệnh nhân được kiểm định bằng Welch t-test và kiểm định Mann–Whitney, kèm kiểm "
     "định Shapiro–Wilk để kiểm tra phân phối; cỡ hiệu ứng được báo cáo bằng Cohen's d và hệ số "
     "rank-biserial. Thứ hai, tương quan giữa RPP với các biến gốc được đo bằng hệ số Pearson và "
     "Spearman, có hiệu chỉnh Holm cho số phép so sánh. Thứ ba, giá trị gia tăng của RPP được "
     "đánh giá bằng thực nghiệm đối chứng với năm cấu hình: giữ đầy đủ đặc trưng, bỏ RPP, chỉ giữ "
     "RPP thay cho trestbps cùng thalach, thay RPP bằng số hạng tương tác của hai biến đã chuẩn "
     "hoá, và thay bằng log của tích. Mỗi cấu hình được đánh giá bằng cùng một quy trình kiểm "
     "định chéo với tham số cố định, nhờ đó so sánh chỉ phản ánh khác biệt về đặc trưng.",''',
'''para("Vai trò của RPP được đánh giá trên tập huấn luyện theo bốn hướng. Thứ nhất, sức mạnh đơn "
     "biến của RPP và của hai biến cấu thành được đo bằng diện tích dưới đường cong ROC và Cohen's "
     "d trên chính tập huấn luyện. Thứ hai, khác biệt giữa hai nhóm bệnh nhân được kiểm định bằng "
     "Welch t-test và kiểm định Mann–Whitney, kèm kiểm định Shapiro–Wilk để kiểm tra phân phối; cỡ "
     "hiệu ứng được báo cáo bằng Cohen's d và hệ số rank-biserial. Thứ ba, tương quan giữa RPP với "
     "năm biến liên tục được đo bằng hệ số Pearson và Spearman, có hiệu chỉnh Holm trên năm phép "
     "so sánh; các biến phân loại không có thứ tự tự nhiên không được đưa vào phân tích này. Thứ "
     "tư, giá trị gia tăng của RPP được đánh giá bằng thực nghiệm đối chứng với năm cấu hình: giữ "
     "đầy đủ đặc trưng, bỏ RPP, chỉ giữ RPP thay cho trestbps cùng thalach, thay RPP bằng số hạng "
     "tương tác của hai biến đã chuẩn hoá, và thay bằng log của tích. Cả năm cấu hình dùng chung bộ "
     "tham số đã tối ưu cho cấu hình đầy đủ, nên so sánh chỉ phản ánh khác biệt về đặc trưng; hiệu "
     "số được tính theo cặp fold kèm khoảng tin cậy và kiểm định Wilcoxon trên 15 fold.",''')

# ---------- Methods E: hiệu chuẩn — nêu cả hai nguyên nhân ----------
rep('"xác suất dự báo trung bình trong khoảng đó. Vì XGBoost dùng trọng số lớp, mức xác suất dự "\n'
    '     "báo của mô hình này bị dịch chuyển, nên Brier và ECE của hai mô hình không hoàn toàn so "\n'
    '     "sánh trực tiếp được.",',
    '"xác suất dự báo trung bình trong khoảng đó. Vì XGBoost vừa dùng trọng số lớp vừa có mức co "\n'
    '     "rút mạnh do số cây ít và tốc độ học thấp, mức xác suất dự báo của mô hình này bị dịch "\n'
    '     "chuyển và kém phân tán; trọng số 1,18 chỉ gây dịch nhẹ, nên Brier và ECE của hai mô hình "\n'
    '     "không hoàn toàn so sánh trực tiếp được. Khoảng tin cậy cho ECE được ước lượng bằng "\n'
    '     "bootstrap trên tập kiểm tra.",')

# ---------- thay toàn bộ mục III ----------
start = s.index('# ================= III. KET QUA VA THAO LUAN =================')
end = s.index('# ================= TAI LIEU THAM KHAO =================')
NEW = r'''# ================= III. KET QUA VA THAO LUAN =================
heading("III. KẾT QUẢ VÀ THẢO LUẬN")

heading("A. Siêu tham số được chọn")
para("Bảng 3 trình bày cấu hình được chọn cho mỗi mô hình cùng lưới đã khảo sát. Với Hồi quy "
     "Logistic, C = 2 cho ROC-AUC chéo cao nhất là 0,9079. Với XGBoost, cả 48 tổ hợp của ba tham số "
     "đều được đánh giá; cấu hình tốt nhất là độ sâu 1, 50 cây và tốc độ học 0,10 với ROC-AUC chéo "
     "0,8995.",
     indent_first=0.5)
para("Độ sâu 1 nằm ở biên dưới của lưới, nhưng đây là giá trị nhỏ nhất có nghĩa vì một cây quyết "
     "định không thể có độ sâu nhỏ hơn 1. Hai tham số còn lại không nằm ở biên: phương án 25 cây và "
     "tốc độ học 0,20 đều cho kết quả thấp hơn. ROC-AUC tốt nhất giảm dần khi tăng độ sâu, từ 0,8995 "
     "ở độ sâu 1 xuống 0,8934 ở độ sâu 2 và 0,8785 ở độ sâu 3.",
     indent_first=0.5)
para("Cần phân biệt hai giá trị ROC-AUC của cùng một mô hình. Giá trị trong Bảng 3 là điểm cao nhất "
     "trong 48 cấu hình của một lần kiểm định chéo 5-fold, nên có xu hướng lạc quan do việc chọn giá "
     "trị lớn nhất. Giá trị trong Bảng 6 là trung bình của ba lần lặp với tham số cố định, vì vậy "
     "thấp hơn: 0,9008 với Hồi quy Logistic và 0,8958 với XGBoost.",
     indent_first=0.5)

caption("Bảng 3. Siêu tham số được chọn và ROC-AUC chéo (5-fold một lần, giá trị cao nhất trong lưới)")
table(
    ["Mô hình", "Lưới khảo sát", "Cấu hình chọn", "CV AUC"],
    [
        ["LR", "C ∈ {0,05 … 10}", "C = 2", "0,9079"],
        ["XGB", "48 tổ hợp: 3 × 4 × 4", "độ sâu 1 · 50 cây · lr 0,10", "0,8995"],
        ["XGB", "chỉ xét độ sâu 2", "tổ hợp tốt nhất ở độ sâu 2", "0,8934"],
        ["XGB", "chỉ xét độ sâu 3", "tổ hợp tốt nhất ở độ sâu 3", "0,8785"],
    ],
    widths=[1.3, 3.4, 3.6, 1.3], size=7.5)

heading("B. Đa cộng tuyến của RPP")
para("Trên tập huấn luyện, hệ số phóng đại phương sai của RPP là 111,2; của trestbps là 51,4 và của "
     "thalach là 65,2. Mười sáu đặc trưng còn lại đều dưới 5. Ba biến này vì vậy tạo thành một nhóm "
     "cộng tuyến mạnh, và hệ số hồi quy của từng biến trong nhóm không nên được diễn giải riêng lẻ.",
     indent_first=0.5)

heading("C. Hiệu năng trên tập kiểm tra")
para("Bảng 4 trình bày bảy chỉ số trên 61 bản ghi kiểm tra, kèm khoảng tin cậy 95% từ bootstrap. "
     "XGBoost cao hơn ở độ chính xác, độ chính xác dương tính, độ đặc hiệu và F1; Hồi quy Logistic "
     "tốt hơn ở diện tích dưới đường cong ROC và ở điểm Brier, tức sai số xác suất nhỏ hơn. Độ nhạy "
     "của hai mô hình bằng nhau ở 89,29%, tương ứng việc cả hai cùng bỏ sót 3 trong 28 bản ghi có "
     "bệnh. Hình 1 và Hình 2 biểu diễn ma trận nhầm lẫn, đường cong ROC và đường cong "
     "Precision–Recall của hai mô hình.",
     indent_first=0.5)
para("Độ rộng khoảng tin cậy của độ chính xác là 16,4 điểm phần trăm với Hồi quy Logistic và 14,8 "
     "điểm phần trăm với XGBoost. Với 61 bản ghi, mỗi bản ghi tương ứng 1,64 điểm phần trăm, nên "
     "khoảng tin cậy rộng là hệ quả trực tiếp của cỡ mẫu. Ngoài ra, ROC-AUC trên tập kiểm tra (0,9567 "
     "và 0,9443) cao hơn rõ rệt so với ROC-AUC của kiểm định chéo lồng (0,8868 và 0,8860). Cỡ mẫu nhỏ "
     "không làm AUC tăng một cách hệ thống mà chỉ khiến nó dao động mạnh; mức chênh khoảng 0,07 cho "
     "thấy lần chia này có thể đã thuận lợi cho cả hai mô hình.",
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
        ["ROC-AUC", "0,9567", "[0,9004; 0,9968]", "0,9443", "[0,8799; 0,9892]"],
        ["Brier", "0,0847", "[0,0449; 0,1294]", "0,1086", "[0,0746; 0,1462]"],
    ],
    widths=[1.7, 1.3, 2.2, 1.3, 2.2], size=7.5)
para("Năm chỉ số đầu tính theo phần trăm; ROC-AUC và Brier tính theo tỉ lệ.",
     size=8, italic=True, space_before=2, indent_first=0)

caption("Hình 1. Ma trận nhầm lẫn của hai mô hình trên tập kiểm tra")
doc.add_picture("final_01a_confusion.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

caption("Hình 2. Đường cong ROC và Precision–Recall; đường chấm ngang là tỷ lệ dương tính của tập kiểm tra (28/61 ≈ 0,459)")
doc.add_picture("final_01b_roc_pr.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

heading("D. Kiểm định so sánh hai mô hình")
para("Bảng 5 tổng hợp ba phép kiểm định. Không phép kiểm định nào bác bỏ giả thuyết không, tức "
     "không phát hiện khác biệt giữa hai mô hình. Hiệu số được tính theo quy ước LR − XGB: chênh lệch "
     "điểm của độ chính xác là −3,28 điểm phần trăm, còn trung bình bootstrap là −3,17 điểm phần "
     "trăm. Hiệu số độ nhạy bằng đúng 0 vì cả hai mô hình bỏ sót cùng ba bản ghi.",
     indent_first=0.5)

caption("Bảng 5. Kiểm định so sánh hai mô hình trên cùng 61 bản ghi kiểm tra")
table(
    ["Kiểm định", "Giá trị", "Kết luận"],
    [
        ["McNemar chính xác", "b = 3; c = 1; p = 0,625", "Không bác bỏ H₀"],
        ["DeLong (AUC)", "z = +0,881; p = 0,378", "Không bác bỏ H₀"],
        ["Bootstrap chênh Accuracy (LR − XGB)", "−3,17 pp [−9,84; +3,28]", "CI chứa 0"],
    ],
    widths=[3.2, 3.4, 1.9], size=7.5)

heading("E. Độ ổn định")
para("Kiểm định chéo lồng cho ROC-AUC trung bình 0,8868 ± 0,0757 với Hồi quy Logistic và "
     "0,8860 ± 0,0742 với XGBoost. Hiệu số trung bình là 0,0008. Kiểm định Wilcoxon trên 20 cặp fold "
     "cho p = 0,936, nhưng vì các fold của kiểm định chéo lặp có phần chồng lấn, giá trị p này chỉ nên "
     "đọc theo hướng mô tả. Kết luận phù hợp là không phát hiện khác biệt về độ ổn định.",
     indent_first=0.5)

heading("F. Vai trò của RPP")
para("Các kiểm định trong mục này được thực hiện trên tập huấn luyện (n = 242) và hiệu số được tính "
     "theo chiều có bệnh trừ không bệnh. RPP trung bình ở nhóm không mắc bệnh là 20.419 ± 3.555 "
     "(n = 131) và ở nhóm có bệnh là 18.692 ± 4.165 (n = 111). Kiểm định Shapiro–Wilk cho thấy nhóm "
     "không bệnh phù hợp với phân phối chuẩn (p = 0,153) còn nhóm có bệnh thì không (p = 0,0021), nên "
     "cả hai phép kiểm định đều được báo cáo. Welch t-test cho p = 0,0007 và Mann–Whitney cho "
     "p = 0,0002. Cỡ hiệu ứng theo Cohen's d là −0,446 và hệ số rank-biserial là −0,281, cả hai đều ở "
     "mức nhỏ đến trung bình.",
     indent_first=0.5)
para("Sức mạnh đơn biến của ba biến liên quan được đo trên cùng tập huấn luyện: thalach đạt ROC-AUC "
     "0,7373 với Cohen's d = −0,889; RPP đạt 0,6407 với d = −0,446; trestbps đạt 0,5724 với "
     "d = +0,273. Như vậy phần lớn tín hiệu của RPP đến từ thalach.",
     indent_first=0.5)
para("Tương quan chỉ được tính cho năm biến liên tục, vì cp, thal và restecg là biến phân loại không "
     "có thứ tự tự nhiên nên hệ số tương quan với chúng không diễn giải được. RPP tương quan mạnh "
     "nhất với thalach (Pearson r = 0,736; Spearman ρ = 0,720) và trestbps (r = 0,647; ρ = 0,607); "
     "sau hiệu chỉnh Holm trên năm phép so sánh, chỉ hai tương quan này còn ý nghĩa (p = 6,6 × 10⁻⁴² "
     "và 1,7 × 10⁻²⁹), còn oldpeak (p = 0,073), chol (p = 0,177) và tuổi (p = 0,181) thì không. Với "
     "thalach và trestbps, tương quan là hệ quả cấu tạo vì RPP được định nghĩa bằng tích của hai "
     "biến, nên chỉ giá trị r được diễn giải.",
     indent_first=0.5)
para("Bảng 6 trình bày thực nghiệm đối chứng với năm cấu hình. Tham số được tối ưu trên cấu hình "
     "đầy đủ rồi giữ cố định cho cả năm, nên nếu có thiên vị thì thiên vị theo hướng có lợi cho cấu "
     "hình đầy đủ. Với Hồi quy Logistic, bỏ RPP cho Δ = +0,0005 với khoảng tin cậy chứa 0; chỉ giữ "
     "RPP cho −0,0036 với khoảng [−0,0218; +0,0140]. Với XGBoost, bỏ RPP cho Δ đúng bằng 0, còn chỉ "
     "giữ RPP cho +0,0050 với khoảng [−0,0071; +0,0212]. Ba dòng của XGBoost trùng giá trị vì cây bất "
     "biến với phép biến đổi đơn điệu như log và RPP không được chọn làm điểm chia; dòng tương tác "
     "khác đi (0,8955) vì đặc trưng mới có thể làm thay đổi điểm chia. Các khoảng tin cậy trong bảng "
     "được tính từ 15 fold chồng lấn nên chỉ nên đọc theo hướng mô tả.",
     indent_first=0.5)

caption("Bảng 6. Thực nghiệm đối chứng về vai trò của RPP (ROC-AUC, CV 5-fold × 3, tập huấn luyện)")
table(
    ["Cấu hình", "LR", "XGB", "Δ LR [CI 95%]", "Δ XGB [CI 95%]"],
    [
        ["Đầy đủ", "0,9008", "0,8958", "—", "—"],
        ["Bỏ RPP", "0,9012", "0,8958", "+0,0005 [−0,0017; +0,0046]", "0,0000"],
        ["Chỉ giữ RPP", "0,8971", "0,9008", "−0,0036 [−0,0218; +0,0140]", "+0,0050 [−0,0071; +0,0212]"],
        ["Tương tác z(trestbps)×z(thalach)", "0,8956", "0,8955", "−0,0052 [−0,0198; 0,0000]", "−0,0002"],
        ["log(RPP)", "0,9004", "0,8958", "−0,0003 [−0,0035; +0,0040]", "0,0000"],
    ],
    widths=[2.5, 1.0, 1.0, 1.8, 1.8], size=6.5)

heading("G. Độ nhạy của phép nội suy")
para("Phân tích độ nhạy được thực hiện trên cùng các fold của tập huấn luyện. Với KNN Imputer, "
     "ROC-AUC là 0,9008 với Hồi quy Logistic và 0,8958 với XGBoost. Thay bằng nội suy trung vị cho "
     "0,9007 và 0,8949. Loại bỏ các bản ghi khuyết cho 0,9000 và 0,8938; phương án này làm thay đổi "
     "chính tập được đánh giá nên chỉ nên xem là tham khảo. Với hai phương án nội suy, mức thay đổi "
     "không quá 0,0009; tính cả phương án loại bản ghi thì mức thay đổi lớn nhất là 0,002.",
     indent_first=0.5)

heading("H. Hiệu chuẩn và giải thích mô hình")
para("Điểm Brier của Hồi quy Logistic là 0,0847 và của XGBoost là 0,1086. Sai số hiệu chuẩn kỳ vọng "
     "tương ứng là 0,1045 với khoảng tin cậy bootstrap [0,0579; 0,1637] và 0,0857 với khoảng "
     "[0,0695; 0,1876]. Hai khoảng này chồng lấn gần như hoàn toàn, nên không thể kết luận mô hình nào "
     "hiệu chuẩn tốt hơn. Hình 3 cho thấy xác suất của Hồi quy Logistic phân tán về hai đầu với 35 "
     "trong 61 bản ghi dưới 0,10 hoặc trên 0,90, còn xác suất của XGBoost chỉ nằm trong khoảng "
     "0,101–0,942 với 7 bản ghi trên 0,90 và không có bản ghi nào dưới 0,10. Mức co rút mạnh do mô "
     "hình chỉ gồm 50 cây nông với tốc độ học 0,10 là nguyên nhân hợp lý khiến xác suất kém phân tán. "
     "Với 61 bản ghi, mỗi khoảng chỉ có khoảng 12 bản ghi, nên một bản ghi thay đổi nhãn đã làm tỉ lệ "
     "thực tế trong khoảng dịch khoảng 0,08; ECE vì vậy có phương sai lớn.",
     indent_first=0.5)
para("Về mức đóng góp của từng đặc trưng, Hồi quy Logistic cho hệ số lớn nhất ở thal_7.0 với "
     "W = 1,295, tương ứng OR = 3,65; tiếp theo là ca (W = 1,193; OR = 3,30), sex (1,180; 3,25) và "
     "cp_4.0 (1,117; 3,05). Hệ số này tính trên thang đã chuẩn hoá với sáu biến liên tục, còn ca và "
     "các biến nhị phân thay đổi theo một đơn vị gốc, nên OR giữa các nhóm biến không so sánh trực "
     "tiếp với nhau. XGBoost xếp hạng thal_7.0, cp_4.0 và ca ở ba vị trí đầu với gain lần lượt 0,234; "
     "0,196 và 0,156. Chỉ chín đặc trưng có gain dương; trestbps đứng thứ mười với gain bằng 0 và "
     "thuộc nhóm cộng tuyến đã nêu ở mục B, trong khi RPP không được dùng ở cây nào. Hình 4 biểu diễn "
     "mười đặc trưng lớn nhất của mỗi mô hình.",
     indent_first=0.5)

caption("Hình 3. Đường cong hiệu chuẩn và phân bố xác suất dự báo trên tập kiểm tra")
doc.add_picture("final_03_calibration.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

caption("Hình 4. Mười đặc trưng lớn nhất: hệ số W kèm OR của Hồi quy Logistic, và gain của XGBoost")
doc.add_picture("final_05_feature_importance.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

heading("I. Thảo luận")
para("Kết quả chính của nghiên cứu là không phát hiện mô hình nào vượt trội. Ba phép kiểm định trên "
     "cùng tập kiểm tra đều không bác bỏ giả thuyết không, và kiểm định chéo lồng cho hai giá trị "
     "ROC-AUC chênh nhau 0,0008. Hai mô hình có cùng độ nhạy 89,29% vì cùng bỏ sót ba bản ghi, nên "
     "lựa chọn giữa chúng không làm thay đổi số ca bệnh bị bỏ sót. Tuy vậy, cận dưới của khoảng tin "
     "cậy cho độ nhạy là 78,57%, nên độ nhạy thực tế có thể thấp hơn đáng kể so với giá trị điểm.",
     indent_first=0.5)
para("Việc XGBoost không vượt Hồi quy Logistic có thể giải thích từ cấu hình được chọn. Với độ sâu "
     "1, mỗi cây chỉ là một ngưỡng đơn, nên mô hình trở thành tổng của các ngưỡng và không chứa số "
     "hạng tương tác giữa các biến. ROC-AUC tốt nhất giảm dần khi tăng độ sâu (Bảng 3), gợi ý rằng "
     "với 242 bản ghi huấn luyện, dữ liệu chưa đủ tín hiệu tương tác để mô hình cây phức tạp hơn có "
     "lợi. Kết quả này phù hợp với các nghiên cứu trên cùng bộ dữ liệu gốc, nơi độ chính xác thường "
     "nằm trong khoảng 76–90% [7], [8].",
     indent_first=0.5)
para("Đối với RPP, chỉ số này khác biệt rõ giữa hai nhóm bệnh nhân với cỡ hiệu ứng nhỏ đến trung "
     "bình nhưng không mang thêm thông tin khi đã có trestbps và thalach. Hệ số phóng đại phương sai "
     "111,2 cho thấy hệ số hồi quy của RPP bất ổn do đa cộng tuyến, đây là hệ quả của việc RPP được "
     "định nghĩa bằng tích hai biến chứ không phải bằng chứng về lượng thông tin bổ sung. Việc thay "
     "RPP bằng số hạng tương tác của hai biến đã chuẩn hoá hoặc bằng log của tích đều không cải thiện "
     "kết quả. Cấu hình chỉ giữ RPP cũng không tạo ra khác biệt có ý nghĩa: hiệu số so với cấu hình "
     "đầy đủ là −0,0036 với Hồi quy Logistic và +0,0050 với XGBoost, cả hai khoảng tin cậy đều chứa "
     "0. Kết luận phù hợp là không phát hiện giảm hiệu năng khi bỏ RPP; với Hồi quy Logistic, mức "
     "giảm tối đa còn tương thích với dữ liệu là 0,0017 theo cận dưới của khoảng tin cậy.",
     indent_first=0.5)
para("Chiều của kết quả này ngược với nghiên cứu [10]: ở đây nhóm có bệnh có RPP thấp hơn, còn [10] "
     "báo cáo RPP cao đi cùng tử vong cao. Khác biệt có thể do bối cảnh đo. Nghiên cứu [10] đo RPP "
     "lúc nhập viện trên bệnh nhân hội chứng vành cấp, có thể phản ánh mức độ nặng của đợt cấp. "
     "Trong dữ liệu Cleveland, RPP lại kéo theo thalach, và nhóm có bệnh là nhóm có nhịp tim tối đa "
     "thấp hơn; như đã nêu ở mục F, ROC-AUC đơn biến của thalach cao hơn nhiều so với RPP. Nghiên cứu "
     "[11] dùng RPP cực đại trong một mô hình gồm 46 biến ở bối cảnh tập luyện, cũng khác với bài "
     "toán trên dữ liệu Cleveland.",
     indent_first=0.5)
para("Nghiên cứu có sáu hạn chế. Thứ nhất, kết quả chỉ dựa trên một lần chia tập với 61 bản ghi "
     "kiểm tra và ngưỡng phân loại cố định 0,5; một lần chia khác hoặc một ngưỡng khác có thể cho "
     "kết luận khác. Thứ hai, bộ dữ liệu Cleveland gồm bệnh nhân được chỉ định chụp mạch vành, không "
     "phải quần thể sàng lọc, nên kết quả không nên ngoại suy cho bối cảnh sàng lọc cộng đồng. Thứ "
     "ba, nhãn được gộp từ năm mức thành hai lớp, và nghiên cứu chưa có kiểm chứng trên một bộ dữ "
     "liệu độc lập. Thứ tư, RPP trong báo cáo là một xấp xỉ vì huyết áp được đo lúc nghỉ còn nhịp tim "
     "là giá trị tối đa khi gắng sức. Thứ năm, bộ nội suy chạy trên dữ liệu chưa chuẩn hoá nên khoảng "
     "cách giữa các bản ghi chịu ảnh hưởng của các biến có thang đo lớn; phân tích độ nhạy cho thấy "
     "ảnh hưởng này không vượt quá 0,002 ROC-AUC. Thứ sáu, tập kiểm tra nhỏ khiến công suất của các "
     "phép kiểm định thấp, các fold của kiểm định chéo lặp lại chồng lấn, và ECE có phương sai lớn; "
     "kết quả vì vậy chỉ nên đọc là không phát hiện khác biệt, không phải hai mô hình tương đương.",
     indent_first=0.5)

'''
s = s[:start] + NEW + s[end:]
p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi + viet lai muc III")
