"""Scan the project code for phrasing that reads as machine-written."""
import pathlib

root = pathlib.Path(__file__).resolve().parents[1]
files = [
    "fuzzyap/fis.py",
    "fuzzyap/virtualpatient.py",
    "fuzzyap/controllers.py",
    "demo/FuzzyAP_LiveDemo.py",
]
phrases = ["so that", "ensures", "purely", "note that", "elegant", "robust",
           "clearly", "crucially", "designed to", "verbatim", "from scratch",
           "lookup table", "nobody", "collapses"]

for name in files:
    text = (root / name).read_text(encoding="utf-8")
    for i, line in enumerate(text.splitlines(), 1):
        if "\u2014" in line or "\u2013" in line:
            print(f"{name}:{i}: [dash] {line.strip()[:110]}")
            continue
        low = line.lower()
        stripped = line.strip()
        is_comment = stripped.startswith("#") or stripped.startswith('"""')
        is_print = stripped.startswith("print(") or stripped.startswith('"')
        for p in phrases:
            if p in low and (is_comment or is_print):
                print(f"{name}:{i}: [{p}] {stripped[:110]}")
                break
print("scan done")
