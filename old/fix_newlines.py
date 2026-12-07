"""Fix literal backslash-n that leaked into one cell's source and output."""
from pathlib import Path
import nbformat as nbf

nb_path = Path("model_final.ipynb")
nb = nbf.read(nb_path, as_version=4)

DOUBLE = chr(92) + chr(92) + "n"   # \\n  (3 chars)
SINGLE = chr(92) + "n"             # \n   (2 chars)
NL = chr(10)

fixed_src = fixed_out = 0
for cell in nb.cells:
    if cell.cell_type != "code":
        continue
    if DOUBLE in cell.source:
        cell.source = cell.source.replace(DOUBLE, SINGLE)
        fixed_src += 1
    for out in cell.get("outputs", []):
        if "text" in out:
            text = "".join(out["text"])
            if DOUBLE in text or SINGLE in text:
                new = text.replace(DOUBLE, NL).replace(SINGLE, NL)
                if new != text:
                    out["text"] = new
                    fixed_out += 1

nbf.write(nb, nb_path)
print(f"fixed source cells: {fixed_src} | fixed outputs: {fixed_out}")

nb2 = nbf.read(nb_path, as_version=4)
for c in nb2.cells:
    if "Nested CV:" in c.source:
        for o in c.get("outputs", []):
            if "text" in o:
                print("---\n" + "".join(o["text"])[:900])
