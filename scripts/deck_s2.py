"""Slides 10-19 for the FuzzyAP report deck."""
from deck_base import *  # noqa: F401,F403
import deck_base as B

# ====================================================================== 10 == #
s = add_slide()
header(s, "Theory & methodology", "The rule base is the controller — 25 rules, no black box")
err_terms = ["VeryLow", "Low", "Normal", "High", "VeryHigh"]
trend_terms = ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]
table_data = [
    ["Zero", "Zero", "Zero", "Zero", "Low"],
    ["Zero", "Zero", "Low", "Low", "High"],
    ["Low", "Basal", "Basal", "High", "VeryHigh"],
    ["High", "High", "VeryHigh", "VeryHigh", "VeryHigh"],
    ["High", "VeryHigh", "VeryHigh", "VeryHigh", "VeryHigh"],
]
fills = {
    "Zero": RGBColor(0xF6, 0xDD, 0xE0),
    "Low": RGBColor(0xFB, 0xE6, 0xD2),
    "Basal": RGBColor(0xE3, 0xF2, 0xF1),
    "High": RGBColor(0xDC, 0xE9, 0xF5),
    "VeryHigh": RGBColor(0xC2, 0xD5, 0xEA),
}
shape = s.shapes.add_table(6, 6, Inches(0.75), Inches(2.05), Inches(6.75), Inches(3.55))
tb = shape.table
tb.columns[0].width = Inches(1.32)
for j in range(1, 6):
    tb.columns[j].width = Inches(1.085)
set_cell(tb.cell(0, 0), "error  ↓   /   trend  →", size=8.2, bold=True, color=WHITE, fill=TEAL)
for j, t in enumerate(trend_terms, start=1):
    set_cell(tb.cell(0, j), t, size=8.6, bold=True, color=WHITE, fill=TEAL)
for i, e in enumerate(err_terms, start=1):
    set_cell(tb.cell(i, 0), e, size=8.6, bold=True, color=WHITE, fill=TEAL,
             align=PP_ALIGN.LEFT)
    for j, value in enumerate(table_data[i - 1], start=1):
        set_cell(tb.cell(i, j), value, size=8.6, bold=(value in ("VeryHigh",)),
                 fill=fills[value], color=INK)
    tb.rows[i].height = Inches(0.58)
tb.rows[0].height = Inches(0.42)

textbox(s, 0.75, 5.72, 6.75, 0.9,
        "Rows: glucose-error terms.   Columns: trend terms.   Cells: the insulin-rate term "
        "the rule fires.   One rule reads: IF error is High AND trend is RisingFast THEN "
        "rate is VeryHigh.",
        size=9.5, color=GRAY, line_spacing=1.2)

card(s, 7.85, 2.05, 4.73, 2.95, fill=LIGHT)
textbox(s, 8.1, 2.18, 4.2, 0.3, "WORKED EXAMPLE — 130 mg/dL, +0.4 mg/dL/min", size=9.2,
        bold=True, color=TEAL)
richbox(s, 8.1, 2.5, 4.25, 2.4, [
    [("①  fuzzify", {"bold": True, "size": 10.5, "color": TEAL})],
    [("error +20 → μ(Normal)=0.33, μ(High)=0.50", {"size": 10, "color": INK})],
    [("trend +0.4 → μ(Rising)=0.80", {"size": 10, "color": INK})],
    [("②  two rules fire", {"bold": True, "size": 10.5, "color": TEAL})],
    [("Normal ∧ Rising → High,  α = 0.33", {"size": 10, "color": INK})],
    [("High ∧ Rising → VeryHigh,  α = 0.50", {"size": 10, "color": INK})],
    [("③  aggregate, centroid → 4.46 U/h", {"bold": True, "size": 10.5, "color": TEAL})],
], line_spacing=1.42)

textbox(s, 8.1, 5.2, 4.3, 0.95,
        "α = min(μ of both antecedents);  implication = min(α, output set);  aggregation = "
        "max over rules;  defuzzification = centroid.",
        size=9.3, color=GRAY, line_spacing=1.2)
notes(s, "This is the core technical slide. Walk one cell: High row, RisingFast column → "
         "VeryHigh. Then the worked example: two rules, two alphas, one centroid. If the "
         "panel remembers one thing, it should be that the output is a weighted compromise, "
         "not a lookup-table entry.")

