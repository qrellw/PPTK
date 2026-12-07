"""Print OMML equation text from a docx, in document order, with surrounding paragraph."""
import sys
from docx import Document
from docx.oxml.ns import qn

path = sys.argv[1]
doc = Document(path)
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"

for i, p in enumerate(doc.paragraphs, 1):
    maths = p._p.findall(".//" + qn("m:oMath"))
    if not maths:
        continue
    for m in maths:
        # collect all m:t text nodes in order
        parts = [t.text or "" for t in m.iter(qn("m:t"))]
        print(f"P{i:03d}: [{''.join(parts)}]  || ctx: {p.text.strip()[:80]}")
