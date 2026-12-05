"""Build FuzzyAP_Project_Report.pptx from the three slide modules."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import deck_base as B

import deck_s1   # noqa: F401  (slides 1-9)
import deck_s2   # noqa: F401  (slides 10-15)
import deck_s3   # noqa: F401  (slides 16-19)

prs = B.prs
TOTAL = 19

# page numbers on every slide except the title
for idx, slide in enumerate(prs.slides, start=1):
    if idx == 1:
        continue
    B.footer(slide, idx, TOTAL)

out = Path(__file__).resolve().parents[1] / "FuzzyAP_Project_Report.pptx"
prs.save(str(out))
print("slides:", len(prs.slides), "saved", out, out.stat().st_size // 1024, "kB")
