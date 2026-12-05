"""Slides for the CityU version of the FuzzyAP report."""
from cityu_base import *  # noqa: F401,F403
import cityu_base as B

# ---- adjust section page ranges for this slide order ---------------------- #
SECTIONS[:] = [
    ("Background & existing problem", "4-5"),
    ("Literature survey", "7"),
    ("Idea of solution & system design", "9-11"),
    ("Theory & methodology", "13-17"),
    ("Results & performance", "19-21"),
    ("Conclusion, impact & demo links", "23-25"),
]


# ---------------------------------------------------------------- structure -- #
def content_slide(section: int, title: str, note: str = ""):
    dest = dup(DONORS[3])
    for sh in list(dest.shapes):
        top = sh.top / 914400
        w = sh.width / 914400
        st = sh.shape_type
        keep = (
            (abs(top) < 0.01 and w > 13.0)                              # magenta bar
            or (st == MSO_SHAPE_TYPE.PICTURE and top < 0.2 and w < 2)   # logo
            or (st == MSO_SHAPE_TYPE.LINE and 1.4 < top < 1.7)          # rule
            or (0.9 < top < 1.3 and sh.has_text_frame)                  # title
            or (top > 6.8)                                              # page number
        )
        if not keep:
            sh._element.getparent().remove(sh._element)

    title_sh = [s0 for s0 in dest.shapes
                if s0.has_text_frame and 0.9 < s0.top / 914400 < 1.3][0]
    set_lines(title_sh.text_frame, [title], size=24, bold=True)

    x0, tw = 2.30, (13.33 - 2.30) / 6.0
    rect(dest, x0 + section * tw, 0, tw, 0.73, fill=ORANGE)
    for i, label in enumerate(TAB_LABELS):
        text(dest, x0 + i * tw + 0.04, 0.11, tw - 0.08, 0.52, label, size=10.5,
             bold=True, color=WHITE, align=PP_ALIGN.CENTER, line_spacing=1.0)
    if note:
        notes(dest, note)
    return dest


def divider(n: int, title: str):
    dest = dup(DONORS[2])
    for sh in dest.shapes:
        if not sh.has_text_frame:
            continue
        t = shape_text(sh)
        if t == "01":
            set_lines(sh.text_frame, [f"{n:02d}"], size=36, bold=True)
        elif len(t) > 8:
            set_lines(sh.text_frame, [title], size=34, bold=True)
    return dest


# =============================================================== 1. cover === #
s = dup(DONORS[0])
for sh in s.shapes:
    t = shape_text(sh)
    if t.startswith("Click to input"):
        set_lines(sh.text_frame,
                  ["FuzzyAP: fuzzy logic for",
                   "automated insulin delivery"],
                  size=34, bold=True, color=WHITE, space_after=6)
    elif t.startswith("Respondent"):
        set_lines(sh.text_frame, ["Presenter: <your name>"], size=14, bold=True)
    elif t.startswith("Instructor"):
        set_lines(sh.text_frame, ["Course: <code> / Group <n>"], size=14, bold=True)
    elif t.startswith("Major"):
        set_lines(sh.text_frame, ["Major: Biomedical Engineering"], size=14, bold=True)
    elif t.startswith("Research"):
        set_lines(sh.text_frame, ["Algorithm: Fuzzy logic"], size=14, bold=True)
notes(s, "Cover. Say the algorithm choice out loud: fuzzy logic from the five tutorials. "
         "Fill in your name, course code and group before submitting.")

# ============================================================ 2. contents === #
s = dup(DONORS[1])
items = [sh for sh in s.shapes if sh.has_text_frame
         and shape_text(sh)[:2] in ("1.", "2.", "3.", "4.")]
template = items[0]
for extra in items[1:]:
    extra._element.getparent().remove(extra._element)
y0 = 2.24
for i, (name, pages) in enumerate(SECTIONS):
    if i == 0:
        sh = template
    else:
        el = copy.deepcopy(template._element)
        s.shapes._spTree.append(el)
        sh = s.shapes[len(s.shapes) - 1]
    sh.left, sh.top = Inches(1.99), Inches(y0 + i * 0.78)
    sh.width, sh.height = Inches(9.3), Inches(0.57)
    set_lines(sh.text_frame, [f"{i + 1}. {name}"], size=25, bold=True)
    text(s, 11.4, y0 + i * 0.78 + 0.12, 1.2, 0.3, pages, size=11, color=GRAY,
         align=PP_ALIGN.RIGHT)
notes(s, "Agenda: six sections, matching the six required headings of the brief. "
         "Sections 3 and 4 carry the technical marks.")

# ========================================================= 3. divider 01 === #
s = divider(1, "Background & existing problem")
notes(s, "Section 1: why automated insulin delivery is still an open control problem.")

# ========================================================= 4. background === #
s = content_slide(0, "Type 1 diabetes is a control problem that never sleeps",
                  "Frame the medical problem as an engineering one: a plant with delay, "
                  "noise, disturbances and one hard constraint - never go low.")
kpis = [("8.4 M", "people with type 1 diabetes, 2021", MAGENTA),
        ("17.4 M", "projected by 2040, a doubling", ORANGE),
        (">70 %", "time-in-range target, 2019 consensus", MAGENTA)]
for i, (value, label, color) in enumerate(kpis):
    x = 0.7 + i * 4.02
    card(s, x, 1.82, 3.82, 1.05)
    text(s, x + 0.22, 1.92, 3.3, 0.45, value, size=24, bold=True, color=color)
    text(s, x + 0.22, 2.38, 3.4, 0.4, label, size=9.5, color=GRAY, line_spacing=1.0)

text(s, 0.72, 3.08, 6.1, 0.3, "WHAT THE PATIENT ACTUALLY DOES", size=9.5, bold=True,
     color=MAGENTA)
bullets(s, 0.75, 3.4, 6.1, 2.6, [
    ("No insulin of their own. ", "Survival depends on external insulin, 24/7."),
    ("4-10 decisions a day. ", "Count carbs, dose, wait two hours, correct."),
    ("Same dose, different result. ", "Meals, sport, stress, sleep and illness move sensitivity."),
    ("The daily cost is fear. ", "Over-correction to avoid hypos keeps glucose high."),
], size=11.5, gap=9)

