"""Bảng + hình trải rộng 1 cột, chữ vẫn 2 cột (xử lý cả khối kết thúc bằng bảng)."""
import copy

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report_backup_12trang.docx"
OUT = r"D:\Tài liêu năm 3\PPTK Y Sinh\_v_rong2.docx"

BLOCKS = [(33, 34), (58, 59), (80, 81), (87, 93), (96, 97), (105, 107), (118, 121)]

doc = Document(SRC)
body = doc.element.body
children = list(body.iterchildren())
final_sect = body.find(qn("w:sectPr"))


def make_sect(n):
    el = copy.deepcopy(final_sect)
    for c in el.findall(qn("w:cols")):
        el.remove(c)
    el.append(el.makeelement(qn("w:cols"), {qn("w:num"): str(n), qn("w:space"): "425"}))
    for t in el.findall(qn("w:type")):
        el.remove(t)
    el.insert(0, el.makeelement(qn("w:type"), {qn("w:val"): "continuous"}))
    return el


def put_sect(el, n):
    assert el.tag == qn("w:p"), el.tag
    pPr = el.find(qn("w:pPr"))
    if pPr is None:
        pPr = el.makeelement(qn("w:pPr"), {})
        el.insert(0, pPr)
    for old in pPr.findall(qn("w:sectPr")):
        pPr.remove(old)
    pPr.append(make_sect(n))


def put_sect_idx(idx, n):
    put_sect(children[idx], n)


for s, e in reversed(BLOCKS):
    if children[e].tag == qn("w:tbl"):
        # chèn đoạn rỗng sau bảng để mang sectPr
        newp = body.makeelement(qn("w:p"), {})
        children[e].addnext(newp)
        put_sect(newp, 1)
        put_sect_idx(e + 1, 2)      # đoạn gốc sau bảng -> trả 2 cột
    else:
        put_sect_idx(e, 1)
        put_sect_idx(e + 1, 2)
    put_sect_idx(s - 1, 2)          # đóng section chữ phía trước

# bảng rộng + chữ 10,5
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

# hình
for sh in doc.inline_shapes:
    ratio = sh.height / sh.width
    w = 11.5 if ratio > 1.0 else 16.0
    sh.width = Cm(w)
    sh.height = Cm(w * ratio)


# giu bang lien: khong tach dong, cac dong truoc giu voi dong sau
from docx.oxml import OxmlElement
for t in doc.tables:
    rows = t.rows
    for ri, row in enumerate(rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        if ri < len(rows) - 1:
            for c in row.cells:
                for pp in c.paragraphs:
                    pp.paragraph_format.keep_with_next = True

doc.save(OUT)
print("saved", OUT, "| section:", len(doc.sections))
