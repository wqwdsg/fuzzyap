"""Build the FuzzyAP report deck on top of the CityU presentation template.

The template is used as the design donor: its cover, contents, section divider,
content header and closing slide are duplicated and re-populated, so the deck
inherits the CityU master, fonts, colours and navigation bar exactly.
"""

from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(r"E:\xwechat_files\wxid_5owl5k018n1911_7b75\msg\file\2026-11\CityU PPT(4).pptx")
OUT = ROOT / "FuzzyAP_Project_Report_CityU.pptx"
FIG = ROOT / "figures"

# ------------------------------------------------------------------ tokens -- #
MAGENTA = RGBColor(0xBA, 0x1B, 0x4D)
ORANGE = RGBColor(0xE0, 0x6E, 0x33)
INK = RGBColor(0x3A, 0x3A, 0x3A)
GRAY = RGBColor(0x6E, 0x6E, 0x6E)
LIGHT = RGBColor(0xFA, 0xE9, 0xEF)
PINK = RGBColor(0xF7, 0xD3, 0xDE)
BORDER = RGBColor(0xE6, 0xC3, 0xD0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x2E, 0x7D, 0x5B)
FONT = "Arial"

CJK_FONT = "Microsoft YaHei"


def use_cjk_fonts(obj):
    """Add a CJK font to every run in a shape tree (or every run in the file)."""
    for node in obj.iter():
        if node.tag not in (qn("a:rPr"), qn("a:endParaRPr"), qn("a:defRPr")):
            continue
        for tag in ("a:latin", "a:ea", "a:cs"):
            el = node.find(qn(tag))
            if el is not None:
                el.set("typeface", CJK_FONT)

SECTIONS = [
    ("Background & existing problem", "3–6"),
    ("Literature survey", "7"),
    ("Idea of solution & system design", "9–10"),
    ("Theory & methodology", "12–16"),
    ("Results & performance", "18–20"),
    ("Conclusion, impact & demo links", "22–25"),
]
TAB_LABELS = ["Background", "Literature", "Solution &\ndesign", "Theory &\nmethod",
              "Results", "Conclusion"]

prs = Presentation(str(TEMPLATE))
DONORS = {i: prs.slides[i] for i in (0, 1, 2, 3, 22)}
ORIGINAL_COUNT = len(prs.slides)

# --------------------------------------------------------------- utilities -- #
def _remap_images(el, src_part, dst_part):
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    for node in el.iter():
        for attr in (qn("r:embed"), qn("r:link")):
            rid = node.get(attr)
            if not rid:
                continue
            try:
                part = src_part.related_part(rid)
            except KeyError:
                continue
            node.set(attr, dst_part.relate_to(part, RT.IMAGE))


def dup(src_slide):
    dest = prs.slides.add_slide(src_slide.slide_layout)
    for shp in list(dest.shapes):
        shp._element.getparent().remove(shp._element)
    for shp in src_slide.shapes:
        el = copy.deepcopy(shp._element)
        _remap_images(el, src_slide.part, dest.part)
        dest.shapes._spTree.append(el)
    return dest


def set_lines(tf, lines, size=None, color=None, bold=True, font=FONT,
              align=PP_ALIGN.LEFT, space_after=0):
    """Rewrite a text frame keeping the first paragraph's formatting."""
    body = tf._txBody
    paras = body.findall(qn("a:p"))
    first = paras[0]
    for extra in paras[1:]:
        body.remove(extra)
    runs = first.findall(qn("a:r"))
    rpr_src = runs[0].find(qn("a:rPr"))
    for r in runs[1:]:
        first.remove(r)

    def fill_para(p, text):
        r = p.findall(qn("a:r"))[0]
        t = r.find(qn("a:t"))
        t.text = text
        rpr = r.find(qn("a:rPr"))
        if rpr is not None:
            if size:
                rpr.set("sz", str(int(size * 100)))
            if bold is not None:
                rpr.set("b", "1" if bold else "0")
            fill = rpr.find(qn("a:solidFill"))
            if color is not None:
                if fill is None:
                    fill = etree.SubElement(rpr, qn("a:solidFill"))
                for child in list(fill):
                    fill.remove(child)
                etree.SubElement(fill, qn("a:srgbClr")).set("val", str(color))

    fill_para(first, lines[0])
    for line in lines[1:]:
        p = copy.deepcopy(first)
        fill_para(p, line)
        body.append(p)
    for p in body.findall(qn("a:p")):
        ppr = p.find(qn("a:pPr"))
        if ppr is not None:
            ppr.set("algn", "l" if align == PP_ALIGN.LEFT else "ctr")
            if space_after:
                aft = ppr.find(qn("a:spcAft"))
                if aft is None:
                    aft = etree.SubElement(ppr, qn("a:spcAft"))
                for child in list(aft):
                    aft.remove(child)
                etree.SubElement(aft, qn("a:spcPts")).set("val", str(int(space_after * 100)))