card(s, 7.0, 3.02, 5.65, 3.25, fill=LIGHT, line=BORDER)
text(s, 7.28, 3.15, 5.1, 0.3, "THE MANUAL CONTROL LOOP", size=9.5, bold=True, color=ORANGE)
steps = [("Read CGM", "every 5 min"), ("Guess carbs", "+/-30 % error"), ("Bolus", "fixed ratio"),
         ("Wait 2 h", "no feedback"), ("Correct", "and repeat")]
for i, (a, b) in enumerate(steps):
    y = 3.55 + i * 0.5
    text(s, 7.28, y, 1.9, 0.3, a, size=11.5, bold=True, color=INK)
    text(s, 9.15, y, 1.6, 0.3, b, size=10, color=GRAY)
text(s, 10.9, 3.55, 1.5, 2.4, "no model\nno adaptivity\nno night safety net", size=9,
     color=ORANGE, line_spacing=1.25)
text(s, 0.72, 6.32, 6.1, 0.34,
     "Opportunity: a controller that reads the CGM the way a clinician does - and never "
     "asks the patient to count carbohydrate.", size=9, color=GRAY, italic=True,
     line_spacing=1.1)

# ============================================================= 5. problem === #
s = content_slide(0, "Three gaps in today's automation",
                  "State the gaps as design requirements, then read the research question "
                  "verbatim - it is the contract for the rest of the deck.")
gaps = [
    ("G1", "Open loop is blind", "Fixed basal and fixed carb ratios cannot see the glucose "
     "they produce. The same patient needs different insulin on a sick day, after sport, or "
     "after a late dinner.", ORANGE, "on a sick day, the programme over-doses."),
    ("G2", "Model-based control is brittle", "PID and MPC assume a plant model and hand-tuned "
     "gains. When insulin sensitivity changes by +/-60 %, fixed gains under-correct or drive "
     "the patient low.", MAGENTA, "re-tuning is manual, slow and rarely done."),
    ("G3", "Meal announcements are a burden", "Commercial hybrid closed loops need the user to "
     "count carbohydrate and announce meals. Unannounced meals are the main source of "
     "post-meal hyperglycaemia.", GRAY, "peaks arrive before the insulin does."),
]
for i, (tag, title, body, color, cons) in enumerate(gaps):
    x = 0.7 + i * 4.02
    card(s, x, 1.82, 3.82, 2.5, accent=color)
    text(s, x + 0.22, 1.98, 0.6, 0.3, tag, size=12, bold=True, color=color)
    text(s, x + 0.22, 2.3, 3.4, 0.6, title, size=13, bold=True, color=INK)
    text(s, x + 0.22, 2.92, 3.4, 1.0, body, size=10, color=GRAY, line_spacing=1.12)
    text(s, x + 0.22, 3.86, 3.4, 0.3, cons, size=9, color=color, italic=True)

card(s, 0.7, 4.5, 11.93, 1.3, fill=LIGHT, line=BORDER, accent=MAGENTA)
text(s, 1.0, 4.62, 1.6, 0.3, "RESEARCH QUESTION", size=9, bold=True, color=MAGENTA)
text(s, 1.0, 4.9, 11.3, 0.8,
     "Can a compact, fully transparent Mamdani controller - seeing only CGM level and trend "
     "- hold more time in range than PID and open-loop therapy, never cause hypoglycaemia, "
     "and keep working when insulin sensitivity changes, with settings fixed once?",
     size=12.5, color=INK, line_spacing=1.16)

for i, (label, color) in enumerate([("time in range >= 70 %", MAGENTA),
                                    ("time below range < 4 %", ORANGE),
                                    ("no per-patient retuning", GRAY)]):
    x = 0.85 + i * 4.0
    rect(s, x, 6.2, 0.12, 0.12, fill=color, radius=0.5)
    text(s, x + 0.2, 6.1, 3.5, 0.3, label, size=11, bold=True, color=INK)

# =========================================================== 6. divider 02 == #
s = divider(2, "Literature survey")
notes(s, "Section 2: what the field already knows, and the specific gap this project fills.")

# ========================================================== 7. literature === #
s = content_slide(1, "What the field already knows - and what is still missing",
                  "Do not read the table. Pick Mamdani (method), Brown (clinical benchmark) "
                  "and the 2025 fuzzy AP paper (closest competitor), then state the gap.")
rows = [
    ["Study", "Contribution", "Gap it leaves open", "Role"],
    ["Zadeh, 1965", "Fuzzy sets: an element can belong to a set with degree 0-1.",
     "No control application; no closed loop.", "Theory"],
    ["Mamdani & Assilian, 1975", "First linguistic fuzzy controller, steam-engine heat loop.",
     "Mechanical plant; no physiology, no safety envelope.", "Foundation"],
    ["Grant, 2007", "Proposed fuzzy logic plus insulin pump as an artificial pancreas.",
     "Concept paper; no quantitative in-silico comparison.", "BME"],
    ["Battelino et al., 2019", "International consensus on CGM metrics; TIR > 70 % target.",
     "Defines the targets, not a controller.", "Metrics"],
    ["Brown et al., 2019", "Control-IQ RCT: time in range 61 % to 71 %.",
     "Proprietary MPC; needs meal announcements and user parameters.", "Clinical"],
    ["Fuzzy AP study, 2025", "Fuzzy-logic artificial pancreas under high meal variability.",
     "Large pipeline; robustness to sensitivity not isolated.", "Recent"],
    ["**This project", "**25-rule Mamdani FIS + deterministic supervisor, reproducible.",
     "**Evaluated on 3-day nominal and 5-patient cohort.", "**Ours"],
]
table(s, rows, 0.7, 1.82, 11.93, 4.2, [2.25, 4.5, 3.95, 1.23], font=9.5,
      header_font=10, row_h=(0.34, 0.44))
