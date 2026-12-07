"""Thay Tóm tắt bằng bản gọn (~190 từ, 7 con số)."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")

start = s.index("# ================= TOM TAT =================")
end = s.index("# ================= I. GIOI THIEU =================")

NEW = r'''# ================= TOM TAT =================
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(2)
p.paragraph_format.space_after = Pt(6)
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
r = p.add_run("Tóm tắt — ")
r.bold = True
r.font.size = Pt(9.5)
r.font.name = "Times New Roman"
r2 = p.add_run(
    "Bệnh mạch vành là nguyên nhân tử vong hàng đầu và việc phát hiện sớm vẫn phụ thuộc vào kỹ thuật "
    "hình ảnh đắt tiền. Nghiên cứu này so sánh hiệu năng của Hồi quy Logistic và XGBoost trong dự "
    "đoán bệnh mạch vành trên bộ dữ liệu Cleveland gồm 303 bệnh nhân, đồng thời đánh giá vai trò của "
    "chỉ số huyết động RPP. Mọi phép biến đổi có ước lượng tham số chỉ được thực hiện trên tập huấn "
    "luyện và gói trong một pipeline; hai mô hình được tinh chỉnh bằng tìm kiếm lưới 5-fold rồi đánh "
    "giá trên 61 bản ghi kiểm tra bằng bảy chỉ số kèm khoảng tin cậy bootstrap, kiểm định McNemar, "
    "kiểm định DeLong và đánh giá độ hiệu chuẩn. Hồi quy Logistic đạt độ chính xác 85,25% và XGBoost "
    "88,52%, nhưng không phát hiện khác biệt có ý nghĩa (McNemar p = 0,625; DeLong p = 0,378); kiểm "
    "định chéo lồng cho hai giá trị ROC-AUC 0,8868 và 0,8860. RPP khác biệt rõ giữa hai nhóm bệnh "
    "nhân (Cohen's d = −0,446) nhưng không cải thiện hiệu năng dự đoán. Các đặc trưng mạnh nhất là "
    "kết quả của kỹ thuật hình ảnh, nên mô hình chưa phải công cụ sàng lọc chi phí thấp.")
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

s = s[:start] + NEW + s[end:]
p.write_text(s, encoding="utf-8")
print("da thay abstract")

# đếm nhanh
import re
m = re.search(r'"Bệnh mạch vành là nguyên nhân tử vong hàng đầu(.*?)công cụ sàng lọc chi phí thấp\."\)', NEW, re.S)
print("so tu abstract ~", len(re.findall(r'\w+', m.group(0))) if m else "?")
