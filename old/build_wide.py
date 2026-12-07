"""2 cột cho chữ, nhưng hình và bảng trải rộng (section 1 cột bao quanh)."""
import copy

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report_backup_12trang.docx"
OUT = r"D:\Tài liêu năm 3\PPTK Y Sinh\_v_rong.docx"

doc = Document(SRC)
body = doc.element.body
paras = doc.paragraphs

# ---- tìm các cặp (caption, ảnh) ----
image_idx = [i for i, p in enumerate(paras) if p._p.findall(".//" + qn("w:drawing"))]
print("anh tai doan:", image_idx)

blocks = []
cur = None
for i in image_idx:
    cap = i - 1
    if cur is None:
        cur = [cap, i]
    elif cap == cur[1] + 1:          # caption ngay sau ảnh trước -> cùng block
        cur[1] = i
    else:
        blocks.append(tuple(cur))
        cur = [cap, i]
if cur:
    blocks.append(tuple(cur))
print("block:", blocks)

# ---- chuẩn bị sectPr mẫu ----
final_sect = body.find(qn("w:sectPr"))


def make_sect(num_cols):
    el = copy.deepcopy(final_sect)
    for c in el.findall(qn("w:cols")):
        el.remove(c)
    el.append(el.makeelement(qn("w:cols"), {qn("w:num"): str(num_cols), qn("w:space"): "425"}))
    for t in el.findall(qn("w:type")):
        el.remove(t)
    el.insert(0, el.makeelement(qn("w:type"), {qn("w:val"): "continuous"}))
    return el


def put_sect(par, num_cols):
    pPr = par._p.find(qn("w:pPr"))
    if pPr is None:
        pPr = par._p.makeelement(qn("w:pPr"), {})
        par._p.insert(0, pPr)
    for old in pPr.findall(qn("w:sectPr")):
        pPr.remove(old)
    pPr.append(make_sect(num_cols))


# chèn từ cuối lên để chỉ số không lệch
for start, end in reversed(blocks):
    put_sect(paras[end], 1)          # section chứa block: 1 cột
    if end + 1 < len(paras):
        put_sect(paras[end + 1], 2)  # trả lại 2 cột
    put_sect(paras[start - 1], 2)    # đóng section chữ phía trước

# ---- kích thước hình ----
for sh in doc.inline_shapes:
    ratio = sh.height / sh.width
    w = 11.5 if ratio > 1.0 else 16.0
    sh.width = Cm(w)
    sh.height = Cm(w * ratio)

# ---- bảng: giãn hết chiều rộng, chữ 10,5 ----
for t in doc.tables:
    cur_w = [c.width.cm if c.width else None for c in t.columns]
    if all(cur_w):
        factor = 16.6 / sum(cur_w)
        for i, w in enumerate(cur_w):
            t.columns[i].width = Cm(w * factor)
            for cell in t.columns[i].cells:
                cell.width = Cm(w * factor)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10.5)

doc.save(OUT)
print("saved", OUT, "| so section:", len(doc.sections))