card(s, 0.7, 6.12, 11.93, 0.55, fill=LIGHT, line=BORDER)
text(s, 0.95, 6.22, 11.4, 0.35,
     "Gap: fuzzy controllers are usually evaluated on glucose alone - the same rule base is "
     "rarely tested against inter-patient sensitivity with settings frozen.",
     size=10.5, color=INK)

# =========================================================== 8. divider 03 == #
s = divider(3, "Idea of solution & system design")
notes(s, "Section 3: the concept, the architecture and the safety envelope.")

# ================================================================ 9. idea === #
s = content_slide(2, "Encode the clinician, not the physiology",
                  "Say the three spoken rules out loud - it makes the 25-rule base feel "
                  "inevitable. Then point at the four novelty bullets.")
card(s, 0.7, 1.82, 7.3, 1.3, fill=LIGHT, line=BORDER, accent=MAGENTA)
text(s, 1.0, 1.95, 6.8, 1.1,
     "\u201cGlucose high and rising: more insulin.  High but falling fast: ease off.  Low and "
     "still falling: stop.\u201d  Three rules a nurse would say out loud become 25 rules a "
     "microcontroller can run every five minutes.",
     size=11.5, color=INK, line_spacing=1.22, italic=True)

pillars = [
    ("Two inputs a clinician reads", "Glucose error and rate of change - the two numbers on "
     "every CGM screen. No plant model, no patient parameters.", MAGENTA),
    ("25 transparent rules", "A 5 x 5 Mamdani rule base; every output traces back to the "
     "rules that produced it, so a clinician can audit it.", ORANGE),
    ("Supervisor outside the FIS", "Suspension, rate limits and dose caps sit outside the "
     "fuzzy block: a wrong rule cannot become an unsafe command.", GRAY),
]
for i, (title, body, color) in enumerate(pillars):
    y = 3.22 + i * 0.88
    text(s, 0.72, y, 0.4, 0.3, f"{i + 1}", size=14, bold=True, color=color)
    text(s, 1.12, y - 0.02, 2.75, 0.3, title, size=11.5, bold=True, color=INK)
    text(s, 3.95, y - 0.02, 4.0, 0.8, body, size=9.8, color=GRAY, line_spacing=1.1)

card(s, 8.3, 1.82, 4.33, 3.55, fill=WHITE, line=BORDER)
text(s, 8.55, 1.95, 3.8, 0.3, "WHAT IS NEW HERE", size=9.5, bold=True, color=MAGENTA)
bullets(s, 8.55, 2.28, 3.85, 2.9, [
    ("Engine from scratch. ", "numpy only; cross-checked against scikit-fuzzy."),
    ("Frozen-setting test. ", "One tuning session, then five virtual patients."),
    ("Explicit safety envelope. ", "Supervisor behaviour is design, not side effect."),
    ("Reproducible. ", "Notebook and fixed seeds regenerate every number."),
], size=10, gap=8)

text(s, 0.72, 5.62, 11.9, 0.3, "WHY FUZZY LOGIC AND NOT THE OTHER FOUR TUTORIALS", size=9,
     bold=True, color=GRAY)
algos = [("Neural networks", "data-hungry"), ("Simulated annealing", "optimiser"),
         ("Genetic algorithm", "optimiser"), ("Swarm intelligence", "optimiser"),
         ("Fuzzy logic  (chosen)", "real-time, auditable")]
for i, (name, why) in enumerate(algos):
    x = 0.7 + i * 2.42
    chosen = i == 4
    card(s, x, 5.9, 2.3, 0.72, fill=(LIGHT if chosen else WHITE),
         line=(MAGENTA if chosen else BORDER))
    text(s, x + 0.14, 5.96, 2.05, 0.28, name, size=9.5, bold=True,
         color=(MAGENTA if chosen else INK))
    text(s, x + 0.14, 6.22, 2.05, 0.28, why, size=8.5, color=GRAY)

# ======================================================== 10. architecture == #
s = content_slide(2, "Architecture - from a glucose reading to an insulin command",
                  "Walk left to right. Two design decisions matter: the supervisor sits after "
                  "the fuzzy block, and the loop runs at the CGM period.")
boxes = [
    ("CGM sensor", "5-min samples\n+ noise", MAGENTA),
    ("Signal conditioning", "EMA filter\n25-min trend", MAGENTA),
    ("Fuzzy controller", "2 inputs\n25 rules", ORANGE),
    ("Safety supervisor", "suspend / caps\nrate limit", ORANGE),
    ("Insulin pump", "0 - 6 U/h\nsub-cutaneous", MAGENTA),
]
bw, gap = 2.1, 0.33
for i, (title, sub, color) in enumerate(boxes):
    x = 0.7 + i * (bw + gap)
    card(s, x, 2.05, bw, 1.1, accent=color)
    text(s, x + 0.2, 2.18, bw - 0.3, 0.3, title, size=10.5, bold=True, color=INK)
    text(s, x + 0.2, 2.5, bw - 0.3, 0.55, sub, size=9, color=GRAY, line_spacing=1.05)
    if i < 4:
        arrow_x = x + bw + 0.04
        shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(arrow_x), Inches(2.52),
                                 Inches(0.24), Inches(0.16))
        shp.fill.solid(); shp.fill.fore_color.rgb = GRAY
        shp.line.fill.background(); shp.shadow.inherit = False

card(s, 4.4, 3.78, 8.12, 0.9, fill=LIGHT, line=BORDER, accent=ORANGE)
text(s, 4.62, 3.9, 7.6, 0.3, "VIRTUAL PATIENT", size=9, bold=True, color=ORANGE)
text(s, 4.62, 4.17, 7.5, 0.4, "Bergman minimal model + two-compartment meal absorption",
     size=9.5, color=INK)
shp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(11.3), Inches(3.22),
                         Inches(0.18), Inches(0.48))
shp.fill.solid(); shp.fill.fore_color.rgb = MAGENTA
shp.line.fill.background(); shp.shadow.inherit = False

arrow = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(1.86), Inches(4.14),
                           Inches(2.54), Inches(0.14))
