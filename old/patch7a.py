"""Phản biện vòng 5: sửa số, lập luận, hình, hạn chế."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:90]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- Intro: "sàng lọc" -> "phát hiện sớm" ----------
rep('"đoạn đầu thường không biểu hiện triệu chứng rõ ràng, nên việc phát hiện kịp thời đòi hỏi "\n'
    '     "những công cụ sàng lọc có chi phí thấp [6].",',
    '"đoạn đầu thường không biểu hiện triệu chứng rõ ràng, nên việc phát hiện kịp thời đòi hỏi "\n'
    '     "những công cụ hỗ trợ phát hiện sớm có chi phí thấp [6].",')

# ---------- III.C: Brier thấp hơn mới tốt + dẫn Hình 1, 2 ----------
rep('para("Bảng 4 trình bày bảy chỉ số trên 61 bản ghi kiểm tra, kèm khoảng tin cậy 95% từ bootstrap. "\n'
    '     "XGBoost cao hơn ở độ chính xác, độ chính xác dương tính, độ đặc hiệu và F1; Hồi quy Logistic "\n'
    '     "cao hơn ở diện tích dưới đường cong ROC và điểm Brier. Độ nhạy của hai mô hình bằng nhau ở "\n'
    '     "89,29%, tương ứng việc cả hai cùng bỏ sót 3 trong 28 bản ghi có bệnh.",',
    'para("Bảng 4 trình bày bảy chỉ số trên 61 bản ghi kiểm tra, kèm khoảng tin cậy 95% từ bootstrap. "\n'
    '     "XGBoost cao hơn ở độ chính xác, độ chính xác dương tính, độ đặc hiệu và F1; Hồi quy Logistic "\n'
    '     "tốt hơn ở diện tích dưới đường cong ROC và ở điểm Brier, tức sai số xác suất nhỏ hơn. Độ nhạy "\n'
    '     "của hai mô hình bằng nhau ở 89,29%, tương ứng việc cả hai cùng bỏ sót 3 trong 28 bản ghi có "\n'
    '     "bệnh. Hình 1 và Hình 2 biểu diễn ma trận nhầm lẫn, đường cong ROC và đường cong "\n'
    '     "Precision–Recall của hai mô hình.",')

# ---------- Bảng 4: AUC, Brier dạng tỉ lệ ----------
rep('        ["ROC-AUC", "95,67", "[90,04; 99,68]", "94,43", "[87,99; 98,92]"],\n'
    '        ["Brier", "0,0847", "[0,0449; 0,1294]", "0,1086", "[0,0746; 0,1462]"],',
    '        ["ROC-AUC", "0,9567", "[0,9004; 0,9968]", "0,9443", "[0,8799; 0,9892]"],\n'
    '        ["Brier", "0,0847", "[0,0449; 0,1294]", "0,1086", "[0,0746; 0,1462]"],')

rep('    widths=[1.7, 1.3, 2.2, 1.3, 2.2], size=7.5)\n',
    '    widths=[1.7, 1.3, 2.2, 1.3, 2.2], size=7.5)\n'
    'para("Năm chỉ số đầu tính theo phần trăm; ROC-AUC và Brier tính theo tỉ lệ.",\n'
    '     size=8, italic=True, space_before=2, indent_first=0)\n')

# ---------- III.D: quy ước dấu + "không phát hiện khác biệt" ----------
rep('para("Bảng 5 tổng hợp ba phép kiểm định. Không phép kiểm định nào bác bỏ giả thuyết không: hai mô "\n'
    '     "hình không khác nhau về tỉ lệ dự đoán đúng, không khác nhau về diện tích dưới đường cong ROC, "\n'
    '     "và khoảng tin cậy của hiệu số đều chứa 0. Hiệu số độ nhạy bằng đúng 0 vì cả hai mô hình bỏ sót "\n'
    '     "cùng ba bản ghi.",',
    'para("Bảng 5 tổng hợp ba phép kiểm định. Không phép kiểm định nào bác bỏ giả thuyết không, tức "\n'
    '     "không phát hiện khác biệt giữa hai mô hình. Hiệu số được tính theo quy ước LR − XGB: chênh lệch "\n'
    '     "điểm của độ chính xác là −3,28 điểm phần trăm, còn trung bình bootstrap là −3,17 điểm phần "\n'
    '     "trăm. Hiệu số độ nhạy bằng đúng 0 vì cả hai mô hình bỏ sót cùng ba bản ghi.",')

rep('        ["Bootstrap chênh Accuracy", "−3,17 pp [−9,84; +3,28]", "CI chứa 0"],',
    '        ["Bootstrap chênh Accuracy (LR − XGB)", "−3,17 pp [−9,84; +3,28]", "CI chứa 0"],')

# ---------- III.E: không phát hiện khác biệt + Wilcoxon mô tả + AUC test lạc quan ----------
rep('para("Kiểm định chéo lồng cho ROC-AUC trung bình 0,8868 ± 0,0757 với Hồi quy Logistic và "\n'
    '     "0,8860 ± 0,0742 với XGBoost. Hiệu số trung bình là 0,0008 và kiểm định Wilcoxon trên 20 cặp "\n'
    '     "fold cho p = 0,936. Hai mô hình vì vậy không khác nhau về độ ổn định.",',
    'para("Kiểm định chéo lồng cho ROC-AUC trung bình 0,8868 ± 0,0757 với Hồi quy Logistic và "\n'
    '     "0,8860 ± 0,0742 với XGBoost. Hiệu số trung bình là 0,0008. Kiểm định Wilcoxon trên 20 cặp "\n'
    '     "fold cho p = 0,936, nhưng vì các fold của kiểm định chéo lặp có phần chồng lấn, giá trị p này "\n'
    '     "chỉ nên đọc theo hướng mô tả. Kết luận phù hợp là không phát hiện khác biệt về độ ổn định.",')

rep('para("Độ rộng khoảng tin cậy của độ chính xác là 16,4 điểm phần trăm với Hồi quy Logistic và 14,8 "\n'
    '     "điểm phần trăm với XGBoost. Với 61 bản ghi, mỗi bản ghi tương ứng 1,64 điểm phần trăm, nên "\n'
    '     "khoảng tin cậy rộng là hệ quả trực tiếp của cỡ mẫu chứ không phải dấu hiệu mô hình bất ổn.",',
    'para("Độ rộng khoảng tin cậy của độ chính xác là 16,4 điểm phần trăm với Hồi quy Logistic và 14,8 "\n'
    '     "điểm phần trăm với XGBoost. Với 61 bản ghi, mỗi bản ghi tương ứng 1,64 điểm phần trăm, nên "\n'
    '     "khoảng tin cậy rộng là hệ quả trực tiếp của cỡ mẫu chứ không phải dấu hiệu mô hình bất ổn. Cũng "\n'
    '     "vì vậy, ROC-AUC trên tập kiểm tra (0,9567 và 0,9443) cao hơn rõ rệt so với ROC-AUC của kiểm "\n'
    '     "định chéo lồng (0,8868 và 0,8860); chênh lệch này cho thấy tập kiểm tra 61 bản ghi có thể đã "\n'
    '     "cho kết quả lạc quan.",')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi (phan 1)")
