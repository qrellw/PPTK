"""Dựng lại bản cuối: bảng/hình rộng + chỉ 2 công thức dài full-width + sửa chữ."""
import copy
import re

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report_backup_12trang.docx"
OUT = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"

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

P36 = (
    "RPP có thể được đo theo hai cách khác nhau. Zhou và cộng sự [10] tính RPP từ nhịp tim và huyết áp "
    "tâm thu đo cùng thời điểm khi bệnh nhân nhập viện, còn Na và cộng sự [11] dùng RPP cực đại, với cả "
    "hai đại lượng được đo tại đỉnh gắng sức. Bộ dữ liệu Cleveland chỉ có huyết áp tâm thu lúc nghỉ và "
    "nhịp tim tối đa khi gắng sức, tức hai đại lượng không cùng trạng thái sinh lý. Vì vậy chỉ số dùng "
    "trong báo cáo này là một xấp xỉ của RPP cực đại, và cần được đọc như một biến tổng hợp từ hai phép "
    "đo riêng lẻ chứ không phải một đại lượng sinh lý đơn nhất."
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

doc = Document(SRC)
body = doc.element.body
final = body.find(qn("w:sectPr"))


def make_sect(n):
    el = copy.deepcopy(final)
    for c in el.findall(qn("w:cols")):
        el.remove(c)
    el.append(el.makeelement(qn("w:cols"), {qn("w:num"): str(n), qn("w:space"): "425"}))
    for t in el.findall(qn("w:type")):
        el.remove(t)
    el.insert(0, el.makeelement(qn("w:type"), {qn("w:val"): "continuous"}))
    return el


def set_cols_el(el, n):
    assert el.tag == qn("w:p"), el.tag
    pPr = el.find(qn("w:pPr"))
    if pPr is None:
        pPr = el.makeelement(qn("w:pPr"), {})
        el.insert(0, pPr)
    for old in pPr.findall(qn("w:sectPr")):
        pPr.remove(old)
    pPr.append(make_sect(n))


# ---------- 1. sửa chữ ----------
FIX = {
    "Một hướng tiếp cận khác": P17,
    "Tài liệu dùng hai cách đo": P36,
    "Chiều của kết quả này ngược": P107,
}
for para in doc.paragraphs:
    for pref, new in FIX.items():
        if para.text.strip().startswith(pref):
            size = para.runs[0].font.size.pt if para.runs and para.runs[0].font.size else 13
            for r in list(para.runs):
                r._element.getparent().remove(r._element)
            run = para.add_run(new)
            run.font.size = Pt(size)
            run.font.name = "Times New Roman"

# ---------- 2. bảng + hình rộng ----------
kids = list(body.iterchildren())
BLOCKS = [(33, 34), (58, 59), (80, 81), (87, 93), (96, 97), (105, 107), (118, 121)]

for s0, e0 in reversed(BLOCKS):
    if kids[e0].tag == qn("w:tbl"):
        newp = body.makeelement(qn("w:p"), {})
        kids[e0].addnext(newp)
        set_cols_el(newp, 1)
        set_cols_el(kids[e0 + 1], 2)
    else:
        set_cols_el(kids[e0], 1)
        set_cols_el(kids[e0 + 1], 2)
    set_cols_el(kids[s0 - 1], 2)

for t in doc.tables:
    cur = [c.width.cm if c.width else None for c in t.columns]
    if all(cur):
        f = 16.6 / sum(cur)
        for i, w in enumerate(cur):
            t.columns[i].width = Cm(w * f)
            for cell in t.columns[i].cells:
                cell.width = Cm(w * f)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10.5)

for sh in doc.inline_shapes:
    ratio = sh.height / sh.width
    w = 11.5 if ratio > 1.0 else 16.0
    sh.width = Cm(w)
    sh.height = Cm(w * ratio)

# ---------- 3. chỉ công thức (4) và (6) full width ----------
paras = list(doc.paragraphs)
TARGET = ("(4)", "(6)", "(7)")
for i, p in enumerate(paras):
    t = p.text.strip()
    if any(t.endswith(x) for x in TARGET):
        if i + 1 < len(paras):
            set_cols_el(paras[i + 1]._p, 2)
        set_cols_el(p._p, 1)
        if i > 0 and not paras[i - 1].text.strip().startswith("Bảng"):
            pPr = paras[i - 1]._p.find(qn("w:pPr"))
            has = pPr is not None and pPr.find(qn("w:sectPr")) is not None
            if not has:
                set_cols_el(paras[i - 1]._p, 2)

# ---------- 4. giữ bảng liền ----------
from docx.oxml import OxmlElement

for t in doc.tables:
    rows = t.rows
    for ri, row in enumerate(rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if ri < len(rows) - 1:
            for c in row.cells:
                for pp in c.paragraphs:
                    pp.paragraph_format.keep_with_next = True

doc.save(OUT)
print("saved", OUT, "| section:", len(doc.sections))