arrow.fill.solid(); arrow.fill.fore_color.rgb = PINK
arrow.line.fill.background(); arrow.shadow.inherit = False
up = s.shapes.add_shape(MSO_SHAPE.UP_ARROW, Inches(1.72), Inches(3.22),
                        Inches(0.14), Inches(1.0))
up.fill.solid(); up.fill.fore_color.rgb = PINK
up.line.fill.background(); up.shadow.inherit = False
text(s, 2.1, 3.88, 2.3, 0.25, "glucose, sampled every 5 min", size=8, color=GRAY)

card(s, 0.7, 5.3, 11.93, 0.95, fill=WHITE, line=BORDER)
items = [("Control cycle", "5 min - the CGM period; one decision per sample", MAGENTA),
         ("Decision path", "fuzzify -> 25 rules -> max-aggregate -> centroid -> supervisor", ORANGE),
         ("Actuation", "rate-limited commands: the pump never steps abruptly", GRAY)]
for i, (title, body, color) in enumerate(items):
    x = 0.95 + i * 3.95
    text(s, x, 5.42, 3.6, 0.28, title, size=9.5, bold=True, color=color)
    text(s, x, 5.68, 3.6, 0.5, body, size=9.3, color=GRAY, line_spacing=1.1)

# ======================================================= 11. cycle/safety === #
s = content_slide(2, "The five-minute cycle, and the rules that keep it safe",
                  "Two messages: the cycle runs on a microcontroller, and safety is an "
                  "envelope the fuzzy block cannot cross.")
steps = [("Sense", "CGM sample every 5 min; reject stale readings."),
         ("Estimate", "EMA smooth (alpha = 0.35) and fit a 25-minute slope."),
         ("Fuzzify", "Map error and trend onto five terms each."),
         ("Infer", "25 rules (min), aggregate (max), defuzzify (centroid)."),
         ("Supervise", "Clamp, rate-limit, suspend; then command the pump.")]
for i, (title, body) in enumerate(steps):
    y = 1.95 + i * 0.92
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.72), Inches(y), Inches(0.38),
                              Inches(0.38))
    circ.fill.solid(); circ.fill.fore_color.rgb = MAGENTA if i < 4 else ORANGE
    circ.line.fill.background(); circ.shadow.inherit = False
    tf = circ.text_frame
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(i + 1)
    r.font.name = FONT; r.font.size = Pt(10); r.font.bold = True
    r.font.color.rgb = WHITE
    text(s, 1.25, y - 0.02, 1.5, 0.3, title, size=11.5, bold=True, color=INK)
    text(s, 2.72, y + 0.02, 3.3, 0.7, body, size=9.8, color=GRAY, line_spacing=1.1)

card(s, 6.4, 1.82, 6.2, 4.55, fill=LIGHT, line=BORDER)
text(s, 6.68, 1.95, 5.6, 0.3, "SAFETY SUPERVISOR - DETERMINISTIC, OUTSIDE THE FIS", size=9,
     bold=True, color=ORANGE)
safety = [("Low-glucose suspend", "glucose < 80 mg/dL -> 0 U/h"),
          ("Predictive suspend", "projected 30-min glucose < 90 -> 0 U/h"),
          ("Hard ceiling", "6 U/h - six times the programmed basal"),
          ("Rate limit", "max 1 U/h change per 5-min cycle"),
          ("Dose cap", "above-basal insulin in body < 10 U")]
for i, (name, rule) in enumerate(safety):
    y = 2.35 + i * 0.62
    rect(s, 6.72, y + 0.09, 0.1, 0.1, fill=ORANGE, radius=0.5)
    text(s, 6.92, y, 2.4, 0.3, name, size=10, bold=True, color=INK)
    text(s, 9.35, y, 3.05, 0.3, rule, size=9.5, color=GRAY)
text(s, 6.68, 5.55, 5.6, 0.5,
     "Every rule is a hard guard: it can set the rate to zero, and the fuzzy output can "
     "never overrule it.", size=9.5, color=ORANGE, italic=True, line_spacing=1.15)

# =========================================================== 12. divider 04 == #
s = divider(4, "Theory & methodology")
notes(s, "Section 4: fuzzy sets, the rule base, one inference step, and how it is tested.")

# ============================================================ 13. membership == #
s = content_slide(3, "Linguistic variables and their membership functions",
                  "Error is asymmetric on purpose: the controller must react faster to "
                  "'very high' than to 'low'. The output universe is bounded 0-6 U/h.")
picture(s, "fig_membership.png", 1.05, 1.72, w=11.2)
for i, (title, body, color) in enumerate([
        ("Asymmetric on purpose", "react faster to \u201cvery high\u201d than to \u201clow\u201d", MAGENTA),
        ("Overlapping on purpose", "two rules can share a decision instead of switching hard", ORANGE),
        ("Bounded output", "0-6 U/h: the FIS cannot exceed the safety ceiling", GRAY)]):
    x = 0.7 + i * 4.02
    card(s, x, 5.92, 3.82, 0.78, fill=WHITE, line=BORDER, accent=color)
    text(s, x + 0.2, 5.99, 3.5, 0.3, title, size=9.5, bold=True, color=INK)
    text(s, x + 0.2, 6.24, 3.5, 0.4, body, size=8.5, color=GRAY, line_spacing=1.05)

# ============================================================= 14. rule base == #
s = content_slide(3, "The rule base is the controller - 25 rules, no black box",
                  "Walk one cell: High row, RisingFast column, VeryHigh. Then the worked "
                  "example: two rules, two alphas, one centroid.")
err_terms = ["VeryLow", "Low", "Normal", "High", "VeryHigh"]
trend_terms = ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]
data = [["Zero", "Zero", "Zero", "Zero", "Low"],
        ["Zero", "Zero", "Low", "Low", "High"],
        ["Low", "Basal", "Basal", "High", "VeryHigh"],
        ["High", "High", "VeryHigh", "VeryHigh", "VeryHigh"],
        ["High", "VeryHigh", "VeryHigh", "VeryHigh", "VeryHigh"]]
