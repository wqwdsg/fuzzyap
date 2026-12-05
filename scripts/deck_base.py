"""Build the FuzzyAP report deck (python-pptx).

Design system: 16:9, teal medical palette, one idea per slide, every claim
traceable to a slide in results/.
"""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
OUT = ROOT / "FuzzyAP_Project_Report.pptx"

# ------------------------------------------------------------------ theme --- #
INK = RGBColor(0x0F, 0x2E, 0x36)
TEAL = RGBColor(0x0E, 0x7C, 0x86)
MINT = RGBColor(0x2E, 0x9E, 0x8F)
AMBER = RGBColor(0xD9, 0x82, 0x2B)
GRAY = RGBColor(0x6A, 0x7B, 0x83)
LGRAY = RGBColor(0x9F, 0xB0, 0xB8)
LIGHT = RGBColor(0xF2, 0xF7, 0xF8)
BORDER = RGBColor(0xD5, 0xE0, 0xE4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xB2, 0x3A, 0x48)
PURPLE = RGBColor(0x6D, 0x5B, 0xD0)
CREAM = RGBColor(0xFB, 0xF6, 0xEF)

FONT = "Segoe UI"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]

# ---------------------------------------------------------------- helpers --- #
def add_slide():
    return prs.slides.add_slide(BLANK)


def textbox(slide, x, y, w, h, text="", size=15, bold=False, color=INK,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=FONT,
            line_spacing=1.15, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    f = run.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    return box


def richbox(slide, x, y, w, h, runs, size=15, color=INK, line_spacing=1.15,
            space_after=0, align=PP_ALIGN.LEFT):
    """runs: list of paragraphs; each paragraph is a list of (text, dict) tuples."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        for text, opts in para:
            r = p.add_run()
            r.text = text
            f = r.font
            f.name = FONT
            f.size = Pt(opts.get("size", size))
            f.bold = opts.get("bold", False)
            f.italic = opts.get("italic", False)
            f.color.rgb = opts.get("color", color)
    return box


def header(slide, kicker, title, subtitle=None):
    textbox(slide, 0.75, 0.42, 11.8, 0.28, kicker.upper(), size=10.5, bold=True,
            color=TEAL)
    textbox(slide, 0.75, 0.72, 11.9, 0.72, title, size=26, bold=True, color=INK,
            line_spacing=1.0)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.52),
                                  Inches(11.83), Inches(0.018))
    line.fill.solid(); line.fill.fore_color.rgb = BORDER
    line.line.fill.background()
    line.shadow.inherit = False
    if subtitle:
        textbox(slide, 0.75, 1.66, 11.83, 0.3, subtitle, size=12.5, color=GRAY)


def footer(slide, idx, total=19):
    textbox(slide, 0.75, 7.06, 7.0, 0.25, "FuzzyAP  ·  fuzzy logic for automated insulin delivery",
            size=9, color=LGRAY)
    textbox(slide, 11.0, 7.06, 1.6, 0.25, f"{idx} / {total}", size=9, color=LGRAY,
            align=PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, fill=LIGHT, border=BORDER, radius=True, line_w=0.75):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = border
    shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    if radius:
        shape.adjustments[0] = 0.06
    shape.text_frame.text = ""
    return shape


def accent_bar(slide, x, y, h, color=TEAL, w=0.06):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                 Inches(w), Inches(h))
    bar.fill.solid(); bar.fill.fore_color.rgb = color
    bar.line.fill.background(); bar.shadow.inherit = False
    return bar


def picture(slide, name, x, y, w=None, h=None):
    path = FIG / name
    if w is not None and h is None:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))
    if h is not None and w is None:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(h))
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


def bullets(slide, x, y, w, h, items, size=14.5, color=INK, gap=8, bullet_color=TEAL,
            line_spacing=1.12):
    """items: list of str or (bold_lead, rest)."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(gap)
        r = p.add_run(); r.text = "▪  "
        r.font.name = FONT; r.font.size = Pt(size); r.font.color.rgb = bullet_color
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run(); r1.text = lead
            r1.font.name = FONT; r1.font.size = Pt(size); r1.font.bold = True
            r1.font.color.rgb = color
            r2 = p.add_run(); r2.text = rest
            r2.font.name = FONT; r2.font.size = Pt(size); r2.font.color.rgb = color
        else:
            r1 = p.add_run(); r1.text = item
            r1.font.name = FONT; r1.font.size = Pt(size); r1.font.color.rgb = color
    return box


def set_cell(cell, text, size=10.5, bold=False, color=INK, fill=None,
             align=PP_ALIGN.CENTER, font=FONT, anchor=MSO_ANCHOR.MIDDLE):
    cell.text = ""
    cell.vertical_anchor = anchor
    cell.margin_left = Inches(0.06); cell.margin_right = Inches(0.06)
    cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    f = run.font
    f.name = font; f.size = Pt(size); f.bold = bold; f.color.rgb = color
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill if fill is not None else WHITE


def box_shape(slide, x, y, w, h, text, fill=WHITE, line=TEAL, size=11.5,
              color=INK, bold=True, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    s.line.color.rgb = line; s.line.width = Pt(1.1)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05); tf.margin_right = Inches(0.05)
    tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color
    return s


def arrow(slide, x1, y1, x2, y2, color=TEAL, width=1.5, dashed=False, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                   Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if dashed:
        from pptx.enum.dml import MSO_LINE_DASH_STYLE
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if head:
        ln = c.line._get_or_add_ln()
        from pptx.oxml.ns import qn
        tail = ln.makeelement(qn("a:tailEnd"),
                              {"type": "triangle", "w": "med", "len": "med"})
        ln.append(tail)
    return c


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------- figures --- #
nominal = json.loads((ROOT / "results" / "nominal.json").read_text())
cohort = json.loads((ROOT / "results" / "cohort.json").read_text())
validation = json.loads((ROOT / "results" / "validation.json").read_text())
