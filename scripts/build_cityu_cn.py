"""Build the Chinese version of the CityU deck."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pptx.oxml.ns import qn

import cityu_base as B
import cityu_slides_cn  # noqa: F401  (adds the slides on import)

prs = B.prs

# remove the template's own slides, keep the duplicated design slides
sldIdLst = prs.slides._sldIdLst
ids = list(sldIdLst)
for sld in ids[:B.ORIGINAL_COUNT]:
    rId = sld.get(qn("r:id"))
    prs.part.drop_rel(rId)
    sldIdLst.remove(sld)

# every run uses the CJK font, including the inherited template masters
B.use_cjk_fonts(prs.part._element)

out = B.ROOT / "FuzzyAP_Project_Report_CityU_CN.pptx"
prs.save(str(out))
print(f"slides: {len(prs.slides)}  ->  {out}  ({out.stat().st_size // 1024} kB)")
