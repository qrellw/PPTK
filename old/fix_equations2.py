"""Bọc cả 7 công thức vào section 1 cột, có kiểm chứng."""
import copy
import re

from docx import Document
from docx.oxml.ns import qn

PATH = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"
doc = Document(PATH)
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


def set_cols(par, n):
    pPr = par._p.find(qn("w:pPr"))
    if pPr is None:
        pPr = par._p.makeelement(qn("w:pPr"), {})
        par._p.insert(0, pPr)
    for old in pPr.findall(qn("w:sectPr")):
        pPr.remove(old)
    pPr.append(make_sect(n))


def cols_of(par):
    pPr = par._p.find(qn("w:pPr"))
    if pPr is None:
        return None
    sp = pPr.find(qn("w:sectPr"))
    if sp is None:
        return None
    c = sp.find(qn("w:cols"))
    return c.get(qn("w:num")) if c is not None else None


paras = list(doc.paragraphs)
eq_idx = []
for i, p in enumerate(paras):
    t = p.text.strip()
    if re.search(r"\(\d\)\s*$", t) and len(t) < 200 and "=" in t:
        eq_idx.append(i)

print("tim thay", len(eq_idx), "cong thuc tai:", eq_idx)

for i in eq_idx:
    if i + 1 < len(paras):
        set_cols(paras[i + 1], 2)
    set_cols(paras[i], 1)
    if i > 0:
        prev = paras[i - 1]
        if cols_of(prev) is None and not prev.text.strip().startswith("Bảng"):
            set_cols(prev, 2)

doc.save(PATH)
print("saved | section:", len(doc.sections))
print("kiem chung:")
for i in eq_idx:
    print(f"   cols={cols_of(paras[i])} | {paras[i].text.strip()[:45]!r}")
