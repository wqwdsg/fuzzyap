"""Execute the notebook's code cells to check for errors."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")

nb_path = ROOT / "demo" / "FuzzyAP_Demo.ipynb"
nb = json.loads(nb_path.read_text(encoding="utf-8"))

import os
os.chdir(ROOT)   # emulate opening the notebook in the repo root

ns = {"__name__": "__main__"}
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] != "code":
        continue
    src = "".join(cell["source"])
    src = src.replace("plt.show()", "plt.close('all')")
    print(f"\n--- cell {i} ---")
    try:
        exec(compile(src, f"cell{i}", "exec"), ns)
    except Exception as exc:  # noqa: BLE001
        print("FAILED:", type(exc).__name__, exc)
        raise
print("\nnotebook executed successfully")
