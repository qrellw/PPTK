"""Phương án D: tiêu đề + tác giả + tóm tắt full-width, thân bài 2 cột."""
import copy

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"
OUT = r"D:\Tài liêu năm 3\PPTK Y Sinh\_tmp_D2_10pt.docx"

doc = Document(SRC)
body = doc.element.body

# 1) bỏ mọi sectPr nằm trong đoạn
for p in list(body.iterchildren(qn("w:p"))):
    pPr = p.find(qn("w:pPr"))
    if pPr is not None:
        sp = pPr.find(qn("w:sectPr"))
        if sp is not None:
            pPr.remove(sp)

# 2) chèn sectPr (1 cột) vào sau đoạn "Từ khoá"
final_sect = body.find(qn("w:sectPr"))
anchor = None
for p in body.iterchildren(qn("w:p")):
    txt = "".join(t.text or "" for t in p.iter(qn("w:t")))
    if txt.strip().startswith("Từ khoá"):
        anchor = p
        break
assert anchor is not None, "khong tim thay doan Tu khoa"

new_sect = copy.deepcopy(final_sect)
for c in new_sect.findall(qn("w:cols")):
    new_sect.remove(c)
cols1 = new_sect.makeelement(qn("w:cols"), {qn("w:num"): "1", qn("w:space"): "425"})
new_sect.append(cols1)
pPr = anchor.find(qn("w:pPr"))
if pPr is None:
    pPr = anchor.makeelement(qn("w:pPr"), {})
    anchor.insert(0, pPr)
pPr.append(new_sect)

# 3) section cuối: 2 cột
for c in final_sect.findall(qn("w:cols")):
    final_sect.remove(c)
cols2 = final_sect.makeelement(qn("w:cols"), {qn("w:num"): "2", qn("w:space"): "425"})
final_sect.append(cols2)

# 4) cỡ chữ
for para in doc.paragraphs:
    if not para.runs:
        continue
    txt = para.text.strip()
    if txt.startswith("Tóm tắt") or txt.startswith("Từ khoá"):
        for r in para.runs:
            r.font.size = Pt(9)
        continue
    if txt.startswith("[") and len(txt) > 20:
        for r in para.runs:
            r.font.size = Pt(9)
        continue
    if txt.startswith("Bảng ") or txt.startswith("Hình "):
        for r in para.runs:
            r.font.size = Pt(8.5)
        continue
    r0 = para.runs[0]
    s = r0.font.size.pt if r0.font.size else None
    if s == 20:
        for r in para.runs:
            r.font.size = Pt(16)
        continue
    if s == 14 and r0.bold:
        continue
    if s in (13, 14) and not r0.bold:
        for r in para.runs:
            r.font.size = Pt(10)

for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)

doc.save(OUT)
print("saved:", OUT, "| so section:", len(doc.sections))