# ====================================================================== 11 == #
s = add_slide()
header(s, "Theory & methodology", "Inference, step by step — fuzzify, evaluate, aggregate")
picture(s, "fig_inference.png", 0.6, 1.7, w=12.1)
for i, (title, body) in enumerate([
        ("Fuzzification", "one crisp value → two membership degrees"),
        ("Rule evaluation", "α = min of antecedents; support clipped at α"),
        ("Aggregation", "max over rules → centroid = 4.46 U/h")]):
    x = 0.75 + i * 3.98
    card(s, x, 5.85, 3.75, 0.86, fill=WHITE)
    textbox(s, x + 0.2, 5.95, 3.3, 0.3, title, size=10.5, bold=True, color=TEAL)
    textbox(s, x + 0.2, 6.25, 3.4, 0.4, body, size=9.2, color=GRAY)
notes(s, "Point at the dip in the third panel: two different output sets are aggregated with "
         "max, and the centroid lands between them. That dip is the fuzzy system reasoning, "
         "not a bug.")

# ====================================================================== 12 == #
s = add_slide()
header(s, "Theory & validation", "The control surface — and a cross-check against scikit-fuzzy")
picture(s, "fig_surface.png", 0.7, 1.72, w=7.0)

card(s, 8.1, 1.8, 4.45, 2.55, fill=LIGHT)
textbox(s, 8.35, 1.94, 3.9, 0.3, "DEFUZZIFICATION CHOICE", size=9.5, bold=True, color=TEAL)
textbox(s, 8.35, 2.26, 1.9, 0.3, "method", size=9, bold=True, color=GRAY)
textbox(s, 10.35, 2.26, 1.85, 0.3, "output (U/h)", size=9, bold=True, color=GRAY,
        align=PP_ALIGN.RIGHT)
for i, (m, v) in enumerate([("centroid", "4.46"), ("bisector", "4.61"), ("MOM", "5.20"),
                            ("SOM", "4.40"), ("LOM", "6.00")]):
    y = 2.58 + i * 0.28
    textbox(s, 8.35, y, 2.0, 0.26, m, size=10, color=INK, bold=(m == "centroid"))
    textbox(s, 10.35, y, 1.85, 0.26, v, size=10, color=TEAL if m == "centroid" else GRAY,
            bold=(m == "centroid"), align=PP_ALIGN.RIGHT)
textbox(s, 8.35, 4.02, 4.0, 0.3, "same aggregated set; centroid is the middle choice",
        size=8.6, color=GRAY, italic=True)

card(s, 8.1, 4.5, 4.45, 1.12, fill=RGBColor(0xE3, 0xF2, 0xF1), border=MINT)
textbox(s, 8.35, 4.62, 3.9, 0.3, "ENGINE CROSS-CHECK", size=9.5, bold=True, color=TEAL)
textbox(s, 8.35, 4.9, 3.95, 0.65,
        "Tutorial fan example reproduced to 3.3 × 10⁻⁵ % against scikit-fuzzy "
        "(9.2857 % at 8 °C).", size=10, color=INK, line_spacing=1.15)

textbox(s, 0.75, 5.95, 7.0, 0.85,
        "The surface is monotone in both inputs and saturates at 6 U/h — a design property, "
        "not an artefact: it is what lets the supervisor be the only element that can go "
        "beyond the fuzzy envelope.",
        size=10.3, color=GRAY, line_spacing=1.2)
notes(s, "Two minutes of theory then evidence. The surface shows the rule base is monotone. "
         "The defuzzification table answers the tutorial's Task 3. The cross-check number is "
         "the credibility line: our engine matches the reference library to 1e-5.")

# ====================================================================== 13 == #
s = add_slide()
header(s, "Theory & methodology", "Testing plan: a virtual patient, a nominal day, a cohort")
card(s, 0.75, 1.8, 3.85, 2.45, fill=LIGHT)
textbox(s, 1.0, 1.94, 3.3, 0.3, "VIRTUAL PATIENT", size=9.5, bold=True, color=TEAL)
richbox(s, 1.0, 2.26, 3.45, 1.5, [
    [("dG/dt = EGP(I) − X·G − renal + Ra(t)", {"size": 9.3, "color": INK})],
    [("dX/dt = p₂·(X_ss(I) − X)", {"size": 9.3, "color": INK})],
    [("insulin: two subcutaneous sites", {"size": 9.3, "color": INK})],
    [("meal: two-compartment gut", {"size": 9.3, "color": INK})],
], line_spacing=1.65)
textbox(s, 1.0, 3.68, 3.4, 0.5,
        "70 kg · 0.16 L/kg glucose space · CGM lag 8 min · noise 1.5 mg/dL",
        size=8.8, color=GRAY, line_spacing=1.1)

