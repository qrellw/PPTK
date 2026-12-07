"""Inject saved PNG figures as inline display outputs into model_final.ipynb."""
import base64
import json
from pathlib import Path

import nbformat as nbf

nb_path = Path("model_final.ipynb")
nb = nbf.read(nb_path, as_version=4)

FIGS = {
    "final_03_calibration.png": 1000,
    "final_01_confusion_roc_pr.png": 1300,
    "final_04_bootstrap_accuracy.png": 850,
    "final_05_feature_importance.png": 1200,
}

count = 0
for cell in nb.cells:
    if cell.cell_type != "code":
        continue
    src = cell.source
    if "savefig" not in src:
        continue
    for fname, width in FIGS.items():
        if fname in src:
            p = Path(fname)
            if not p.exists():
                print("missing", fname)
                continue
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            cell.outputs.append(
                nbf.v4.new_output(
                    "display_data",
                    data={"image/png": b64, "text/plain": f"<Figure size 1000x400 with 1 Axes> [{fname}]"},
                    metadata={"image/png": {"width": width}},
                )
            )
            count += 1
            print(f"injected {fname}")

nbf.write(nb, nb_path)
print("total injected:", count)

# verify
nb2 = nbf.read(nb_path, as_version=4)
imgs = sum(
    1
    for c in nb2.cells
    if c.cell_type == "code"
    for o in c.get("outputs", [])
    if o.get("output_type") == "display_data" and "image/png" in o.get("data", {})
)
print("images now in notebook:", imgs)
