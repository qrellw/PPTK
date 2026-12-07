"""Vòng 8: bỏ đặc trưng hình ảnh, DOI, câu chữ, layout bảng/hình."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:90]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- caption: giữ chú thích đi liền hình ----------
rep('''def caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER''',
'''def caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER''')

# ---------- tiêu đề: nguy cơ -> bệnh ----------
rep('para("DỰ ĐOÁN NGUY CƠ BỆNH MẠCH VÀNH: VAI TRÒ CỦA CHỈ SỐ HUYẾT ĐỘNG RPP",',
    'para("DỰ ĐOÁN BỆNH MẠCH VÀNH: VAI TRÒ CỦA CHỈ SỐ HUYẾT ĐỘNG RPP",')

# ---------- Tóm tắt ----------
rep('"Bệnh mạch vành là một trong những nguyên nhân tử vong hàng đầu, trong khi các phương pháp "\n'
    '    "chẩn đoán hiện hành đòi hỏi thiết bị đắt tiền và có tính xâm lấn. Nghiên cứu này xây dựng một "\n'
    '    "quy trình dự đoán nguy cơ bệnh mạch vành trên bộ dữ liệu Cleveland gồm 303 bệnh nhân, đồng thời "',
    '"Bệnh mạch vành là một trong những nguyên nhân tử vong hàng đầu, trong khi các phương pháp "\n'
    '    "chẩn đoán hiện hành thường đòi hỏi thiết bị đắt tiền và có tính xâm lấn. Nghiên cứu này xây "\n'
    '    "dựng một quy trình dự đoán bệnh mạch vành trên bộ dữ liệu Cleveland gồm 303 bệnh nhân, đồng thời "')

rep('"88,52% (80,33–95,12); cả hai có cùng độ nhạy 89,29%. Không phát hiện khác biệt có ý nghĩa "\n'
    '    "(McNemar p = 0,625; DeLong p = 0,378), và kiểm định chéo lồng cho hai giá trị ROC-AUC 0,8868 "\n'
    '    "và 0,8860.',
    '"88,52% (80,33–95,12); cả hai có cùng độ nhạy 89,29%. Không phát hiện khác biệt có ý nghĩa về độ "\n'
    '    "chính xác và ROC-AUC (McNemar p = 0,625; DeLong p = 0,378), và kiểm định chéo lồng cho hai giá "\n'
    '    "trị ROC-AUC 0,8868 và 0,8860.')

rep('"hiệu năng dự báo. Hồi quy Logistic có sai số xác suất nhỏ hơn XGBoost (ΔBrier −0,0240; CI 95%: "\n'
    '    "−0,0462 đến −0,0015). Kết quả cho thấy trên dữ liệu nhỏ, mô hình tuyến tính có chuẩn phạt vẫn "\n'
    '    "tương đương mô hình cây, và việc báo cáo kèm khoảng tin cậy là cần thiết để tránh diễn giải "\n'
    '    "quá mức một con số đơn lẻ.")',
    '"hiệu năng dự báo. Điểm Brier của Hồi quy Logistic thấp hơn XGBoost (ΔBrier −0,0240; CI 95%: "\n'
    '    "−0,0462 đến −0,0015), nhưng chênh lệch này chưa hiệu chỉnh đa kiểm định và ECE không phân biệt "\n'
    '    "được hai mô hình. Các đặc trưng mạnh nhất là kết quả của kỹ thuật hình ảnh (ca, thal), nên mô "\n'
    '    "hình chưa phải là công cụ sàng lọc chi phí thấp. Kết quả cho thấy trên dữ liệu nhỏ, không phát "\n'
    '    "hiện khác biệt về độ chính xác và ROC-AUC giữa mô hình tuyến tính có chuẩn phạt và mô hình cây, "\n'
    '    "và việc báo cáo kèm khoảng tin cậy là cần thiết để tránh diễn giải quá mức một con số đơn lẻ.")')

# ---------- Đóng góp thứ nhất ----------
rep('"ba đóng góp chính. Thứ nhất, toàn bộ phép biến đổi tiền xử lý được ước lượng chỉ trên tập "\n'
    '     "huấn luyện, nhằm hạn chế rò rỉ dữ liệu từ tập kiểm tra. Thứ hai, vai trò của RPP được định "',
    '"ba đóng góp chính. Thứ nhất, quy trình được tổ chức thành một pipeline trong đó mọi phép biến "\n'
    '     "đổi có ước lượng tham số chỉ được ước lượng trên tập huấn luyện; đây là điều kiện cần để kết "\n'
    '     "quả kiểm định chéo phản ánh đúng hiệu năng ngoài mẫu. Thứ hai, vai trò của RPP được định "')

# ---------- Thảo luận: "cách duy nhất" và "cơ chế" ----------
rep('"RPP là cách duy nhất để biểu diễn một số hạng tích; việc RPP có gain bằng 0 là bằng chứng bổ "',
    '"RPP là một cách biểu diễn gọn cho số hạng tích; việc RPP có gain bằng 0 là bằng chứng bổ "')

rep('"định nghĩa bằng tích hai biến chứ không phải bằng chứng về lượng thông tin bổ sung. Cơ chế của "\n'
    '     "kết quả này nằm ở hai thành phần: nhóm có bệnh có trestbps cao hơn (d = +0,273) nhưng "',
    '"định nghĩa bằng tích hai biến chứ không phải bằng chứng về lượng thông tin bổ sung. Một cách "\n'
    '     "giải thích phù hợp với số liệu là hai thành phần tác động ngược chiều: nhóm có bệnh có "\n'
    '     "trestbps cao hơn (d = +0,273) nhưng "')

# ---------- F: đơn vị RPP ----------
rep('"theo chiều có bệnh trừ không bệnh. RPP trung bình ở nhóm không mắc bệnh là 20.419 ± 3.555 "',
    '"theo chiều có bệnh trừ không bệnh. RPP có đơn vị mmHg·nhịp/phút; trung bình ở nhóm không mắc "\n'
    '     "bệnh là 20.419 ± 3.555 "')

# ---------- Phương pháp: bốn chỉ số, bỏ Wilcoxon, thêm MinMax ----------
rep('"từng chỉ số cũng được ước lượng bằng bootstrap có cặp để kiểm tra khoảng tin cậy có chứa 0.",',
    '"bốn chỉ số (Accuracy, F1, ROC-AUC và Brier) cũng được ước lượng bằng bootstrap có cặp để kiểm "\n'
    '     "tra khoảng tin cậy có chứa 0.",')

rep('"số được tính theo cặp fold kèm khoảng tin cậy và kiểm định Wilcoxon trên 15 fold.",',
    '"số được tính theo cặp fold kèm khoảng tin cậy.",')

rep('"phép nội suy được kiểm tra bằng cách so sánh với nội suy trung vị và với phương án loại bỏ "\n'
    '     "sáu bản ghi khuyết.",',
    '"phép nội suy được kiểm tra bằng cách so sánh với nội suy trung vị, với phương án loại bỏ sáu bản "\n'
    '     "ghi khuyết, và với phương án chuẩn hoá MinMax toàn bộ biến trước khi nội suy.",')

# ---------- Phương pháp: bỏ câu co rút (đã có ở III.H) ----------
rep('"rút mạnh do số cây ít và tốc độ học thấp, mức xác suất dự báo của mô hình này bị dịch "\n'
    '     "chuyển và kém phân tán; trọng số 1,18 chỉ gây dịch nhẹ, nên Brier và ECE của hai mô hình "\n'
    '     "không hoàn toàn so sánh trực tiếp được. Khoảng tin cậy cho ECE được ước lượng bằng "\n'
    '     "bootstrap trên tập kiểm tra.",',
    '"rút mạnh của mô hình, mức xác suất dự báo bị dịch chuyển và kém phân tán; trọng số 1,18 chỉ gây "\n'
    '     "dịch nhẹ, nên Brier và ECE của hai mô hình không hoàn toàn so sánh trực tiếp được. Khoảng tin "\n'
    '     "cậy cho ECE được ước lượng bằng bootstrap trên tập kiểm tra.",')

# ---------- Bảng 1: tiêu đề cột + bề rộng ----------
rep('    ["Biến", "Ý nghĩa", "Kiểu", "Khuyết"],', '    ["Biến", "Ý nghĩa", "Kiểu", "Thiếu"],')
rep('    widths=[1.7, 4.1, 1.5, 0.9])', '    widths=[1.6, 3.9, 1.4, 1.1])')

# ---------- Bảng 3: bề rộng ----------
rep('    widths=[1.3, 3.4, 3.6, 1.3], size=7.5)', '    widths=[1.1, 3.2, 3.5, 1.4], size=7)')

# ---------- Bảng 6: gộp Δ và CI vào một cột ----------
rep('''    ["Cấu hình", "LR", "XGB", "Δ LR [CI 95%]", "Δ XGB [CI 95%]"],
    [
        ["Đầy đủ", "0,9008", "0,8958", "—", "—"],
        ["Bỏ RPP", "0,9012", "0,8958", "+0,0005 [−0,0017; +0,0046]", "0,0000"],
        ["Chỉ giữ RPP", "0,8971", "0,9008", "−0,0036 [−0,0218; +0,0140]", "+0,0050 [−0,0071; +0,0212]"],
        ["Tương tác z(trestbps)×z(thalach)", "0,8956", "0,8955", "−0,0052 [−0,0198; 0,0000]", "−0,0002"],
        ["log(RPP)", "0,9004", "0,8958", "−0,0003 [−0,0035; +0,0040]", "0,0000"],
    ],
    widths=[2.5, 1.0, 1.0, 1.8, 1.8], size=6.5)''',
'''    ["Cấu hình", "LR", "XGB", "Δ so với đầy đủ (LR; XGB) [CI 95%]"],
    [
        ["Đầy đủ", "0,9008", "0,8958", "—"],
        ["Bỏ RPP", "0,9012", "0,8958", "+0,0005; 0,0000 [−0,0017; +0,0046]"],
        ["Chỉ giữ RPP", "0,8971", "0,9008", "−0,0036; +0,0050 [−0,0218; +0,0140] / [−0,0071; +0,0212]"],
        ["Tương tác z×z", "0,8956", "0,8955", "−0,0052; −0,0002 [−0,0198; 0,0000]"],
        ["log(RPP)", "0,9004", "0,8958", "−0,0003; 0,0000 [−0,0035; +0,0040]"],
    ],
    widths=[2.0, 1.0, 1.0, 4.0], size=6.5)''')

# ---------- tiêu đề mục: đổi H,I -> I,J rồi chèn H mới ----------
rep('heading("H. Hiệu chuẩn và giải thích mô hình")', 'heading("I. Hiệu chuẩn và giải thích mô hình")')
rep('heading("I. Thảo luận")', 'heading("J. Thảo luận")')

NEWH = r'''
heading("H. Cấu hình không dùng đặc trưng hình ảnh")
para("Hai đặc trưng có mức đóng góp lớn nhất ở cả hai mô hình là ca và thal, nhưng cả hai đều là kết "
     "quả của kỹ thuật hình ảnh: ca là số mạch vành chính quan sát được qua soi huỳnh quang, còn thal "
     "là kết quả xạ hình tưới máu cơ tim. Đây cũng là loại thông tin gần với cách nhãn được xác lập. "
     "Để kiểm tra ảnh hưởng của nhóm đặc trưng này, một cấu hình thứ hai được chạy với hai biến đó bị "
     "loại bỏ, giữ nguyên toàn bộ quy trình còn lại.",
     indent_first=0.5)
para("Sau khi bỏ ca và thal, số đặc trưng giảm từ 19 xuống 16. ROC-AUC chéo giảm từ 0,9079 xuống "
     "0,8554 với Hồi quy Logistic và từ 0,8995 xuống 0,8414 với XGBoost. Trên tập kiểm tra, độ chính "
     "xác của Hồi quy Logistic là 90,16% với độ nhạy 92,86% và độ đặc hiệu 87,88%; của XGBoost là "
     "86,89%, 89,29% và 84,85%. ROC-AUC trên tập kiểm tra lần lượt là 0,9426 và 0,9497, còn điểm "
     "Brier là 0,0983 và 0,1111. Việc giảm ROC-AUC chéo khoảng 0,05 cho thấy hai đặc trưng hình ảnh "
     "mang phần lớn tín hiệu phân biệt của bộ dữ liệu.",
     indent_first=0.5)
para("Trên bộ đặc trưng không có hình ảnh, vai trò của RPP thay đổi theo hướng có lợi hơn. Bỏ RPP làm "
     "ROC-AUC đổi +0,0009 với Hồi quy Logistic và +0,0008 với XGBoost; chỉ giữ RPP cho +0,0011 và "
     "+0,0101. Các chênh lệch này vẫn nằm trong phạm vi nhiễu của kiểm định chéo, nhưng chiều của "
     "chúng khác với cấu hình đầy đủ, nơi bỏ RPP không làm giảm hiệu năng. Nói cách khác, kết luận "
     "về RPP phụ thuộc vào việc mô hình đã có các đặc trưng hình ảnh mạnh hay chưa.",
     indent_first=0.5)
'''
anchor = 'heading("I. Hiệu chuẩn và giải thích mô hình")'
assert s.count(anchor) == 1
s = s.replace(anchor, NEWH.strip("\n") + "\n\n" + anchor)
n += 1

# ---------- Hạn chế: thêm mục về đặc trưng hình ảnh ----------
rep('"phải quần thể sàng lọc, nên kết quả không nên ngoại suy cho bối cảnh sàng lọc cộng đồng. Thứ "',
    '"phải quần thể sàng lọc, nên kết quả không nên ngoại suy cho bối cảnh sàng lọc cộng đồng. Hơn "\n'
    '     "nữa, hai đặc trưng mạnh nhất là ca và thal đều là kết quả của kỹ thuật hình ảnh đắt tiền, "\n'
    '     "nên mô hình chưa phải là công cụ chi phí thấp; cấu hình bỏ hai đặc trưng này cho ROC-AUC "\n'
    '     "chéo thấp hơn khoảng 0,05. Thứ "')

# ---------- Kết luận ----------
rep('"được gói trong một pipeline, nhờ đó kiểm định chéo không bị rò rỉ dữ liệu. Kết quả tái lập được "\n'
    '     "với trạng thái ngẫu nhiên cố định và mã nguồn được đính kèm.",',
    '"được gói trong một pipeline, nhờ đó giảm thiểu rò rỉ dữ liệu từ bước tiền xử lý. Kết quả tái lập "\n'
    '     "được với trạng thái ngẫu nhiên cố định; mã nguồn được công bố tại "\n'
    '     "https://github.com/hoangdeptraibodoi1234/DoAn_TimMach.",')

rep('"năng dự báo; hai thành phần của nó tác động ngược chiều nên tích bị triệt tiêu một phần, và RPP "\n'
    '     "không được chọn làm điểm chia trong mô hình cây. Thứ ba, khác biệt duy nhất vượt nhiễu là sai số "\n'
    '     "xác suất: Hồi quy Logistic có điểm Brier thấp hơn XGBoost với khoảng tin cậy không chứa 0.",',
    '"năng dự báo; hai thành phần của nó tác động ngược chiều nên tích bị triệt tiêu một phần, và RPP "\n'
    '     "không được chọn làm điểm chia trong mô hình cây. Thứ ba, điểm Brier của Hồi quy Logistic thấp "\n'
    '     "hơn XGBoost với khoảng tin cậy không chứa 0, nhưng đây là một trong bốn phép so sánh chưa hiệu "\n'
    '     "chỉnh đa kiểm định và ECE không phân biệt được hai mô hình.",')

rep('"kết luận khác. Thứ hai, bộ dữ liệu Cleveland gồm bệnh nhân được chỉ định chụp mạch vành, không "\n'
    '     "phải quần thể sàng lọc',
    '"kết luận khác. Thứ hai, bộ dữ liệu Cleveland gồm bệnh nhân được chỉ định chụp mạch vành, không "\n'
    '     "phải quần thể sàng lọc')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi")
