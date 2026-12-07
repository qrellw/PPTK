"""Thêm Tóm tắt, Keywords và mục IV."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:80]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- Tóm tắt + Keywords: chèn sau khối MSSV ----------
anchor = '''# ================= I. GIOI THIEU ================='''
ABS = r'''
# ================= TOM TAT =================
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(2)
p.paragraph_format.space_after = Pt(6)
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
r = p.add_run("Tóm tắt — ")
r.bold = True
r.font.size = Pt(9.5)
r.font.name = "Times New Roman"
r2 = p.add_run(
    "Bệnh mạch vành là một trong những nguyên nhân tử vong hàng đầu, trong khi các phương pháp "
    "chẩn đoán hiện hành đòi hỏi thiết bị đắt tiền và có tính xâm lấn. Nghiên cứu này xây dựng một "
    "quy trình dự đoán nguy cơ bệnh mạch vành trên bộ dữ liệu Cleveland gồm 303 bệnh nhân, đồng thời "
    "đánh giá vai trò của chỉ số huyết động RPP. Dữ liệu được chia theo tỉ lệ 80:20 với phân tầng; "
    "giá trị khuyết được nội suy bằng KNN với k = 5 chỉ trên tập huấn luyện; toàn bộ phép biến đổi "
    "được gói trong một pipeline để tránh rò rỉ dữ liệu. Hai mô hình Hồi quy Logistic và XGBoost "
    "được tinh chỉnh bằng tìm kiếm lưới 5-fold, sau đó đánh giá trên 61 bản ghi kiểm tra bằng bảy "
    "chỉ số kèm khoảng tin cậy bootstrap 1.000 lần, kiểm định McNemar, kiểm định DeLong và đánh giá "
    "độ hiệu chuẩn. Hồi quy Logistic đạt độ chính xác 85,25% (CI 95%: 77,01–93,44) và XGBoost đạt "
    "88,52% (80,33–95,12); cả hai có cùng độ nhạy 89,29%. Không phát hiện khác biệt có ý nghĩa "
    "(McNemar p = 0,625; DeLong p = 0,378), và kiểm định chéo lồng cho hai giá trị ROC-AUC 0,8868 "
    "và 0,8860. RPP khác biệt rõ giữa hai nhóm bệnh nhân (Cohen's d = −0,446) nhưng không cải thiện "
    "hiệu năng dự báo. Hồi quy Logistic có sai số xác suất nhỏ hơn XGBoost (ΔBrier −0,0240; CI 95%: "
    "−0,0462 đến −0,0015). Kết quả cho thấy trên dữ liệu nhỏ, mô hình tuyến tính có chuẩn phạt vẫn "
    "tương đương mô hình cây, và việc báo cáo kèm khoảng tin cậy là cần thiết để tránh diễn giải "
    "quá mức một con số đơn lẻ.")
r2.font.size = Pt(9.5)
r2.font.name = "Times New Roman"

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(8)
r = p.add_run("Từ khoá: ")
r.bold = True
r.font.size = Pt(9)
r.font.name = "Times New Roman"
r2 = p.add_run("bệnh mạch vành, học máy, XGBoost, RPP, khoảng tin cậy, hiệu chuẩn xác suất.")
r2.font.size = Pt(9)
r2.italic = True
r2.font.name = "Times New Roman"

# ================= I. GIOI THIEU ================='''
assert s.count(anchor) == 1
s = s.replace(anchor, ABS.strip("\n"))
n += 1

# ---------- Mục IV ----------
V = r'''
# ================= IV. KET LUAN =================
heading("IV. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")
para("Nghiên cứu đã xây dựng một quy trình dự đoán nguy cơ bệnh mạch vành trên bộ dữ liệu Cleveland "
     "gốc, trong đó mọi phép biến đổi có ước lượng tham số chỉ được thực hiện trên tập huấn luyện và "
     "được gói trong một pipeline, nhờ đó kiểm định chéo không bị rò rỉ dữ liệu. Kết quả tái lập được "
     "với trạng thái ngẫu nhiên cố định và mã nguồn được đính kèm.",
     indent_first=0.5)
para("Có ba kết quả chính. Thứ nhất, không phát hiện mô hình nào vượt trội: ba phép kiểm định trên "
     "tập kiểm tra đều không bác bỏ giả thuyết không, và kiểm định chéo lồng cho hai giá trị ROC-AUC "
     "chênh nhau 0,0008. Thứ hai, RPP khác biệt rõ giữa hai nhóm bệnh nhân nhưng không cải thiện hiệu "
     "năng dự báo; hai thành phần của nó tác động ngược chiều nên tích bị triệt tiêu một phần, và RPP "
     "không được chọn làm điểm chia trong mô hình cây. Thứ ba, khác biệt duy nhất vượt nhiễu là sai số "
     "xác suất: Hồi quy Logistic có điểm Brier thấp hơn XGBoost với khoảng tin cậy không chứa 0.",
     indent_first=0.5)
para("Về mặt phương pháp, kết quả cho thấy với 303 bản ghi và 19 đặc trưng, một mô hình tuyến tính có "
     "chuẩn phạt tương đương với một mô hình cây được tinh chỉnh. Việc báo cáo kèm khoảng tin cậy và "
     "kiểm định thống kê giúp phân biệt khác biệt thật với dao động lấy mẫu, điều mà cách báo cáo một "
     "giá trị ước lượng điểm duy nhất không làm được.",
     indent_first=0.5)
para("Năm hướng phát triển được đề xuất. Thứ nhất, kiểm chứng lại trên một bộ dữ liệu độc lập hoặc "
     "dữ liệu thu thập tại cơ sở y tế trong nước, do bộ dữ liệu hiện tại chỉ gồm bệnh nhân được chỉ "
     "định chụp mạch vành. Thứ hai, hiệu chỉnh xác suất sau huấn luyện bằng Platt scaling hoặc hồi quy "
     "isotonic, và chọn ngưỡng phân loại theo chi phí lâm sàng thay vì cố định 0,5. Thứ ba, đo RPP "
     "đúng cách với huyết áp tại đỉnh gắng sức để kiểm định lại kết luận về chỉ số này. Thứ tư, khai "
     "thác nhãn gốc năm mức thay vì nhị phân hoá. Thứ năm, sau khi có kiểm chứng ngoài, có thể xét tích "
     "hợp mô hình vào hệ thống nhúng hoặc thiết bị đeo tay kết hợp cảm biến nhịp tim và huyết áp không "
     "xâm lấn.",
     indent_first=0.5)

# ================= TAI LIEU THAM KHAO ================='''
anchor2 = "# ================= TAI LIEU THAM KHAO ================="
assert s.count(anchor2) == 1
s = s.replace(anchor2, V.strip("\n"))
n += 1

p.write_text(s, encoding="utf-8")
print(f"da them {n} khoi")
