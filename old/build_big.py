"""Bản 1 cột, chữ to, hình/bảng rộng — không giới hạn trang."""
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report_backup_12trang.docx"
OUT = r"D:\Tài liêu năm 3\PPTK Y Sinh\_v_to.docx"

BODY = float(sys.argv[1]) if len(sys.argv) > 1 else 13
TABLE = float(sys.argv[2]) if len(sys.argv) > 2 else 10.5
FIG = float(sys.argv[3]) if len(sys.argv) > 3 else 15
TABLE_W = 16.6

doc = Document(SRC)

# 1 cột toàn bộ, lề 2 cm
for sec in doc.sections:
    c = sec._sectPr.xpath("./w:cols")[0]
    c.set(qn("w:num"), "1")
    c.set(qn("w:space"), "425")
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(2.0)

# cỡ chữ
for para in doc.paragraphs:
    if not para.runs:
        continue
    txt = para.text.strip()
    if txt.startswith("Tóm tắt") or txt.startswith("Từ khoá"):
        for r in para.runs:
            r.font.size = Pt(BODY - 1)
        continue
    if txt.startswith("[") and len(txt) > 20:
        for r in para.runs:
            r.font.size = Pt(TABLE)
        continue
    if txt.startswith("Bảng ") or txt.startswith("Hình "):
        for r in para.runs:
            r.font.size = Pt(9.5)
        continue
    r0 = para.runs[0]
    s = r0.font.size.pt if r0.font.size else None
    if s == 20 or (s == 14 and r0.bold):
        continue
    if s in (11, 12, 13, 14) and not r0.bold:
        for r in para.runs:
            r.font.size = Pt(BODY)

# bảng: chữ + giãn hết chiều rộng
for t in doc.tables:
    cur = []
    for col in t.columns:
        cur.append(col.width.cm if col.width else None)
    if all(cur):
        total = sum(cur)
        factor = TABLE_W / total
        for i, w in enumerate(cur):
            t.columns[i].width = Cm(w * factor)
            for cell in t.columns[i].cells:
                cell.width = Cm(w * factor)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(TABLE)

# hình
for sh in doc.inline_shapes:
    ratio = sh.height / sh.width
    sh.width = Cm(FIG)
    sh.height = Cm(FIG * ratio)

doc.save(OUT)
print(f"saved {OUT} | body {BODY} | table {TABLE} | fig {FIG}")