shades = {"Zero": RGBColor(0xF9, 0xDC, 0xE4), "Low": RGBColor(0xFC, 0xE7, 0xD9),
          "Basal": RGBColor(0xF6, 0xF1, 0xEA), "High": RGBColor(0xF7, 0xD3, 0xDE),
          "VeryHigh": PINK}
shape = s.shapes.add_table(6, 6, Inches(0.7), Inches(2.02), Inches(6.6), Inches(3.5))
tbl = shape.table
tblPr = tbl._tbl.find(qn("a:tblPr"))
for child in list(tblPr):
    if child.tag == qn("a:tableStyleId"):
        tblPr.remove(child)
tbl.columns[0].width = Inches(1.3)
for j in range(1, 6):
    tbl.columns[j].width = Inches(1.06)
set_cell(tbl.cell(0, 0), "error / trend", size=7.5, bold=True, color=WHITE, fill=MAGENTA,
         align=PP_ALIGN.CENTER)
for j, t in enumerate(trend_terms, start=1):
    set_cell(tbl.cell(0, j), t, size=8, bold=True, color=WHITE, fill=MAGENTA,
             align=PP_ALIGN.CENTER)
for i, e in enumerate(err_terms, start=1):
    set_cell(tbl.cell(i, 0), e, size=8, bold=True, color=WHITE, fill=MAGENTA)
    for j, v in enumerate(data[i - 1], start=1):
        set_cell(tbl.cell(i, j), v, size=8, bold=(v == "VeryHigh"), fill=shades[v])
    tbl.rows[i].height = Inches(0.55)
tbl.rows[0].height = Inches(0.38)

text(s, 0.7, 5.62, 6.6, 0.8,
     "Rows: glucose-error terms.  Columns: trend terms.  Cells: the insulin-rate term the "
     "rule fires.  One rule reads: IF error is High AND trend is RisingFast THEN rate is "
     "VeryHigh.", size=9, color=GRAY, line_spacing=1.15)

card(s, 7.55, 2.02, 5.08, 3.15, fill=LIGHT, line=BORDER)
text(s, 7.78, 2.14, 4.6, 0.3, "WORKED EXAMPLE - 130 mg/dL, +0.4 mg/dL/min", size=8.8,
     bold=True, color=MAGENTA)
rich(s, 7.78, 2.45, 4.65, 2.6, [
    [("1.  fuzzify", {"bold": True, "size": 10, "color": ORANGE})],
    [("error +20 -> mu(Normal)=0.33, mu(High)=0.50", {"size": 9.5, "color": INK})],
    [("trend +0.4 -> mu(Rising)=0.80", {"size": 9.5, "color": INK})],
    [("2.  two rules fire", {"bold": True, "size": 10, "color": ORANGE})],
    [("Normal AND Rising -> High,  alpha = 0.33", {"size": 9.5, "color": INK})],
    [("High AND Rising -> VeryHigh,  alpha = 0.50", {"size": 9.5, "color": INK})],
    [("3.  aggregate, centroid -> 4.46 U/h", {"bold": True, "size": 10, "color": MAGENTA})],
], line_spacing=1.38, space_after=2)
text(s, 7.78, 5.35, 4.7, 0.8,
     "alpha = min(mu of both antecedents); implication = min(alpha, output set); "
     "aggregation = max over rules; defuzzification = centroid.", size=8.8, color=GRAY,
     line_spacing=1.12)

# ============================================================== 15. inference == #
s = content_slide(3, "Inference, step by step - fuzzify, evaluate, aggregate",
                  "Point at the dip in the third panel: two output sets aggregated with max, "
                  "and the centroid lands between them.")
picture(s, "fig_inference.png", 0.85, 1.7, w=11.6)
for i, (title, body) in enumerate([
        ("Fuzzification", "one crisp value to two membership degrees"),
        ("Rule evaluation", "alpha = min of the antecedents; support clipped at alpha"),
        ("Aggregation", "max over rules, then centroid = 4.46 U/h")]):
    x = 0.7 + i * 4.02
    card(s, x, 5.85, 3.82, 0.8, fill=WHITE, line=BORDER, accent=MAGENTA if i == 0 else ORANGE)
    text(s, x + 0.2, 5.92, 3.5, 0.28, title, size=9.5, bold=True,
         color=MAGENTA if i == 0 else ORANGE)
    text(s, x + 0.2, 6.17, 3.5, 0.35, body, size=8.6, color=GRAY)

# ==================================================== 16. surface/validation == #
s = content_slide(3, "The control surface - and a cross-check against scikit-fuzzy",
                  "The surface shows the rule base is monotone. The cross-check number is the "
                  "credibility line: our engine matches the reference library to 1e-5.")
picture(s, "fig_surface.png", 0.7, 1.75, w=6.75)
card(s, 7.75, 1.82, 4.88, 2.5, fill=LIGHT, line=BORDER)
text(s, 7.98, 1.94, 4.4, 0.3, "DEFUZZIFICATION CHOICE", size=9, bold=True, color=MAGENTA)
text(s, 7.98, 2.24, 1.9, 0.28, "method", size=8.5, bold=True, color=GRAY)
text(s, 10.2, 2.24, 2.3, 0.28, "output (U/h)", size=8.5, bold=True, color=GRAY,
     align=PP_ALIGN.RIGHT)
for i, (m, v) in enumerate([("centroid", "4.46"), ("bisector", "4.61"), ("MOM", "5.20"),
                            ("SOM", "4.40"), ("LOM", "6.00")]):
    y = 2.55 + i * 0.29
    text(s, 7.98, y, 2.0, 0.26, m, size=9.5, color=INK, bold=(m == "centroid"))
    text(s, 10.2, y, 2.3, 0.26, v, size=9.5, color=MAGENTA if m == "centroid" else GRAY,
         bold=(m == "centroid"), align=PP_ALIGN.RIGHT)
text(s, 7.98, 4.0, 4.4, 0.28, "same aggregated set; centroid is the middle choice", size=8,
     color=GRAY, italic=True)

