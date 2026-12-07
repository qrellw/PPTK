"""Extract full text (paragraphs + tables, in document order) from a .docx."""
import sys
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(parent):
    from docx.oxml.ns import qn

    body = parent.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


path = sys.argv[1]
doc = Document(path)

print("=" * 70)
print("FILE:", path)
print("=" * 70)

n = 0
for block in iter_block_items(doc):
    if isinstance(block, Paragraph):
        txt = block.text.strip()
        if not txt:
            continue
        n += 1
        style = block.style.name if block.style is not None else ""
        print(f"[P{n:03d}][{style}] {txt}")
    else:
        n += 1
        print(f"\n[TABLE {n}] rows={len(block.rows)} cols={len(block.columns)}")
        for r_i, row in enumerate(block.rows):
            cells = []
            for cell in row.cells:
                cells.append(cell.text.replace("\n", " / ").strip())
            print(f"  R{r_i}: " + " | ".join(cells))
        print()

print("=" * 70)
print("TOTAL BLOCKS:", n)
