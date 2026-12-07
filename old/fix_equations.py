"""Đưa từng công thức vào một section 1 cột để không bị chẻ qua hai cột."""
import copy

from docx import Document
from docx.oxml.ns import qn

PATH = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report.docx"
EQS = [46, 49, 54, 63, 65, 69, 71]

doc = Document(PATH)
body = doc.element.body
kids = list(body.iterchildren())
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


def put(el, n):
    assert el.tag == qn("w:p"), el.tag
    pPr = el.find(qn("w:pPr"))
    if pPr is None:
        pPr = el.makeelement(qn("w:pPr"), {})
        el.insert(0, pPr)
    for old in pPr.findall(qn("w:sectPr")):
        pPr.remove(old)
    pPr.append(make_sect(n))


def has_sect(el):
    pPr = el.find(qn("w:pPr"))
    return pPr is not None and pPr.find(qn("w:sectPr")) is not None


for i in reversed(EQS):
    assert kids[i].tag == qn("w:p"), (i, kids[i].tag)
    nxt = kids[i + 1]
    if nxt.tag == qn("w:p"):
        put(nxt, 2)
    else:
        newp = body.makeelement(qn("w:p"), {})
        nxt.addprevious(newp)
        put(newp, 2)
    put(kids[i], 1)
    prv = kids[i - 1]
    if prv.tag == qn("w:p") and not has_sect(prv):
        put(prv, 2)

doc.save(PATH)
print("saved | section:", len(doc.sections))