card(s, 7.75, 4.45, 4.88, 1.1, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 7.98, 4.56, 4.4, 0.28, "ENGINE CROSS-CHECK", size=9, bold=True, color=ORANGE)
text(s, 7.98, 4.83, 4.5, 0.6,
     "Tutorial fan example reproduced to 3.3e-5 % against scikit-fuzzy (9.2857 % at 8 degC).",
     size=9.2, color=INK, line_spacing=1.1)
text(s, 0.72, 5.95, 6.8, 0.8,
     "Monotone in both inputs and saturated at 6 U/h - a design property, not an artefact: "
     "the supervisor is the only element that can go beyond the fuzzy envelope.",
     size=9.3, color=GRAY, line_spacing=1.15)

# ============================================================= 17. methodology == #
s = content_slide(3, "Testing plan: a virtual patient, a nominal day, a cohort",
                  "Stress 'no meal announcement' - it makes the comparison honest - and "
                  "'settings frozen', which turns the cohort into a robustness experiment.")
card(s, 0.7, 1.82, 3.82, 2.35, fill=WHITE, line=BORDER, accent=MAGENTA)
text(s, 0.95, 1.93, 3.4, 0.3, "VIRTUAL PATIENT", size=9, bold=True, color=MAGENTA)
rich(s, 0.95, 2.24, 3.4, 1.3, [
    [("dG/dt = EGP(I) - X G - renal + Ra(t)", {"size": 8.8, "color": INK})],
    [("dX/dt = p2 (X_ss(I) - X)", {"size": 8.8, "color": INK})],
    [("insulin: two subcutaneous sites", {"size": 8.8, "color": INK})],
    [("meal: two-compartment gut", {"size": 8.8, "color": INK})],
], line_spacing=1.55, space_after=1)
text(s, 0.95, 3.6, 3.4, 0.45,
     "70 kg / 0.16 L/kg glucose space / CGM lag 8 min / noise 1.5 mg/dL",
     size=8, color=GRAY, line_spacing=1.05)

card(s, 4.72, 1.82, 3.82, 2.35, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 4.97, 1.93, 3.4, 0.3, "STUDY DESIGN", size=9, bold=True, color=ORANGE)
bullets(s, 4.97, 2.24, 3.45, 1.8, [
    ("Nominal: ", "3 days, 3 seeds, meals 45/70/75 g, never announced."),
    ("Cohort: ", "5 subjects, sensitivity 0.6x-1.6x, basal calibrated."),
    ("Arms: ", "fixed basal, basal-bolus, PID, FuzzyAP."),
    ("Frozen: ", "each controller tuned once on the nominal subject."),
], size=8.8, gap=5)

card(s, 8.74, 1.82, 3.89, 2.35, fill=WHITE, line=BORDER, accent=GRAY)
text(s, 8.99, 1.93, 3.4, 0.3, "METRICS", size=9, bold=True, color=GRAY)
for i, (a, b) in enumerate([("TIR", "70-180 mg/dL"), ("TBR", "< 70 and < 54 mg/dL"),
                            ("TAR", "> 180 and > 250 mg/dL"), ("mean / CV", "glycaemic variability"),
                            ("TDI", "total daily insulin, U")]):
    y = 2.26 + i * 0.35
    text(s, 8.99, y, 0.9, 0.28, a, size=9, bold=True, color=INK)
    text(s, 9.9, y, 2.5, 0.28, b, size=8.6, color=GRAY)

card(s, 0.7, 4.35, 11.93, 0.85, fill=WHITE, line=BORDER)
text(s, 0.95, 4.45, 2.2, 0.28, "ONE SIMULATED DAY", size=8.5, bold=True, color=MAGENTA)
x0, x1 = 3.9, 11.2
rect(s, x0, 4.72, x1 - x0, 0.03, fill=PINK)
for label, hour in [("07:30 / 45 g", 7.5), ("13:00 / 70 g", 13.0), ("19:00 / 75 g", 19.0)]:
    x = x0 + hour / 24.0 * (x1 - x0)
    rect(s, x - 0.06, 4.66, 0.13, 0.13, fill=ORANGE, radius=0.5)
    text(s, x - 0.62, 4.38, 1.25, 0.25, label, size=8, color=GRAY, align=PP_ALIGN.CENTER)

card(s, 0.7, 5.42, 11.93, 0.98, fill=LIGHT, line=BORDER)
text(s, 0.95, 5.52, 1.9, 0.28, "FAIRNESS RULES", size=8.5, bold=True, color=ORANGE)
text(s, 0.95, 5.78, 11.3, 0.5,
     "Same CGM sampling and noise for every arm  /  no meal announcement to any controller  /  "
     "identical scenarios and seeds  /  no per-patient re-tuning  /  metrics after 12 h burn-in.",
     size=9.3, color=INK, line_spacing=1.1)

# =========================================================== 18. divider 05 == #
s = divider(5, "Results & performance")
notes(s, "Section 5: one day, three days, and five patients.")

# ================================================================= 19. day === #
s = content_slide(4, "One day of unannounced meals",
                  "Tell the day as a story: breakfast, lunch, dinner, all unannounced. "
                  "FuzzyAP lands back in range with a softer hand.")
picture(s, "fig_day.png", 1.65, 1.74, w=10.0)
for i, (a, b, color) in enumerate([
        ("FuzzyAP keeps 70 % of the day in range", "never below 70 mg/dL", MAGENTA),
        ("Basal-bolus buys range with hypos", "8 % of the day below 70 mg/dL", ORANGE),
        ("Open loop never recovers", "64 % of the day above 180 mg/dL", GRAY)]):
    x = 0.7 + i * 4.02
    card(s, x, 6.18, 3.82, 0.58, fill=WHITE, line=BORDER, accent=color)
    text(s, x + 0.18, 6.23, 3.55, 0.26, a, size=9, bold=True, color=INK)
    text(s, x + 0.18, 6.46, 3.55, 0.26, b, size=8.2, color=GRAY)

# ================================================================ 20. metrics == #
s = content_slide(4, "Three days, three seeds - the numbers behind the shape",
                  "Read the table: TIR up, TBR zero, mean down. Then be scrupulous about the "
                  "trade-off: perfectly carb-counted basal-bolus still wins on TIR.")