card(s, 4.85, 1.8, 3.85, 2.45, fill=LIGHT)
textbox(s, 5.1, 1.94, 3.3, 0.3, "STUDY DESIGN", size=9.5, bold=True, color=TEAL)
bullets(s, 5.1, 2.26, 3.4, 1.9, [
    ("Nominal: ", "3 days, 3 seeds, meals 45 / 70 / 75 g, never announced."),
    ("Cohort: ", "5 subjects, sensitivity 0.6×–1.6×, basal calibrated per subject."),
    ("Arms: ", "fixed basal, basal-bolus, PID, FuzzyAP."),
    ("Frozen settings: ", "tuned once on the nominal subject."),
], size=9.6, gap=6)

card(s, 8.95, 1.8, 3.63, 2.45, fill=LIGHT)
textbox(s, 9.2, 1.94, 3.2, 0.3, "METRICS", size=9.5, bold=True, color=TEAL)
for i, (a, b) in enumerate([("TIR", "70–180 mg/dL"), ("TBR", "< 70 and < 54 mg/dL"),
                            ("TAR", "> 180 and > 250 mg/dL"), ("mean · CV", "glycaemic variability"),
                            ("TDI", "total daily insulin, U")]):
    y = 2.3 + i * 0.36
    textbox(s, 9.2, y, 0.9, 0.3, a, size=9.8, bold=True, color=INK)
    textbox(s, 10.15, y, 2.35, 0.3, b, size=9.2, color=GRAY)

# scenario timeline strip
card(s, 0.75, 4.45, 11.83, 0.9, fill=WHITE)
textbox(s, 1.0, 4.57, 2.6, 0.3, "ONE SIMULATED DAY", size=9.2, bold=True, color=TEAL)
tl_x0, tl_x1 = 4.05, 11.3
line_tl = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(tl_x0), Inches(4.86),
                             Inches(tl_x1 - tl_x0), Inches(0.025))
line_tl.fill.solid(); line_tl.fill.fore_color.rgb = BORDER
line_tl.line.fill.background(); line_tl.shadow.inherit = False
for label, hour, grams in [("07:30 · 45 g", 7.5, 45), ("13:00 · 70 g", 13.0, 70),
                           ("19:00 · 75 g", 19.0, 75)]:
    x = tl_x0 + (hour / 24.0) * (tl_x1 - tl_x0)
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - 0.07), Inches(4.79),
                             Inches(0.14), Inches(0.14))
    dot.fill.solid(); dot.fill.fore_color.rgb = AMBER
    dot.line.fill.background(); dot.shadow.inherit = False
    textbox(s, x - 0.65, 4.5, 1.3, 0.26, label, size=8.6, color=GRAY, align=PP_ALIGN.CENTER)


card(s, 0.75, 5.55, 11.83, 1.0, fill=CREAM, border=RGBColor(0xE8, 0xD9, 0xC2))
textbox(s, 1.0, 5.66, 1.8, 0.3, "FAIRNESS RULES", size=9.5, bold=True, color=AMBER)
textbox(s, 1.0, 5.94, 11.3, 0.55,
        "Same CGM sampling and noise for every arm  ·  no meal announcement to any "
        "controller  ·  identical scenarios and seeds  ·  no per-patient re-tuning  ·  "
        "metrics after a 12-hour burn-in.",
        size=10.3, color=INK)
notes(s, "The methodology slide is where the marks for rigour are earned. Stress 'no meal "
         "announcement' — that is what makes the comparison hard and honest — and 'settings "
         "frozen', which turns the cohort into a robustness experiment.")

# ====================================================================== 14 == #
s = add_slide()
header(s, "Results & performance", "One day of unannounced meals")
picture(s, "fig_day.png", 1.45, 1.6, w=10.4)
for i, (a, b, color) in enumerate([
        ("FuzzyAP keeps 70 % of the day in range", "and never dips below 70 mg/dL", TEAL),
        ("Basal-bolus buys range with hypos", "8 % of the day below 70 mg/dL", AMBER),
        ("Open loop never recovers", "64 % of the day above 180 mg/dL", LGRAY)]):
    x = 0.75 + i * 3.98
    accent_bar(s, x, 6.28, 0.5, color, w=0.05)
    textbox(s, x + 0.17, 6.26, 3.65, 0.3, a, size=10, bold=True, color=INK)
    textbox(s, x + 0.17, 6.56, 3.65, 0.3, b, size=9.3, color=GRAY)
