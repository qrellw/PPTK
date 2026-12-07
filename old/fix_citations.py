"""Đồng bộ cách trích [10], [11]: nêu tên tác giả."""
from docx import Document
from docx.shared import Pt

PATH = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"

P17 = (
    "Một hướng tiếp cận khác để nâng cao chất lượng dự đoán là bổ sung các chỉ số sinh lý phái sinh, "
    "trong đó có tích số nhịp tim – huyết áp (Rate–Pressure Product, RPP). Chỉ số này phản ánh mức tiêu "
    "thụ oxy của cơ tim và đã được báo cáo có giá trị tiên lượng trên nhóm bệnh nhân hội chứng vành "
    "cấp. Zhou và cộng sự [10] báo cáo trên 1.301 bệnh nhân được can thiệp PCI rằng nhóm có RPP vượt "
    "ngưỡng 10,8 (đơn vị ×10³ mmHg·nhịp/phút) chịu odds tử vong nội viện cao gấp 4,33 lần so với nhóm "
    "thấp nhất (95% CI: 1,10–17,01; p = 0,036). Na và cộng sự [11] xây dựng một mô hình phân tầng "
    "nguy cơ trên 46 biến số thu thập từ nghiệm pháp gắng sức tim phổi, trong đó RPP cực đại nằm trong "
    "nhóm 20 đặc trưng quan trọng nhất. Trong phạm vi tài liệu được khảo sát cho báo cáo này, chưa thấy "
    "nghiên cứu nào đưa RPP vào một mô hình dự đoán bệnh mạch vành trên dữ liệu lâm sàng thông thường, "
    "đồng thời định lượng mức đóng góp của chỉ số này so với các thành phần cấu thành nên nó."
)

P107 = (
    "Chiều của kết quả này ngược với Zhou và cộng sự [10]: ở đây nhóm có bệnh có RPP thấp hơn, còn "
    "nhóm tác giả đó báo cáo RPP cao đi cùng tử vong cao. Khác biệt có thể do bối cảnh đo. Zhou và "
    "cộng sự đo RPP lúc nhập viện trên bệnh nhân hội chứng vành cấp, có thể phản ánh mức độ nặng của "
    "đợt cấp. Trong dữ liệu Cleveland, RPP lại kéo theo thalach, và nhóm có bệnh là nhóm có nhịp tim "
    "tối đa thấp hơn; như đã nêu ở mục F, ROC-AUC đơn biến của thalach cao hơn nhiều so với RPP. Na và "
    "cộng sự [11] dùng RPP cực đại trong một mô hình gồm 46 biến ở bối cảnh tập luyện, cũng khác với "
    "bài toán trên dữ liệu Cleveland."
)

doc = Document(PATH)
done = 0
for para in doc.paragraphs:
    t = para.text.strip()
    new = None
    if t.startswith("Một hướng tiếp cận khác để nâng cao chất lượng dự đoán"):
        new = P17
    elif t.startswith("Chiều của kết quả này ngược với nghiên cứu"):
        new = P107
    if new:
        size = para.runs[0].font.size.pt if para.runs and para.runs[0].font.size else 13
        for r in list(para.runs):
            r._element.getparent().remove(r._element)
        run = para.add_run(new)
        run.font.size = Pt(size)
        run.font.name = "Times New Roman"
        done += 1
        print("sua doan bat dau:", t[:45], "| size", size)

doc.save(PATH)
print("saved |", done, "doan")
