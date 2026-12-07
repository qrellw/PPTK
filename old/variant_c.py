"""Phương án C: gộp 1 section, 2 cột, 10,5pt; refs 9; caption 8,5; bảng 9."""
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"
OUT = r"D:\Tài liêu năm 3\PPTK Y Sinh\_tmp_C_gon.docx"

doc = Document(SRC)

# 1) gộp section: bỏ sectPr nằm trong đoạn
body = doc.element.body
removed = 0
for p in body.iterchildren(qn("w:p")):
    pPr = p.find(qn("w:pPr"))
    if pPr is None:
        continue
    sp = pPr.find(qn("w:sectPr"))
    if sp is not None:
        pPr.remove(sp)
        removed += 1
print("bo section break trong doan:", removed)

# 2) section cuối -> 2 cột
sec = doc.sections[0]
cols = sec._sectPr.xpath("./w:cols")[0]
cols.set(qn("w:num"), "2")
cols.set(qn("w:space"), "425")
print("so section con lai:", len(doc.sections))

# 3) cỡ chữ
for para in doc.paragraphs:
    if not para.runs:
        continue
    txt = para.text.strip()
    if txt.startswith("Tóm tắt") or txt.startswith("Từ khoá"):
        for r in para.runs:
            r.font.size = Pt(9)
        continue
    if txt.startswith("[") and len(txt) > 20:          # tài liệu tham khảo
        for r in para.runs:
            r.font.size = Pt(9)
        continue
    if txt.startswith("Bảng ") or txt.startswith("Hình "):   # chú thích
        for r in para.runs:
            r.font.size = Pt(8.5)
        continue
    r0 = para.runs[0]
    s = r0.font.size.pt if r0.font.size else None
    if s == 20 or (s == 14 and r0.bold):
        continue
    if s in (13, 14) and not r0.bold:
        for r in para.runs:
            r.font.size = Pt(10.5)

for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)

doc.save(OUT)
print("saved:", OUT)