notes(s, "Tell the day as a story: breakfast, lunch, dinner, all unannounced. FuzzyAP and "
         "PID both fight the same delayed insulin action, but FuzzyAP lands back in range "
         "with a softer hand; basal-bolus cuts the peaks by risking the lows; open loop never "
         "comes back down.")

# ====================================================================== 15 == #
s = add_slide()
header(s, "Results & performance", "Three days, three seeds — and the numbers behind the shape")
picture(s, "fig_metrics.png", 0.55, 1.85, w=6.75)

rows = [
    ("Fixed basal", "36.4", "0.0", "63.6", "203", "24.0", LGRAY),
    ("Basal-bolus", "78.6", "8.0", "13.5", "116", "44.8", AMBER),
    ("PID", "67.3", "0.0", "32.7", "156", "55.4", PURPLE),
    ("FuzzyAP", "70.4", "0.0", "29.6", "147", "69.0", TEAL),
]
shape = s.shapes.add_table(5, 6, Inches(7.55), Inches(1.85), Inches(5.0), Inches(2.55))
tb2 = shape.table
widths = [1.42, 0.72, 0.72, 0.72, 0.62, 0.66]
for j, w in enumerate(widths):
    tb2.columns[j].width = Inches(w)
heads = ["controller", "TIR", "TBR", "TAR", "mean", "TDI"]
for j, h in enumerate(heads):
    set_cell(tb2.cell(0, j), h, size=9, bold=True, color=WHITE, fill=TEAL,
             align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
for i, (name, tir, tbr, tar, mean, tdi, color) in enumerate(rows, start=1):
    fill = WHITE if i % 2 else RGBColor(0xF6, 0xFA, 0xFA)
    if name == "FuzzyAP":
        fill = RGBColor(0xE3, 0xF2, 0xF1)
    set_cell(tb2.cell(i, 0), name, size=9.2, bold=(name == "FuzzyAP"), fill=fill,
             align=PP_ALIGN.LEFT)
    for j, v in enumerate([tir, tbr, tar, mean, tdi], start=1):
        set_cell(tb2.cell(i, j), v, size=9.2, bold=(name == "FuzzyAP"), fill=fill)
    tb2.rows[i].height = Inches(0.42)
tb2.rows[0].height = Inches(0.36)

textbox(s, 7.55, 4.55, 5.0, 0.3,
        "TIR/TBR/TAR in % of time (targets 70 and 180 mg/dL); mean in mg/dL; TDI in U/day.",
        size=8.6, color=GRAY)

card(s, 0.75, 4.75, 6.65, 1.45, fill=LIGHT)
textbox(s, 1.0, 4.86, 6.2, 0.3, "READING THE FIGURE", size=9.5, bold=True, color=TEAL)
bullets(s, 1.0, 5.16, 6.2, 1.0, [
    ("+34 points of time in range ", "over open loop (36.4 → 70.4 %)."),
    ("Zero hypoglycaemia ", "— the controller never goes below 70 mg/dL."),
    ("Beats PID by 3 points ", "but spends more insulin (69 vs 55 U/day)."),
], size=9.8, gap=3)

card(s, 7.55, 4.55, 5.03, 1.65, fill=CREAM, border=RGBColor(0xE8, 0xD9, 0xC2))
textbox(s, 7.8, 4.68, 4.6, 0.3, "THE HONEST TRADE-OFF", size=9.5, bold=True, color=AMBER)
textbox(s, 7.8, 4.98, 4.55, 1.1,
        "Basal-bolus reaches 78.6 % TIR only because carbohydrate counting is perfect. "
        "FuzzyAP reaches 70.4 % with no input from the user at all — and no lows.",
        size=9.8, color=INK, line_spacing=1.2)
notes(s, "Read the table left to right: TIR up, TBR zero, mean down. Then be scrupulous about "
         "the trade-off: a perfectly carb-counted basal-bolus still wins on TIR in the "
         "nominal case — but it is not automation, and it costs 8 % of the day in "
         "hypoglycaemia.")