picture(s, "fig_metrics.png", 0.7, 1.9, w=6.35)
rows = [["controller", "TIR", "TBR", "TAR", "mean", "TDI"],
        ["Fixed basal", "36.4", "0.0", "63.6", "203", "24.0"],
        ["Basal-bolus", "78.6", "8.0", "13.5", "116", "44.8"],
        ["PID", "67.3", "0.0", "32.7", "156", "55.4"],
        ["**FuzzyAP", "**70.4", "**0.0", "**29.6", "**147", "**69.0"]]
table(s, rows, 7.35, 1.85, 5.28, 2.35, [1.55, 0.75, 0.75, 0.75, 0.7, 0.78],
      font=9.5, header_font=9, row_h=(0.33, 0.4))
text(s, 7.35, 4.3, 5.3, 0.3,
     "TIR/TBR/TAR in % of time (targets 70 and 180 mg/dL); mean mg/dL; TDI U/day.",
     size=8, color=GRAY)

card(s, 0.7, 4.78, 6.35, 1.55, fill=WHITE, line=BORDER, accent=MAGENTA)
text(s, 0.95, 4.9, 5.9, 0.28, "READING THE FIGURE", size=8.5, bold=True, color=MAGENTA)
bullets(s, 0.95, 5.2, 5.9, 1.0, [
    ("+34 points of time in range ", "over open loop (36.4 to 70.4 %)."),
    ("Zero hypoglycaemia ", "- never below 70 mg/dL."),
    ("Beats PID by 3 points ", "but spends more insulin (69 vs 55 U/day)."),
], size=9.2, gap=3)

card(s, 7.35, 4.78, 5.28, 1.55, fill=LIGHT, line=BORDER, accent=ORANGE)
text(s, 7.6, 4.9, 4.8, 0.28, "THE HONEST TRADE-OFF", size=8.5, bold=True, color=ORANGE)
text(s, 7.6, 5.2, 4.8, 1.05,
     "Basal-bolus reaches 78.6 % TIR only because carb counting is perfect. FuzzyAP reaches "
     "70.4 % with no input from the user at all - and no lows.", size=9.2, color=INK,
     line_spacing=1.15)

# ================================================================ 21. cohort == #
s = content_slide(4, "Frozen settings, five patients - which controller degrades?",
                  "When sensitivity changes 2.6-fold and nobody re-tunes, only the fuzzy "
                  "controller keeps both the highest TIR and zero time below range.")
picture(s, "fig_cohort.png", 0.9, 1.66, w=11.5)
for i, (title, body, color) in enumerate([
        ("FuzzyAP 70.0 +/- 8.5 %", "highest mean TIR, 0 % below range in every subject", MAGENTA),
        ("PID 66.1 +/- 7.8 %", "safe, but consistently below the fuzzy controller", ORANGE),
        ("Basal-bolus 67.5 +/- 10.6 %", "18 % mean time below range - up to 46 % in P5", GRAY)]):
    x = 0.7 + i * 4.02
    card(s, x, 5.75, 3.82, 0.8, fill=WHITE, line=BORDER, accent=color)
    text(s, x + 0.18, 5.82, 3.55, 0.28, title, size=9.5, bold=True, color=INK)
    text(s, x + 0.18, 6.08, 3.55, 0.4, body, size=8.2, color=GRAY, line_spacing=1.05)

# =========================================================== 22. divider 06 == #
s = divider(6, "Conclusion, impact & demo")
notes(s, "Section 6: what it proves, who it matters to, and the links to the demo.")

# ============================================================= 23. discussion == #
s = content_slide(5, "What these results do and do not prove",
                  "Say what the experiments cannot establish before the panel asks. The four "
                  "'threats' lines answer the four most likely questions.")
card(s, 0.7, 1.82, 5.85, 1.98, fill=LIGHT, line=BORDER, accent=MAGENTA)
text(s, 0.95, 1.93, 5.3, 0.28, "SUPPORTED BY THE EVIDENCE", size=9, bold=True, color=MAGENTA)
bullets(s, 0.95, 2.24, 5.35, 1.4, [
    "Model-free control is enough for the glucose loop: no plant model, no gain schedule.",
    "All five defuzzification methods land within 4.4-6.0 U/h of one another.",
    "Safety must be architectural: the supervisor kept all five patients above 70.",
], size=9.2, gap=5)

card(s, 6.78, 1.82, 5.85, 1.98, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 7.03, 1.93, 5.3, 0.28, "NOT PROVEN - AND WHY IT MATTERS", size=9, bold=True,
     color=ORANGE)
bullets(s, 7.03, 2.24, 5.4, 1.4, [
    "One virtual subject per class: spread is modelled, not measured.",
    "No exercise, illness or sensor-fault scenarios in the main table.",
    "Insulin use is high (69 U/day): real absorption may differ.",
    "No pump-fault test: the supervisor assumes the pump obeys.",
], size=9.2, gap=5)

text(s, 0.72, 4.02, 11.9, 0.28, "THREATS TO VALIDITY, DEALT WITH ONE BY ONE", size=8.5,
     bold=True, color=GRAY)
threats = [
    ("Is it just the safety layer?", "PID with the same supervisor: 67.3 % vs 70.4 % - the gain "
     "comes from the rules, not only the limiter."),
    ("Is it a lucky seed?", "3 seeds x 3 days; the spread is quoted and the ordering never reverses."),
    ("Is it one lucky patient?", "Five sensitivity levels from 0.6x to 1.6x, settings frozen."),
    ("Is the model credible?", "Anchored to 110 mg/dL on basal and a 60 g meal peak near 240 mg/dL."),
]
for i, (q, a) in enumerate(threats):
    y = 4.38 + i * 0.55
    text(s, 0.75, y, 3.3, 0.28, q, size=9.5, bold=True, color=INK)
    text(s, 4.1, y, 8.4, 0.42, a, size=9, color=GRAY, line_spacing=1.08)

