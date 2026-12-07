"""Đo các phương án bố cục/cỡ chữ từ bản gốc của người dùng."""
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = r"D:\Tài liêu năm 3\PPTK Y Sinh\[pptk]report_backup_12trang.docx"
OUTDIR = r"D:\Tài liêu năm 3\PPTK Y Sinh"


def build(name, cols, body_pt, table_pt, fig_cm, margin_cm, abstract_pt=None, ref_pt=None,
          caption_pt=None):
    doc = Document(SRC)

    for sec in doc.sections:
        c = sec._sectPr.xpath("./w:cols")[0]
        c.set(qn("w:num"), str(cols))
        c.set(qn("w:space"), "425")
        sec.left_margin = sec.right_margin = Cm(margin_cm)
        sec.top_margin = sec.bottom_margin = Cm(margin_cm)

    for para in doc.paragraphs:
        if not para.runs:
            continue
        txt = para.text.strip()
        if txt.startswith("Tóm tắt") or txt.startswith("Từ khoá"):
            for r in para.runs:
                r.font.size = Pt(abstract_pt or body_pt)
            continue
        if txt.startswith("[") and len(txt) > 20:
            for r in para.runs:
                r.font.size = Pt(ref_pt or table_pt)
            continue
        if txt.startswith("Bảng ") or txt.startswith("Hình "):
            for r in para.runs:
                r.font.size = Pt(caption_pt or 8.5)
            continue
        r0 = para.runs[0]
        s = r0.font.size.pt if r0.font.size else None
        if s == 20 or (s == 14 and r0.bold):
            continue
        if s in (11, 12, 13, 14) and not r0.bold:
            for r in para.runs:
                r.font.size = Pt(body_pt)

    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(table_pt)

    for sh in doc.inline_shapes:
        ratio = sh.height / sh.width
        sh.width = Cm(fig_cm)
        sh.height = Cm(fig_cm * ratio)

    path = f"{OUTDIR}\\_v_{name}.docx"
    doc.save(path)
    print("saved", path)


if __name__ == "__main__":
    which = sys.argv[1]
    cfg = {
        "1cot_12": dict(cols=1, body_pt=12, table_pt=10, fig_cm=14, margin_cm=2),
        "1cot_11": dict(cols=1, body_pt=11, table_pt=9.5, fig_cm=14, margin_cm=2),
        "2cot_11": dict(cols=2, body_pt=11, table_pt=9.5, fig_cm=7.8, margin_cm=2),
        "2cot_12": dict(cols=2, body_pt=12, table_pt=10, fig_cm=7.8, margin_cm=2),
        "2cot_11m15": dict(cols=2, body_pt=11, table_pt=9.5, fig_cm=7.8, margin_cm=1.5),
        "1cot_12m15": dict(cols=1, body_pt=12, table_pt=10, fig_cm=14, margin_cm=1.5),
    }[which]
    build(which, **cfg)
