"""Inspect the CityU template's design values (colours, fonts, geometry)."""
from pptx import Presentation
from pptx.util import Emu

P = r"E:\xwechat_files\wxid_5owl5k018n1911_7b75\msg\file\2026-11\CityU PPT(4).pptx"
prs = Presentation(P)


def solid(sh):
    try:
        if sh.fill.type == 1:  # MSO_FILL.SOLID
            return str(sh.fill.fore_color.rgb)
    except AttributeError:
        return None
    except Exception:
        return None
    return None


def fonts(sh):
    out = []
    if not sh.has_text_frame:
        return out
    for para in sh.text_frame.paragraphs:
        for r in para.runs:
            f = r.font
            try:
                col = str(f.color.rgb)
            except Exception:
                col = None
            out.append((f.name, f.size.pt if f.size else None, f.bold, col, r.text[:38]))
    return out


for idx in (0, 1, 2, 3):
    s = prs.slides[idx]
    print(f"=== slide {idx+1} ===")
    for sh in s.shapes:
        print(f" {sh.name[:20]:<20} fill={solid(sh)}")
        for f in fonts(sh)[:3]:
            print("      font:", f)

print("\n=== theme fonts / colours ===")
master = prs.slide_masters[0]
theme = master.part.part_related_by(
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme")
from lxml import etree
root = etree.fromstring(theme.blob)
ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
for el in root.findall(".//a:clrScheme/*", ns):
    child = list(el)[0]
    print(" theme colour", el.tag.split("}")[1], child.get("val") or child.get("lastClr"))
for el in root.findall(".//a:fontScheme/a:majorFont/a:latin", ns):
    print(" major latin:", el.get("typeface"))
for el in root.findall(".//a:fontScheme/a:minorFont/a:latin", ns):
    print(" minor latin:", el.get("typeface"))
