"""Tạo hai phương án thu gọn để đo số trang."""
import shutil

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"
BASE = r"D:\Tài liêu năm 3\PPTK Y Sinh"


def shrink(doc, body_pt, table_pt, abstract_pt):
    for para in doc.paragraphs:
        if not para.runs:
            continue
        txt = para.text.strip()
        if txt.startswith("Tóm tắt") or txt.startswith("Từ khoá"):
            for r in para.runs:
                r.font.size = Pt(abstract_pt)
            continue
        r0 = para.runs[0]
        s = r0.font.size.pt if r0.font.size else None
        if s == 20 or (s == 14 and r0.bold):
            continue                      # tiêu đề: giữ nguyên
        if s in (13, 14) and not r0.bold:
            for r in para.runs:
                r.font.size = Pt(body_pt)
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(table_pt)


# Phương án B: giữ 1 cột
b = Document(SRC)
shrink(b, 10.5, 9, 9)
pB = BASE + r"\_tmp_B_1cot.docx"
b.save(pB)
print("B saved:", pB)

# Phương án A: quay lại 2 cột
a = Document(SRC)
shrink(a, 10.5, 9, 9)
sec = a.sections[0]
cols = sec._sectPr.xpath("./w:cols")[0]
cols.set(qn("w:num"), "2")
cols.set(qn("w:space"), "425")
pA = BASE + r"\_tmp_A_2cot.docx"
a.save(pA)
print("A saved:", pA)
