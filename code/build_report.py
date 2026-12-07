"""Dung bao cao .docx (IEEE-like 2 cot) — ban 3: I. Gioi thieu + II. Phuong phap (da sua theo review)."""
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

OUT = "[pptk]report.docx" if "--final" in sys.argv else "_build_report.docx"

# --- so lieu duoc dien tu ket qua chay lai (build_notebook_v2.py) ---
LR_CV_AUC = "0,9079"
XGB_CV_AUC = "0,8995"
XGB_PARAMS_TXT = "độ sâu 1, 50 cây và tốc độ học 0,10"

doc = Document()

sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(sec, attr, Cm(2.0))
cols = sec._sectPr.xpath("./w:cols")[0]
cols.set(qn("w:num"), "2")
cols.set(qn("w:space"), "425")

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = normal.paragraph_format
pf.space_after = Pt(3)
pf.space_before = Pt(0)
pf.line_spacing = 1.0
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def para(text, *, bold=False, italic=False, size=10, align=None,
         space_before=0, space_after=3, indent_first=0.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.first_line_indent = Cm(indent_first)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.size = Pt(size)
    r.font.name = "Times New Roman"
    return p


def heading(text, size=10, bold=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    r.font.name = "Times New Roman"
    return p


def caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.size = Pt(8.5)
    r.italic = True
    r.font.name = "Times New Roman"


def table(headers, rows, widths, size=8):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.autofit = False
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(v)
            r.font.size = Pt(size)
            r.font.name = "Times New Roman"
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    hdr = t.rows[0]._tr.get_or_add_trPr()
    hdr.append(OxmlElement("w:tblHeader"))
    return t


# ================= TITLE =================
para("DỰ ĐOÁN BỆNH MẠCH VÀNH: VAI TRÒ CỦA CHỈ SỐ HUYẾT ĐỘNG RPP",
     bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
para("VÀ SO SÁNH CÁC MÔ HÌNH HỌC MÁY",
     bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

for name in ("Đào Vũ Hoàng", "Trần Bật Hưng"):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(name)
    r.font.size = Pt(10)
    r.font.name = "Times New Roman"

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(1)
r = p.add_run("Trường Điện – Điện tử, Đại học Bách khoa Hà Nội")
r.font.size = Pt(9)
r.italic = True
r.font.name = "Times New Roman"

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("MSSV: 202414512 – 202414515 | GVHD: TS. Trần Anh Vũ – ThS. Hoàng Quang Huy")
r.font.size = Pt(9)
r.font.name = "Times New Roman"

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

# ================= I. GIOI THIEU =================# ================= I. GIOI THIEU =================
heading("I. GIỚI THIỆU")

para("Bệnh tim mạch là nguyên nhân gây tử vong hàng đầu trên phạm vi toàn cầu. Theo báo cáo "
     "World Heart Report năm 2023, bệnh tim mạch gây ra khoảng 20,5 triệu ca tử vong mỗi năm [1]. "
     "Theo dự báo được nêu trong [2], con số này có thể vượt 23,6 triệu ca vào năm 2030 nếu các yếu "
     "tố nguy cơ không được kiểm soát. Theo Hiệp hội Tim mạch châu Âu, khoảng 26 triệu người trưởng thành trên thế "
     "giới mắc bệnh tim với 3,6 triệu ca mới mỗi năm, và chi phí quản lý bệnh chiếm xấp xỉ 3% "
     "ngân sách y tế [3]. Bệnh mạch vành là thể bệnh được khảo sát trong báo cáo này.",
     indent_first=0.5)

para("Phát hiện sớm bệnh mạch vành ảnh hưởng trực tiếp đến hiệu quả điều trị, nhưng các phương "
     "pháp chẩn đoán hiện hành vẫn còn nhiều hạn chế. Chụp mạch vành, siêu âm tim gắng sức, chụp cắt "
     "lớp vi tính và các xét nghiệm sinh hóa có giá trị chẩn đoán cao, nhưng thường mang tính "
     "xâm lấn, tốn thời gian, chi phí lớn và không phải lúc nào cũng sẵn có tại những cơ sở y tế "
     "có nguồn lực hạn chế [4]. Tại các nước đang phát triển, việc thiếu thiết bị chẩn đoán và thiếu "
     "bác sĩ chuyên khoa khiến việc chẩn đoán trở nên khó khăn hơn [3], [5]. Bệnh mạch vành ở giai "
     "đoạn đầu thường không biểu hiện triệu chứng rõ ràng, nên việc phát hiện kịp thời đòi hỏi "
     "những công cụ hỗ trợ phát hiện sớm có chi phí thấp [6].",
     indent_first=0.5)

para("Trong những năm gần đây, học máy được sử dụng ngày càng nhiều trong bài toán dự đoán bệnh "
     "mạch vành, nhờ khả năng khai thác quan hệ phi tuyến giữa nhiều chỉ số lâm sàng. Bộ dữ liệu "
     "Cleveland của Đại học California, Irvine (UCI) là nền tảng chuẩn cho các nghiên cứu so sánh "
     "trong lĩnh vực này. Trên bộ dữ liệu gốc, độ chính xác được báo cáo thường nằm trong khoảng "
     "76–90% [7], [8]. Một số nghiên cứu sử dụng phiên bản mở rộng gồm 1.025 bản ghi công bố kết "
     "quả cao hơn, tới 98–99% [5]. Khi so sánh trực tiếp hai phiên bản, một nghiên cứu ghi nhận "
     "độ chính xác 87,91% trên bản 303 bản ghi và 99,03% trên bản 1.025 bản ghi [9]. Kết quả này "
     "gợi ý rằng phần lớn khác biệt về hiệu năng có thể đến từ đặc điểm dữ liệu. Về cách báo cáo, "
     "phần lớn công bố chỉ đưa ra một giá trị ước lượng điểm cho mỗi chỉ số; chỉ một số ít đánh "
     "giá độ hiệu chuẩn của xác suất dự báo [8] hoặc áp dụng kiểm định thống kê để so sánh các mô "
     "hình [4].",
     indent_first=0.5)

para("Một hướng tiếp cận khác để nâng cao chất lượng dự đoán là bổ sung các chỉ số sinh lý phái "
     "sinh, trong đó có tích số nhịp tim – huyết áp (Rate–Pressure Product, RPP). Chỉ số này phản "
     "ánh mức tiêu thụ oxy của cơ tim và đã được báo cáo có giá trị tiên lượng trên nhóm bệnh nhân "
     "hội chứng vành cấp. Trong một nghiên cứu trên 1.301 bệnh nhân được can thiệp PCI, nhóm có "
     "RPP vượt ngưỡng 10,8 (đơn vị ×10³ mmHg·nhịp/phút) chịu odds tử vong nội viện cao gấp 4,33 "
     "lần so với nhóm thấp nhất "
     "(95% CI: 1,10–17,01; p = 0,036) [10]. Trong một mô hình phân tầng nguy cơ xây dựng trên 46 "
     "biến số thu thập từ nghiệm pháp gắng sức tim phổi, RPP cực đại nằm trong nhóm 20 đặc trưng "
     "quan trọng nhất [11]. Trong phạm vi tài liệu được khảo sát cho báo cáo này, chưa thấy "
     "nghiên cứu nào đưa RPP vào một mô hình dự đoán bệnh mạch vành trên dữ liệu lâm sàng thông "
     "thường, đồng thời định lượng mức đóng góp của chỉ số này so với các thành phần cấu thành "
     "nên nó.",
     indent_first=0.5)

para("Từ những khoảng trống trên, nghiên cứu này xây dựng một quy trình dự đoán bệnh mạch vành "
     "trên bộ dữ liệu Cleveland gốc và đánh giá vai trò của RPP trong quy trình đó. Nghiên cứu có "
     "ba đóng góp chính. Thứ nhất, quy trình được tổ chức thành một pipeline trong đó mọi phép biến "
     "đổi có ước lượng tham số chỉ được ước lượng trên tập huấn luyện; đây là điều kiện cần để kết "
     "quả kiểm định chéo phản ánh đúng hiệu năng ngoài mẫu. Thứ hai, vai trò của RPP được định "
     "lượng bằng kiểm định khác biệt giữa hai nhóm bệnh nhân, phân tích tương quan với các biến "
     "gốc và thực nghiệm đối chứng có/không có RPP. Thứ ba, hiệu năng của Hồi quy Logistic và "
     "XGBoost được báo cáo kèm khoảng tin cậy 95%, kiểm định McNemar, kiểm định DeLong và đánh "
     "giá độ hiệu chuẩn xác suất.",
     indent_first=0.5)

para("Phần còn lại của báo cáo gồm ba mục. Mục II trình bày dữ liệu, quy trình tiền xử lý, chỉ số RPP, "
     "hai mô hình học máy, phương pháp đánh giá và cách tái lập. Mục III trình bày kết quả, các kiểm định thống kê và "
     "thảo luận về vai trò của RPP. Mục IV tóm tắt kết luận và hướng phát triển.",
     indent_first=0.5)

# ================= II. PHUONG PHAP =================
heading("II. PHƯƠNG PHÁP NGHIÊN CỨU")

heading("A. Dữ liệu")
para("Nghiên cứu sử dụng bộ dữ liệu bệnh tim Cleveland do Đại học California, Irvine công bố "
     "trên kho dữ liệu UCI [12]. Bộ dữ liệu gồm 303 bệnh nhân độc lập, mỗi bản ghi gồm 13 chỉ số lâm "
     "sàng và một nhãn chẩn đoán. Nhãn gốc có năm mức, từ 0 đến 4; nghiên cứu chuyển về biến nhị "
     "phân, trong đó giá trị 0 tương ứng không mắc bệnh và giá trị 1 tương ứng có mắc bệnh (các "
     "mức 1 đến 4). Sau chuyển đổi, tập dữ liệu gồm 164 bản ghi không mắc bệnh (54,1%) và 139 bản "
     "ghi có bệnh (45,9%).",
     indent_first=0.5)
para("Sáu ô dữ liệu bị khuyết, tập trung ở hai biến ca (4 ô) và thal (2 ô); các biến còn lại "
     "không có giá trị khuyết. Kiểm tra trùng lặp cho thấy không có bản ghi nào lặp lại. Bảng 1 "
     "tóm tắt các biến trong bộ dữ liệu.",
     indent_first=0.5)

caption("Bảng 1. Mô tả các biến trong bộ dữ liệu Cleveland")
table(
    ["Biến", "Ý nghĩa", "Kiểu", "Thiếu"],
    [
        ["age", "Tuổi (năm)", "Liên tục", "0"],
        ["sex", "Giới tính (1 nam, 0 nữ)", "Nhị phân", "0"],
        ["cp", "Loại đau thắt ngực (1–4)", "Phân loại", "0"],
        ["trestbps", "Huyết áp tâm thu khi nghỉ (mmHg)", "Liên tục", "0"],
        ["chol", "Cholesterol huyết thanh (mg/dl)", "Liên tục", "0"],
        ["fbs", "Đường huyết đói > 120 mg/dl", "Nhị phân", "0"],
        ["restecg", "Điện tâm đồ khi nghỉ (0–2)", "Phân loại", "0"],
        ["thalach", "Nhịp tim tối đa đạt được", "Liên tục", "0"],
        ["exang", "Đau thắt ngực khi gắng sức", "Nhị phân", "0"],
        ["oldpeak", "Độ chênh ST khi gắng sức", "Liên tục", "0"],
        ["slope", "Độ dốc đoạn ST (1–3)", "Phân loại", "0"],
        ["ca", "Số mạch vành chính bị hẹp (0–3)", "Đếm", "4"],
        ["thal", "Kết quả xạ hình tưới máu (3, 6, 7)", "Phân loại", "2"],
        ["target", "Nhãn bệnh (nhị phân hoá)", "Nhị phân", "0"],
    ],
    widths=[1.6, 3.9, 1.4, 1.1])

heading("B. Tiền xử lý")
para("Mọi phép biến đổi có ước lượng tham số chỉ được thực hiện trên tập huấn luyện. Quy trình "
     "gồm năm bước theo thứ tự sau.",
     indent_first=0.5)
para("1) Làm sạch dữ liệu: ký tự “?” được chuyển thành giá trị khuyết, các cột được ép về kiểu "
     "số, nhãn được nhị phân hoá và các bản ghi trùng lặp được loại bỏ.",
     indent_first=0.5)
para("2) Chia dữ liệu: tập dữ liệu được chia theo tỉ lệ 80:20 với phân tầng theo nhãn và trạng "
     "thái ngẫu nhiên cố định (42), thu được 242 bản ghi huấn luyện và 61 bản ghi kiểm tra. Bước "
     "này được thực hiện trước mọi phép biến đổi có ước lượng tham số.",
     indent_first=0.5)
para("3) Nội suy dữ liệu khuyết: thuật toán KNN Imputer với k = 5 được ước lượng chỉ trên tập "
     "huấn luyện, không bao gồm nhãn, sau đó áp dụng cho cả hai tập. Hai biến ca và thal được làm "
     "tròn về số nguyên. Vì phép làm tròn có thể sinh ra mức không tồn tại trong dữ liệu gốc "
     "(thal = 4,0 hoặc 5,0, trong khi thal chỉ nhận 3, 6, 7), giá trị sau nội suy được đưa về mức "
     "hợp lệ gần nhất.",
     indent_first=0.5)
para("4) Xây dựng đặc trưng: chỉ số RPP được tạo trước tiên từ dữ liệu đã nội suy (xem mục C), "
     "sau đó bốn biến phân loại cp, restecg, slope và thal được mã hoá one-hot, bỏ một mức tham "
     "chiếu cho mỗi biến; "
     "bộ cột được xác định trên tập huấn luyện và áp dụng cho tập kiểm tra.",
     indent_first=0.5)
para("5) Chuẩn hoá: sáu biến liên tục gồm age, trestbps, chol, thalach, oldpeak và RPP được "
     "chuẩn hoá Z-score bằng tham số ước lượng trên tập huấn luyện. Sau các bước trên, mỗi bản "
     "ghi được biểu diễn bởi 19 đặc trưng.",
     indent_first=0.5)
para("Ba bước 3, 4 và 5 được gói trong một pipeline duy nhất để khi kiểm định chéo, toàn bộ tham "
     "số tiền xử lý được ước lượng lại trong từng fold thay vì dùng chung cho cả tập huấn luyện.",
     indent_first=0.5)

heading("C. Chỉ số RPP")
para("RPP là tích của nhịp tim và huyết áp tâm thu, phản ánh khối lượng công việc của cơ tim và "
     "nhu cầu oxy đi kèm. Trong nghiên cứu này, chỉ số được tính theo phương trình (1), trong đó "
     "trestbps là huyết áp tâm thu đo lúc nghỉ và thalach là nhịp tim tối đa đạt được khi gắng sức.",
     indent_first=0.5)
para("RPP = trestbps × thalach   (1)",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=4)
para("Tài liệu dùng hai cách đo. Nghiên cứu [10] tính RPP từ nhịp tim và huyết áp đo cùng thời "
     "điểm lúc nhập viện, còn nghiên cứu [11] dùng RPP cực đại với cả hai đại lượng đo tại đỉnh "
     "gắng sức. Bộ dữ liệu Cleveland không có huyết áp đo tại đỉnh gắng sức, nên chỉ số trong báo "
     "cáo này được gọi là RPP xấp xỉ, kết hợp huyết áp ở trạng thái nghỉ với nhịp tim ở trạng thái "
     "gắng sức. Cách tính này không tương ứng với một trạng thái sinh lý duy nhất.",
     indent_first=0.5)
para("Mức độ đa cộng tuyến của RPP được kiểm tra bằng hệ số phóng đại phương sai, xác định theo "
     "phương trình (2), trong đó R²ⱼ là hệ số xác định khi hồi quy biến thứ j theo các biến còn lại.",
     indent_first=0.5)
para("VIFⱼ = 1 / (1 − R²ⱼ)   (2)",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=4)
para("Giá trị VIF lớn hơn 10 được coi là đa cộng tuyến nghiêm trọng. Kết quả tính VIF trên tập "
     "huấn luyện được trình bày ở Mục III.",
     indent_first=0.5)

heading("D. Mô hình học máy")
para("Hai mô hình được sử dụng nhằm đối chiếu một mô hình tuyến tính có khả năng giải thích với "
     "một mô hình cây có khả năng biểu diễn quan hệ phi tuyến.",
     indent_first=0.5)
para("Hồi quy Logistic mô hình hoá logit của xác suất mắc bệnh theo phương trình (3), trong đó "
     "β0 là hệ số chặn và βj là hệ số ứng với đặc trưng thứ j. Mô hình dùng chuẩn phạt L2 và bộ "
     "giải liblinear.",
     indent_first=0.5)
para("logit(p) = ln[p / (1 − p)] = β0 + β1x1 + … + βkxk   (3)",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=4)
para("XGBoost là mô hình tăng cường độ dốc, xây dựng tuần tự các cây quyết định nhằm hiệu chỉnh "
     "phần dư của các cây trước [13]. Vì tập huấn luyện có 131 bản ghi không bệnh và 111 bản ghi có "
     "bệnh, mô hình được đặt trọng số cho lớp dương bằng 1,18 qua tham số scale_pos_weight. "
     "Nghiên cứu không thực hiện tái lấy mẫu; Hồi quy Logistic không dùng trọng số lớp.",
     indent_first=0.5)
para("Siêu tham số của cả hai mô hình được chọn bằng tìm kiếm lưới với kiểm định chéo 5-fold "
     "phân tầng trên tập huấn luyện, dùng diện tích dưới đường cong ROC làm tiêu chí, và toàn bộ "
     "quá trình nằm trong pipeline nên tham số tiền xử lý được ước lượng lại trong từng fold. Với "
     "Hồi quy Logistic, hệ số C được khảo sát trong tập {0,05; 0,1; 0,2; 0,5; 1; 2; 5; 10}. Với "
     "XGBoost, độ sâu cây, số cây và tốc độ học được khảo sát trong các tập {1; 2; 3}, "
     "{25; 50; 100; 300} và {0,01; 0,03; 0,1; 0,2}. Tập kiểm tra không tham gia vào bất kỳ bước chọn tham "
     "số nào.",
     indent_first=0.5)
heading("E. Đánh giá và kiểm định thống kê")
para("Hiệu năng được đo bằng bảy chỉ số: độ chính xác (Accuracy), độ chính xác dương tính "
     "(Precision), độ nhạy (Recall), độ đặc hiệu (Specificity), F1-score, diện tích dưới đường "
     "cong ROC và điểm Brier; sai số hiệu chuẩn kỳ vọng (ECE) được dùng riêng cho phần hiệu chuẩn. "
     "Ngưỡng phân loại được cố định ở 0,5. Bảng 2 trình bày công thức, "
     "trong đó TP, TN, FP, FN lần lượt là số dương tính thật, âm tính thật, dương tính giả và âm "
     "tính giả; N là số mẫu.",
     indent_first=0.5)

caption("Bảng 2. Công thức các chỉ số đánh giá")
table(
    ["Chỉ số", "Công thức"],
    [
        ["Accuracy", "(TP + TN) / (TP + TN + FP + FN)"],
        ["Precision", "TP / (TP + FP)"],
        ["Recall", "TP / (TP + FN)"],
        ["Specificity", "TN / (TN + FP)"],
        ["F1-score", "2 × Precision × Recall / (Precision + Recall)"],
        ["ROC-AUC", "Diện tích dưới đường cong ROC"],
        ["Brier", "(1/N) Σ (p̂ᵢ − yᵢ)²"],
        ["ECE", "Σ (n_b / N) × |acc_b − conf_b|, chia 5 khoảng phân vị"],
    ],
    widths=[2.4, 5.6])

para("Diện tích dưới đường cong ROC tương đương xác suất một bệnh nhân có bệnh được mô hình gán "
     "điểm nguy cơ cao hơn một bệnh nhân không bệnh, cộng thêm nửa xác suất hai điểm bằng nhau, "
     "theo phương trình (4).",
     indent_first=0.5)
para("AUC = P(ŷᵢ > ŷⱼ | yᵢ = 1, yⱼ = 0) + ½ P(ŷᵢ = ŷⱼ | yᵢ = 1, yⱼ = 0)   (4)",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=4)

para("Khoảng tin cậy percentile được xác định theo phương trình (5), trong đó θ*₍b₎ là giá trị chỉ "
     "số ở lần tái lấy mẫu thứ b và B = 1.000.",
     indent_first=0.5)
para("CI 95% = [θ*₍0,025₎, θ*₍0,975₎]   (5)",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=4)
para("Khoảng tin cậy 95% cho mỗi chỉ số được ước lượng bằng bootstrap phân tầng trên tập kiểm "
     "tra với 1.000 lần lặp và trạng thái ngẫu nhiên cố định (42). Mỗi lần lặp tái lấy mẫu có "
     "hoàn lại trong từng lớp nhãn, sau đó lấy phân vị 2,5% và 97,5% của phân phối thực nghiệm.",
     indent_first=0.5)
para("Ba phép kiểm định được dùng để so sánh hai mô hình trên cùng tập kiểm tra. Kiểm định "
     "McNemar chính xác đánh giá khác biệt về tỉ lệ dự đoán đúng, chỉ xét các trường hợp hai mô "
     "hình bất đồng [14]. Kiểm định DeLong đánh giá khác biệt giữa hai AUC có tương quan [15]. Hiệu số của "
     "bốn chỉ số (Accuracy, F1, ROC-AUC và Brier) cũng được ước lượng bằng bootstrap có cặp để kiểm "
     "tra khoảng tin cậy có chứa 0.",
     indent_first=0.5)
para("Với McNemar, gọi b và c là số cặp bất đồng theo hai chiều. Dưới giả thuyết không, số cặp lệch "
     "tuân theo phân phối nhị thức với xác suất 0,5, nên giá trị p chính xác được tính theo phương "
     "trình (6).",
     indent_first=0.5)
para("p = min{ 1, 2 × P(X ≤ min(b, c)) },  X ~ Bin(b + c; 0,5)   (6)",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=4)
para("Kiểm định DeLong so sánh hai AUC có tương quan theo phương trình (7), trong đó V là phương sai "
     "của hiệu hai AUC, ước lượng từ phân rã cấu trúc của từng đường cong.",
     indent_first=0.5)
para("z = (AUC₁ − AUC₂) / √V,   p = 2(1 − Φ(|z|))   (7)",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=4)
para("Độ hiệu chuẩn của xác suất dự báo được đánh giá bằng điểm Brier, sai số hiệu chuẩn kỳ vọng "
     "(ECE) [16] với 5 khoảng chia theo phân vị và đường cong hiệu chuẩn trên tập kiểm tra; cần lưu ý "
     "Guo và cộng sự dùng khoảng chia đều, nên giá trị ECE ở đây không so sánh trực tiếp với kết "
     "quả của họ. Trong công thức ECE "
     "ở Bảng 2, n_b là số mẫu thuộc khoảng thứ b, acc_b là tỉ lệ dương tính thực tế và conf_b là "
     "xác suất dự báo trung bình trong khoảng đó. Vì XGBoost vừa dùng trọng số lớp vừa có mức co "
     "rút mạnh của mô hình, mức xác suất dự báo bị dịch chuyển và kém phân tán; trọng số 1,18 chỉ gây "
     "dịch nhẹ, nên Brier và ECE của hai mô hình không hoàn toàn so sánh trực tiếp được. Khoảng tin "
     "cậy cho ECE được ước lượng bằng bootstrap trên tập kiểm tra.",
     indent_first=0.5)
para("Độ ổn định được đánh giá bằng kiểm định chéo lồng: vòng ngoài chia tập huấn luyện thành 10 "
     "fold và lặp 2 lần, vòng trong dùng 5-fold để chọn siêu tham số. Toàn bộ tiền xử lý nằm "
     "trong pipeline nên được ước lượng lại trong từng fold. Cách này cho phép ước lượng hiệu "
     "năng của toàn bộ quy trình mà không để tham số được chọn trên dữ liệu đánh giá. Độ nhạy của "
     "phép nội suy được kiểm tra bằng cách so sánh với nội suy trung vị, với phương án loại bỏ sáu bản "
     "ghi khuyết, và với phương án chuẩn hoá MinMax toàn bộ biến trước khi nội suy.",
     indent_first=0.5)
para("Vai trò của RPP được đánh giá trên tập huấn luyện theo bốn hướng. Thứ nhất, sức mạnh đơn "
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
     "số được tính theo cặp fold kèm khoảng tin cậy.",
     indent_first=0.5)

heading("F. Tái lập")
para("Toàn bộ phân tích được thực hiện bằng Python 3.12.10 với scikit-learn 1.9.1 [17], xgboost "
     "3.4.1, pandas 3.0.6, scipy 1.18.1 và numpy 2.5.3. "
     "Mọi bước có yếu tố ngẫu nhiên đều dùng trạng thái cố định 42, gồm chia tập, tìm kiếm lưới, "
     "kiểm định chéo và bootstrap. Mã nguồn và bộ dữ liệu được đính kèm để kết quả có thể tái lập.",
     indent_first=0.5)

# ================= III. KET QUA VA THAO LUAN =================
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
     "trị lớn nhất. Giá trị trong Bảng 6 là trung bình của ba lần lặp với tham số cố định; ngoài "
     "việc không còn chọn giá trị lớn nhất, cách chia fold cũng khác, nên kết quả thấp hơn: 0,9008 "
     "với Hồi quy Logistic và 0,8958 với XGBoost.",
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
    widths=[1.4, 2.9, 3.4, 1.4], size=7)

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

caption("Hình 2. Đường cong ROC và Precision–Recall; đường chấm ngang là tỉ lệ bản ghi có bệnh của tập kiểm tra (28/61 ≈ 0,459)")
doc.add_picture("final_01b_roc_pr.png", width=Cm(7.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

heading("D. Kiểm định so sánh hai mô hình")
para("Bảng 5 tổng hợp ba phép kiểm định. Không phép kiểm định nào bác bỏ giả thuyết không, tức "
     "không phát hiện khác biệt giữa hai mô hình. Hiệu số được tính theo quy ước LR − XGB: chênh lệch "
     "điểm của độ chính xác là −3,28 điểm phần trăm, còn trung bình bootstrap là −3,17 điểm phần "
     "trăm. Hiệu số độ nhạy bằng đúng 0 vì cả hai mô hình bỏ sót cùng ba bản ghi. Trong bốn chỉ số "
     "được kiểm định bằng bootstrap có cặp, chỉ Brier có khoảng tin cậy không chứa 0: vì điểm "
     "Brier càng thấp càng tốt, kết quả này cho thấy sai số xác suất của Hồi quy Logistic nhỏ hơn "
     "XGBoost một cách có ý nghĩa, còn ba chỉ số còn lại thì không tách khỏi nhiễu.",
     indent_first=0.5)

caption("Bảng 5. Kiểm định so sánh hai mô hình trên cùng 61 bản ghi kiểm tra")
table(
    ["Kiểm định", "Giá trị", "Kết luận"],
    [
        ["McNemar chính xác", "b = 3; c = 1; p = 0,625", "Không bác bỏ H₀"],
        ["DeLong (AUC)", "z = +0,881; p = 0,378", "Không bác bỏ H₀"],
        ["Bootstrap ΔAccuracy", "−3,17 pp [−9,84; +3,28]", "CI chứa 0"],
        ["Bootstrap ΔF1", "−2,85 pp [−8,67; +2,91]", "CI chứa 0"],
        ["Bootstrap ΔROC-AUC", "+1,18 pp [−1,52; +4,49]", "CI chứa 0"],
        ["Bootstrap ΔBrier", "−0,0240 [−0,0462; −0,0015]", "CI không chứa 0"],
    ],
    widths=[3.0, 3.4, 2.1], size=7)

heading("E. Độ ổn định")
para("Kiểm định chéo lồng cho ROC-AUC trung bình 0,8868 ± 0,0757 với Hồi quy Logistic và "
     "0,8860 ± 0,0742 với XGBoost, trong đó độ lệch chuẩn tính trên 20 fold. Hiệu số trung bình là 0,0008. Kiểm định Wilcoxon trên 20 cặp fold "
     "cho p = 0,936, nhưng vì các fold của kiểm định chéo lặp có phần chồng lấn, giá trị p này chỉ nên "
     "đọc theo hướng mô tả. Kết luận phù hợp là không phát hiện khác biệt về độ ổn định.",
     indent_first=0.5)

heading("F. Vai trò của RPP")
para("Các kiểm định trong mục này được thực hiện trên tập huấn luyện (n = 242) và hiệu số được tính "
     "theo chiều có bệnh trừ không bệnh. RPP có đơn vị mmHg·nhịp/phút; trung bình ở nhóm không mắc "
     "bệnh là 20.419 ± 3.555 "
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
     "sau hiệu chỉnh Holm trên năm phép so sánh, chỉ hai tương quan này còn ý nghĩa (p < 0,001), còn "
     "oldpeak (p = 0,073), chol (p = 0,177) và tuổi (p hiệu chỉnh = 0,181; p thô = 0,090) thì "
     "không. Với "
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
    ["Cấu hình", "LR", "XGB", "Δ so với đầy đủ (LR; XGB) [CI 95%]"],
    [
        ["Đầy đủ", "0,9008", "0,8958", "—"],
        ["Bỏ RPP", "0,9012", "0,8958", "+0,0005; 0,0000 [−0,0017; +0,0046]"],
        ["Chỉ giữ RPP", "0,8971", "0,9008", "−0,0036; +0,0050 [−0,0218; +0,0140] / [−0,0071; +0,0212]"],
        ["Tương tác z×z", "0,8956", "0,8955", "−0,0052; −0,0002 [−0,0198; 0,0000]"],
        ["log(RPP)", "0,9004", "0,8958", "−0,0003; 0,0000 [−0,0035; +0,0040]"],
    ],
    widths=[1.9, 1.2, 1.2, 3.7], size=6)
para("Với cấu hình tương tác, cận trên của khoảng tin cậy ở Hồi quy Logistic đúng bằng 0,0000, "
     "tức số hạng tương tác gần như không bao giờ tốt hơn cấu hình đầy đủ. Các ô Δ bằng 0,0000 "
     "của XGBoost là trường hợp suy biến nên không có khoảng tin cậy.",
     size=8, italic=True, space_before=2, indent_first=0)

heading("G. Độ nhạy của phép nội suy")
para("Phân tích độ nhạy được thực hiện trên cùng các fold của tập huấn luyện. Với KNN Imputer, "
     "ROC-AUC là 0,9008 với Hồi quy Logistic và 0,8958 với XGBoost. Thay bằng nội suy trung vị cho "
     "0,9007 và 0,8949. Loại bỏ các bản ghi khuyết cho 0,9000 và 0,8938; phương án này làm thay đổi "
     "chính tập được đánh giá nên chỉ nên xem là tham khảo. Với hai phương án nội suy, mức thay đổi "
     "không quá 0,0009; tính cả phương án loại bản ghi thì mức thay đổi lớn nhất là 0,002.",
     indent_first=0.5)
para("Ảnh hưởng của việc bộ nội suy chạy trên dữ liệu chưa chuẩn hoá được kiểm tra riêng bằng "
     "cách chuẩn hoá MinMax toàn bộ 13 biến trước khi nội suy rồi đưa về thang gốc: ROC-AUC đổi "
     "+0,0004 với Hồi quy Logistic (p = 0,258) và không đổi với XGBoost.",
     indent_first=0.5)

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

heading("I. Hiệu chuẩn và giải thích mô hình")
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
     "W = 1,295 (W là hệ số hồi quy), tương ứng OR = 3,65; tiếp theo là ca (W = 1,193; OR = 3,30), sex (1,180; 3,25) và "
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

heading("J. Thảo luận")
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
     "bình nhưng không cải thiện hiệu năng dự báo khi đã có trestbps và thalach. Hệ số phóng đại phương sai "
     "111,2 cho thấy hệ số hồi quy của RPP bất ổn do đa cộng tuyến, đây là hệ quả của việc RPP được "
     "định nghĩa bằng tích hai biến chứ không phải bằng chứng về lượng thông tin bổ sung. Một cách "
     "giải thích phù hợp với số liệu là hai thành phần tác động ngược chiều: nhóm có bệnh có "
     "trestbps cao hơn (d = +0,273) nhưng "
     "thalach thấp hơn nhiều (d = −0,889), nên hai thành phần tác động ngược chiều và tích của "
     "chúng bị triệt tiêu một phần; đó là lý do ROC-AUC đơn biến của RPP (0,6407) thấp hơn của "
     "thalach (0,7373). Thêm vào đó, với XGBoost độ sâu 1, mô hình là tổng của các ngưỡng đơn và "
     "RPP là một cách biểu diễn gọn cho số hạng tích; việc RPP có gain bằng 0 là bằng chứng bổ "
     "sung rằng dạng tích không mang tín hiệu thêm. Việc thay "
     "RPP bằng số hạng tương tác của hai biến đã chuẩn hoá hoặc bằng log của tích đều không cải thiện "
     "kết quả. Cấu hình chỉ giữ RPP cũng không tạo ra khác biệt có ý nghĩa: hiệu số so với cấu hình "
     "đầy đủ là −0,0036 với Hồi quy Logistic và +0,0050 với XGBoost, cả hai khoảng tin cậy đều chứa "
     "0. Kết luận phù hợp là không phát hiện giảm hiệu năng khi bỏ RPP; với Hồi quy Logistic, ở cấu "
     "hình bỏ RPP, mức giảm tối đa còn tương thích với dữ liệu là 0,0017 theo cận dưới của khoảng "
     "tin cậy.",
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
     "phải quần thể sàng lọc, nên kết quả không nên ngoại suy cho bối cảnh sàng lọc cộng đồng. Hơn "
     "nữa, hai đặc trưng mạnh nhất là ca và thal đều là kết quả của kỹ thuật hình ảnh đắt tiền, "
     "nên mô hình chưa phải là công cụ chi phí thấp; cấu hình bỏ hai đặc trưng này cho ROC-AUC "
     "chéo thấp hơn khoảng 0,05. Thứ "
     "ba, nhãn được gộp từ năm mức thành hai lớp, và nghiên cứu chưa có kiểm chứng trên một bộ dữ "
     "liệu độc lập. Thứ tư, RPP trong báo cáo là một xấp xỉ vì huyết áp được đo lúc nghỉ còn nhịp tim "
     "là giá trị tối đa khi gắng sức. Thứ năm, bộ nội suy chạy trên dữ liệu chưa chuẩn hoá nên khoảng "
     "cách giữa các bản ghi chịu ảnh hưởng của các biến có thang đo lớn; khi chuẩn hoá trước khi nội "
     "suy, ROC-AUC thay đổi không quá 0,0004, nên ảnh hưởng của bước nội suy nói chung không vượt "
     "quá 0,002. Thứ sáu, tập kiểm tra nhỏ khiến công suất của các "
     "phép kiểm định thấp, các fold của kiểm định chéo lặp lại chồng lấn, và ECE có phương sai lớn; "
     "kết quả vì vậy chỉ nên đọc là không phát hiện khác biệt, không phải hai mô hình tương đương.",
     indent_first=0.5)

# ================= IV. KET LUAN =================
heading("IV. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")
para("Nghiên cứu xây dựng một quy trình dự đoán bệnh mạch vành trên bộ dữ liệu Cleveland gốc. Mọi "
     "phép biến đổi có ước lượng tham số chỉ được thực hiện trên tập huấn luyện và được gói trong một "
     "pipeline, nhằm giảm thiểu rò rỉ dữ liệu. Mã nguồn và dữ liệu được cung cấp kèm theo báo cáo.",
     indent_first=0.5)
para("Có ba kết quả chính. Thứ nhất, không phát hiện khác biệt về độ chính xác và ROC-AUC giữa Hồi "
     "quy Logistic và XGBoost, cả trên tập kiểm tra (McNemar p = 0,625; DeLong p = 0,378) lẫn trong "
     "kiểm định chéo lồng (chênh 0,0008). Thứ hai, RPP khác biệt giữa hai nhóm bệnh nhân (Cohen's "
     "d = −0,446) nhưng không cải thiện hiệu năng dự báo; kết quả phù hợp với việc hai thành phần của "
     "RPP tác động ngược chiều. Thứ ba, điểm Brier của Hồi quy Logistic thấp hơn (ΔBrier = −0,0240; "
     "CI 95%: −0,0462 đến −0,0015); khác biệt này chưa được hiệu chỉnh đa kiểm định, ECE không phân "
     "biệt được hai mô hình, và có thể do mức co rút xác suất của cấu hình XGBoost được chọn.",
     indent_first=0.5)
para("Kết quả cần được đọc cùng các giới hạn: một lần chia tập với 61 bản ghi kiểm tra, dữ liệu chỉ "
     "gồm bệnh nhân được chỉ định chụp mạch vành, RPP là xấp xỉ, và hai đặc trưng quan trọng nhất "
     "(thal, ca) đến từ kỹ thuật hình ảnh nên mô hình chưa phải công cụ chi phí thấp. Do công suất "
     "kiểm định thấp, không thể kết luận hai mô hình tương đương.",
     indent_first=0.5)
para("Hướng phát triển gồm: kiểm chứng trên bộ dữ liệu độc lập, đặc biệt với cấu hình không dùng đặc "
     "trưng hình ảnh; hiệu chỉnh xác suất sau huấn luyện và chọn ngưỡng theo chi phí lâm sàng; và đo "
     "RPP với huyết áp tại đỉnh gắng sức.",
     indent_first=0.5)

# ================= TAI LIEU THAM KHAO =================
heading("TÀI LIỆU THAM KHẢO")

refs = [
    "D. Rohan, G. P. Reddy, Y. V. P. Kumar, K. P. Prakash, and C. P. Reddy, “An extensive "
    "experimental analysis for heart disease prediction using artificial intelligence "
    "techniques,” Scientific Reports, vol. 15, Art. no. 6132, 2025, "
    "doi: 10.1038/s41598-025-90530-1.",
    "S. Ekiz and P. Erdoğmuş, “Comparative study of heart disease classification,” in Proc. "
    "2017 Electric Electronics, Computer Science, Biomedical Engineerings’ Meeting (EBBT), "
    "2017, pp. 1–4, doi: 10.1109/EBBT.2017.7956761.",
    "A. U. Haq, J. P. Li, M. H. Memon, S. Nazir, and R. Sun, “A hybrid intelligent system "
    "framework for the prediction of heart disease using machine learning algorithms,” "
    "Mobile Information Systems, vol. 2018, Art. ID 3860146, pp. 1–21, 2018, "
    "doi: 10.1155/2018/3860146.",
    "A. P. Anule, A. E. John, and O. M. Oko, “Comparative evaluation of machine learning "
    "classifiers for explainable heart disease prediction using the UCI Cleveland dataset,” "
    "Middle East Journal of Applied Science & Technology, vol. 9, no. 2, 2026, "
    "doi: 10.46431/mejast.2026.9205.",
    "V. Sharma, S. Yadav, and M. Gupta, “Heart disease prediction using machine learning "
    "techniques,” in Proc. 2020 International Conference on Computing, Communication and "
    "Automation (ICCCA), 2020.",
    "N. Absar et al., “The efficacy of machine-learning-supported smart system for heart "
    "disease prediction,” Healthcare, vol. 10, no. 6, Art. no. 1137, pp. 1–20, 2022, "
    "doi: 10.3390/healthcare10061137.",
    "M. K. Tezcan, U. Kursun, and B. Dursun, “Machine learning-based heart disease prediction: "
    "A comparative analysis with feature importance evaluation,” Engineering Proceedings, "
    "vol. 32, pp. 1–6, 2026.",
    "A. Cahyono, I. Ameriza, Gunadi, E. D. A. Syifa, and M. K. Alqudah, “Calibration and "
    "applied statistical modeling using logistic regression on the UCI heart disease dataset,” "
    "Journal of Applied Informatics and Computing, vol. 10, no. 1, pp. 327–335, 2026.",
    "G. N. Ahamad et al., “Influence of optimal hyperparameters on the performance of machine "
    "learning algorithms for predicting heart disease,” Processes, vol. 11, no. 3, Art. "
    "no. 734, 2023, doi: 10.3390/pr11030734.",
    "J. Zhou, Y.-J. Li, X.-D. Zhou, and L.-J. Wang, “Rate-pressure product is a novel predictor "
    "for short- and long-term mortality in patients with acute coronary syndrome undergoing "
    "primary PCI/immediate invasive strategy,” Clinical Interventions in Aging, vol. 19, "
    "pp. 571–579, 2024, doi: 10.2147/CIA.S449905.",
    "H. E. Na, G. P. Lee, Y. J. Kim, K. G. Kim, and J. K. Lee, “Machine learning-based risk "
    "stratification model to guide cardiopulmonary exercise training in cardiovascular "
    "patients,” Yonsei Medical Journal, vol. 67, no. 8, pp. 627–638, 2026, "
    "doi: 10.3349/ymj.2025.0361.",
    "R. Detrano, A. Janosi, W. Steinbrunn, M. Pfisterer, J.-J. Schmid, S. Sandhu, K. H. Guppy, "
    "S. Lee, and V. Froelicher, “International application of a new probability algorithm for "
    "the diagnosis of coronary artery disease,” American Journal of Cardiology, vol. 64, "
    "no. 5, pp. 304–310, 1989, doi: 10.1016/0002-9149(89)90524-9.",
    "T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in Proc. 22nd ACM "
    "SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016, "
    "pp. 785–794, doi: 10.1145/2939672.2939785.",
    "Q. McNemar, “Note on the sampling error of the difference between correlated proportions "
    "or percentages,” Psychometrika, vol. 12, no. 2, pp. 153–157, 1947, "
    "doi: 10.1007/BF02295996.",
    "E. R. DeLong, D. M. DeLong, and D. L. Clarke-Pearson, “Comparing the areas under two or "
    "more correlated receiver operating characteristic curves: A nonparametric approach,” "
    "Biometrics, vol. 44, no. 3, pp. 837–845, 1988, doi: 10.2307/2531595.",
    "C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, “On calibration of modern neural "
    "networks,” in Proc. 34th International Conference on Machine Learning, PMLR vol. 70, "
    "2017, pp. 1321–1330.",
    "F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” Journal of Machine "
    "Learning Research, vol. 12, pp. 2825–2830, 2011.",
]

for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.6)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(f"[{i}] ")
    r.font.size = Pt(9)
    r.font.name = "Times New Roman"
    r2 = p.add_run(ref)
    r2.font.size = Pt(9)
    r2.font.name = "Times New Roman"

# ---------- thuoc tinh file ----------
cp = doc.core_properties
cp.title = "Dự đoán nguy cơ bệnh mạch vành: vai trò của chỉ số huyết động RPP và so sánh các mô hình học máy"
cp.author = "Đào Vũ Hoàng; Trần Bật Hưng"
cp.last_modified_by = "Đào Vũ Hoàng; Trần Bật Hưng"
cp.subject = "Báo cáo môn Phương pháp thống kê"

doc.save(OUT)
print("saved", OUT)
d2 = Document(OUT)
print("total words:", sum(len(p.text.split()) for p in d2.paragraphs))