# ============================================================= 24. conclusion == #
s = content_slide(5, "What the project shows - and who it could matter to",
                  "Land the four conclusion bullets, then the impact: this is what the "
                  "rubric calls core impact.")
card(s, 0.7, 1.82, 5.9, 3.15, fill=WHITE, line=BORDER, accent=MAGENTA)
text(s, 0.95, 1.93, 5.4, 0.28, "CONCLUSION", size=9, bold=True, color=MAGENTA)
bullets(s, 0.95, 2.26, 5.4, 2.0, [
    ("A 25-rule fuzzy controller ", "beat PID (70.4 % vs 67.3 % TIR) and open loop (36.4 %) "
     "on unannounced meals."),
    ("No hypoglycaemia ", "in three days of simulation and in all five virtual patients."),
    ("Survived a 2.6-fold sensitivity change ", "with settings tuned once."),
    ("Auditable. ", "Every output traces to rules a clinician can read."),
], size=9.8, gap=7)
kpis = [("70.4 %", "time in range", MAGENTA), ("0 %", "below 70 mg/dL", ORANGE),
        ("5 / 5", "patients kept safe", GRAY)]
for i, (value, label, color) in enumerate(kpis):
    x = 1.0 + i * 1.85
    text(s, x, 4.02, 1.75, 0.34, value, size=17, bold=True, color=color)
    text(s, x, 4.36, 1.75, 0.26, label, size=8, color=GRAY)

text(s, 7.0, 1.9, 5.6, 0.28, "CORE IMPACT", size=9, bold=True, color=ORANGE)
impacts = [("Clinical", "Closed-loop control without carb counting could raise time in range "
            "for the patients who struggle most with dose estimation.", MAGENTA),
           ("Safety", "An explicit, testable safety envelope is easier to certify than the "
            "opaque gains of a black-box controller.", ORANGE),
           ("Access", "Runs on a microcontroller - an affordable option for low-resource "
            "clinics.", GRAY)]
for i, (title, body, color) in enumerate(impacts):
    y = 2.24 + i * 0.92
    rect(s, 7.0, y + 0.02, 0.06, 0.72, fill=color)
    text(s, 7.18, y, 5.3, 0.28, title, size=10.5, bold=True, color=INK)
    text(s, 7.18, y + 0.27, 5.3, 0.6, body, size=8.8, color=GRAY, line_spacing=1.08)

card(s, 0.7, 5.2, 11.93, 1.0, fill=LIGHT, line=BORDER)
text(s, 0.95, 5.3, 2.0, 0.28, "NEXT STEPS", size=8.5, bold=True, color=MAGENTA)
text(s, 0.95, 5.58, 11.3, 0.5,
     "Exercise and sensor-fault scenarios  /  validated cohort model (UVA/Padova)  /  "
     "fault-injection bench  /  comparison against a model-predictive baseline.",
     size=9.3, color=INK, line_spacing=1.1)

# ================================================================== 25. links == #
s = content_slide(5, "Watch the demo, read the code",
                  "End with the two links. If the video cannot be shown live, run the demo "
                  "script for one day so the panel sees the controller working.")
links = [
    ("Demo video", "youtube.com/watch?v=<video-id>", "4-minute walkthrough: day trace, rule "
     "activation, cohort", MAGENTA),
    ("Code repository", "github.com/<username>/fuzzyap", "engine, virtual patient, study, "
     "figures", INK),
]
for i, (title, link, desc, color) in enumerate(links):
    y = 1.92 + i * 2.1
    card(s, 0.7, y, 7.5, 1.85, fill=WHITE, line=BORDER, accent=color)
    text(s, 0.95, y + 0.22, 2.4, 0.3, title, size=9.5, bold=True, color=GRAY)
    text(s, 0.95, y + 0.66, 6.9, 0.36, link, size=15, bold=True, color=color)
    text(s, 0.95, y + 1.26, 6.9, 0.3, desc, size=9.5, color=GRAY)

card(s, 8.5, 1.82, 4.13, 1.95, fill=LIGHT, line=BORDER)
text(s, 8.75, 1.93, 3.6, 0.28, "REPRODUCE IN THREE STEPS", size=9, bold=True, color=MAGENTA)
rich(s, 8.75, 2.24, 3.65, 1.4, [
    [("1.  ", {"bold": True, "size": 9, "color": ORANGE}),
     ("pip install numpy scikit-fuzzy matplotlib", {"size": 8.6, "color": INK})],
    [("2.  ", {"bold": True, "size": 9, "color": ORANGE}),
     ("python scripts/run_study.py", {"size": 8.6, "color": INK})],
    [("3.  ", {"bold": True, "size": 9, "color": ORANGE}),
     ("python scripts/make_figures.py", {"size": 8.6, "color": INK})],
    [("Fixed seeds -> identical numbers.", {"size": 8.6, "color": GRAY, "italic": True})],
], line_spacing=1.5, space_after=1)

card(s, 8.5, 4.02, 4.13, 1.6, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 8.75, 4.14, 3.6, 0.28, "BEFORE SUBMISSION", size=9, bold=True, color=ORANGE)
text(s, 8.75, 4.44, 3.65, 1.0,
     "Replace the two link placeholders and the cover names, then upload the video as "
     "unlisted on YouTube.", size=9.2, color=INK, line_spacing=1.15)

# ============================================================== 26. thank you == #
s = dup(DONORS[22])
for sh in s.shapes:
    t = shape_text(sh)
    if t.startswith("Respondent"):
        set_lines(sh.text_frame, ["Presenter: <your name>"], size=14, bold=True)
    elif t.startswith("Instructor"):
        set_lines(sh.text_frame, ["Course: <code> / Group <n>"], size=14, bold=True)
    elif t.startswith("Major"):
        set_lines(sh.text_frame, ["Major: Biomedical Engineering"], size=14, bold=True)
    elif t.startswith("Research"):
        set_lines(sh.text_frame, ["Algorithm: Fuzzy logic"], size=14, bold=True)
notes(s, "Close: one sentence on the result, one on the limitation, then invite questions.")