def shape_text(sh):
    if not sh.has_text_frame:
        return ""
    return sh.text_frame.text.strip()


def set_bullet_size(shape, points: int) -> None:
    """Shrink the bullet glyph that paragraph properties inherit (a:buSzPts)."""
    body = shape.text_frame._txBody
    for ppr in body.iter(qn("a:pPr")):
        bu = ppr.find(qn("a:buSzPts"))
        if bu is not None:
            bu.set("val", str(points))


# -------------------------------------------------------------- primitives -- #
def rect(slide, x, y, w, h, fill=None, line=None, line_w=1.0, radius=None,
         shadow=False):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shp.adjustments[0] = radius
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = shadow
    if shp.has_text_frame:
        shp.text_frame.text = ""
    return shp


def text(slide, x, y, w, h, content, size=14, bold=False, color=INK,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.1,
         italic=False, font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = content.split("\n")
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = lines[0]
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    for line in lines[1:]:
        p2 = tf.add_paragraph()
        p2.alignment = align
        p2.line_spacing = line_spacing
        r2 = p2.add_run()
        r2.text = line
        r2.font.name = font
        r2.font.size = Pt(size)
        r2.font.bold = bold
        r2.font.italic = italic
        r2.font.color.rgb = color
    return box


def rich(slide, x, y, w, h, paras, size=13, color=INK, line_spacing=1.12,
         space_after=4):
    """paras: list of list of (text, {bold,color,size,italic})"""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        for txt, opt in para:
            r = p.add_run()
            r.text = txt
            r.font.name = FONT
            r.font.size = Pt(opt.get("size", size))
            r.font.bold = opt.get("bold", False)
            r.font.italic = opt.get("italic", False)
            r.font.color.rgb = opt.get("color", color)
    return box


def bullets(slide, x, y, w, h, items, size=13, gap=6, color=INK, marker_color=MAGENTA,
            line_spacing=1.1):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(gap)
        r = p.add_run()
        r.text = "▪  "
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.color.rgb = marker_color
        if isinstance(item, tuple):
            lead, rest = item
            a = p.add_run(); a.text = lead
            a.font.name = FONT; a.font.size = Pt(size); a.font.bold = True
            a.font.color.rgb = color
            b = p.add_run(); b.text = rest
            b.font.name = FONT; b.font.size = Pt(size); b.font.color.rgb = color
        else:
            a = p.add_run(); a.text = item
            a.font.name = FONT; a.font.size = Pt(size); a.font.color.rgb = color
    return box


def card(slide, x, y, w, h, fill=WHITE, line=BORDER, accent=None, accent_w=0.07,
         radius=0.03):
    shp = rect(slide, x, y, w, h, fill=fill, line=line, line_w=1.0, radius=radius)
    if accent:
        rect(slide, x, y, accent_w, h, fill=accent)
    return shp


def picture(slide, name, x, y, w=None, h=None):
    path = FIG / name
    if h is not None and w is None:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(h))
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))


def notes(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt


def _cell_border(cell, color="E6C3D0", width=6350):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnB", "a:lnT", "a:lnR", "a:lnL"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = etree.Element(qn(tag))
        ln.set("w", str(width))
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        fill = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(fill, qn("a:srgbClr")).set("val", color)
        tcPr.insert(0, ln)


def set_cell(cell, txt, size=10, bold=False, color=INK, fill=WHITE,
             align=PP_ALIGN.LEFT, border="E6C3D0"):
    cell.text = ""
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.07)
    cell.margin_right = Inches(0.07)
    cell.margin_top = Inches(0.02)
    cell.margin_bottom = Inches(0.02)
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = txt
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill
    if border:
        _cell_border(cell, border)


def table(slide, rows, x, y, w, h, widths, header_fill=MAGENTA, font=10,
          header_font=10, row_h=None):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y),
                                   Inches(w), Inches(h))
    tbl = shape.table
    tblPr = tbl._tbl.find(qn("a:tblPr"))
    for child in list(tblPr):
        if child.tag == qn("a:tableStyleId"):
            tblPr.remove(child)
    for i, cw in enumerate(widths):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        if row_h:
            tbl.rows[r].height = Inches(row_h[0] if r == 0 else row_h[1])
        for c, val in enumerate(row):
            if r == 0:
                set_cell(tbl.cell(r, c), val, size=header_font, bold=True,
                         color=WHITE, fill=header_fill, align=PP_ALIGN.CENTER)
            else:
                fill = WHITE if r % 2 else LIGHT
                b = val.startswith("**")
                set_cell(tbl.cell(r, c), val.replace("**", ""), size=font, bold=b,
                         fill=fill,
                         align=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER)
    return tbl
