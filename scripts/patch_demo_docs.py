"""Align the demo narration docs with the renamed section labels (no PART numbers)."""
import pathlib

root = pathlib.Path(__file__).resolve().parents[1] / "scripts"

jobs = {
    "make_demo_60s.py": [
        ("PART 1 段：", "第 1 段："),
        ("PART 2 段：", "第 2 段："),
        ("PART 3 段：", "第 3 段："),
        ("PART 5 段：", "第 5 段："),
    ],
    "make_demo_narration.py": [
        ("终端：PART 1 —— ", "终端：1. "),
        ("终端：PART 2 —— ", "终端：2. "),
        ("终端：PART 3 —— ", "终端：3. "),
        ("终端：PART 4 —— ", "终端：4. "),
        ("终端：PART 5 —— ", "终端：5. "),
    ],
}

for name, pairs in jobs.items():
    p = root / name
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
    print("patched", p.name)
