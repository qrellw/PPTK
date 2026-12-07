"""Thay Tóm tắt bằng bản gọn, giữ nguyên định dạng của người dùng."""
from docx import Document
from docx.shared import Pt

PATH = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"

NEW = (
    "Bệnh mạch vành là nguyên nhân tử vong hàng đầu và việc phát hiện sớm vẫn phụ thuộc vào kỹ thuật "
    "hình ảnh đắt tiền. Nghiên cứu này so sánh hiệu năng của Hồi quy Logistic và XGBoost trong dự đoán "
    "bệnh mạch vành trên bộ dữ liệu Cleveland gồm 303 bệnh nhân, đồng thời đánh giá vai trò của chỉ số "
    "huyết động RPP. Mọi phép biến đổi có ước lượng tham số chỉ được thực hiện trên tập huấn luyện và "
    "gói trong một pipeline; hai mô hình được tinh chỉnh bằng tìm kiếm lưới 5-fold rồi đánh giá trên 61 "
    "bản ghi kiểm tra bằng bảy chỉ số kèm khoảng tin cậy bootstrap, kiểm định McNemar, kiểm định DeLong "
    "và đánh giá độ hiệu chuẩn. Hồi quy Logistic đạt độ chính xác 85,25% và XGBoost 88,52%, nhưng không "
    "phát hiện khác biệt có ý nghĩa (McNemar p = 0,625; DeLong p = 0,378); kiểm định chéo lồng cho hai "
    "giá trị ROC-AUC 0,8868 và 0,8860. RPP khác biệt rõ giữa hai nhóm bệnh nhân (Cohen's d = −0,446) "
    "nhưng không cải thiện hiệu năng dự đoán. Các đặc trưng mạnh nhất là kết quả của kỹ thuật hình ảnh, "
    "nên mô hình chưa phải công cụ sàng lọc chi phí thấp."
)

doc = Document(PATH)
done = False
for para in doc.paragraphs:
    if para.text.strip().startswith("Tóm tắt"):
        size = para.runs[0].font.size.pt if para.runs and para.runs[0].font.size else 12
        bold = para.runs[0].bold if para.runs else True
        for r in list(para.runs):
            r._element.getparent().remove(r._element)
        r1 = para.add_run("Tóm tắt - ")
        r1.bold = True
        r1.font.size = Pt(size)
        r1.font.name = "Times New Roman"
        r2 = para.add_run(NEW)
        r2.bold = bold
        r2.font.size = Pt(size)
        r2.font.name = "Times New Roman"
        print(f"da thay abstract | size {size} | bold {bold} | {len(NEW.split())} tu")
        done = True
        break

if not done:
    print("KHONG TIM THAY doan Tom tat")

doc.save(PATH)
print("saved")
