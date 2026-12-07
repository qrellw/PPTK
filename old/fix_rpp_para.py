"""Viết lại đoạn so sánh cách đo RPP: nêu tên tác giả và logic."""
from docx import Document
from docx.shared import Pt

PATH = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"

NEW = (
    "RPP có thể được đo theo hai cách khác nhau. Zhou và cộng sự [10] tính RPP từ nhịp tim và huyết áp "
    "tâm thu đo cùng thời điểm khi bệnh nhân nhập viện, còn Na và cộng sự [11] dùng RPP cực đại, với cả "
    "hai đại lượng được đo tại đỉnh gắng sức. Bộ dữ liệu Cleveland chỉ có huyết áp tâm thu lúc nghỉ và "
    "nhịp tim tối đa khi gắng sức, tức hai đại lượng không cùng trạng thái sinh lý. Vì vậy chỉ số dùng "
    "trong báo cáo này là một xấp xỉ của RPP cực đại, và cần được đọc như một biến tổng hợp từ hai phép "
    "đo riêng lẻ chứ không phải một đại lượng sinh lý đơn nhất."
)

doc = Document(PATH)
done = False
for para in doc.paragraphs:
    if para.text.strip().startswith("Tài liệu dùng hai cách đo"):
        size = para.runs[0].font.size.pt if para.runs and para.runs[0].font.size else 13
        for r in list(para.runs):
            r._element.getparent().remove(r._element)
        run = para.add_run(NEW)
        run.font.size = Pt(size)
        run.font.name = "Times New Roman"
        print("da viet lai | size", size, "| tu", len(NEW.split()))
        done = True
        break

if not done:
    print("KHONG TIM THAY doan can sua")
doc.save(PATH)
print("saved")
