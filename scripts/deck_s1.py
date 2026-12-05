"""Slide content for the FuzzyAP report deck."""
from deck_base import *  # noqa: F401,F403
import deck_base as B

TOTAL = 19

# ======================================================================= 1 == #
s = add_slide()
# background motif: three membership triangles
tri_colors = [RGBColor(0xE3, 0xF2, 0xF1), RGBColor(0xBF, 0xDF, 0xDC), TEAL]
base_y = 5.15
for i, c in enumerate(tri_colors):
    tri = s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(7.95 + i * 1.28),
                             Inches(base_y - 2.2), Inches(2.45), Inches(2.2))
    tri.fill.solid(); tri.fill.fore_color.rgb = c
    tri.line.fill.background(); tri.shadow.inherit = False
line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.0), Inches(base_y),
                          Inches(4.25), Inches(0.03))
line.fill.solid(); line.fill.fore_color.rgb = LGRAY
line.line.fill.background(); line.shadow.inherit = False
textbox(s, 8.2, 5.4, 4.3, 0.9,
        "Membership, not certainty — a glucose value is partly Low,\n"
        "partly Normal, partly High. Every rule reads all three.",
        size=10.5, color=GRAY, line_spacing=1.25)

textbox(s, 0.85, 1.55, 7.4, 0.3, "AI FOR AUTOMATION  ·  PROJECT REPORT", size=11,
        bold=True, color=TEAL)
textbox(s, 0.8, 1.95, 7.4, 1.1, "FuzzyAP", size=58, bold=True, color=INK,
        line_spacing=0.95)
textbox(s, 0.85, 3.05, 7.0, 1.3,
        "A fuzzy-logic closed-loop controller for automated insulin delivery "
        "in type 1 diabetes", size=19, color=INK, line_spacing=1.18)

rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(4.55),
                          Inches(1.5), Inches(0.05))
rule.fill.solid(); rule.fill.fore_color.rgb = TEAL
rule.line.fill.background(); rule.shadow.inherit = False

richbox(s, 0.85, 4.8, 7.2, 1.7, [
    [("Algorithm chosen from the five tutorials:  ", {"color": GRAY, "size": 12}),
     ("Fuzzy logic (Tutorial 2)", {"bold": True, "size": 12, "color": INK})],
    [("Course:  ", {"color": GRAY, "size": 12}),
     ("<course code>", {"size": 12, "color": INK}),
     ("     Group:  ", {"color": GRAY, "size": 12}), ("<group>", {"size": 12}),
     ("     Presenter:  ", {"color": GRAY, "size": 12}),
     ("<your name> · <student ID>", {"size": 12, "color": INK})],
    [("December 2026", {"color": GRAY, "size": 12})],
], line_spacing=1.5)
notes(s, "Introduce the project in 30 seconds: one problem (automated insulin delivery), "
         "one algorithm (fuzzy logic), one deliverable (a controller that beats PID and "
         "open-loop therapy without causing hypoglycaemia). Remind the panel that the deck "
         "follows the required six-section structure.")

# ======================================================================= 2 == #
s = add_slide()
header(s, "Scope", "Five algorithms, one choice — and why")
# left: algorithm shortlist
algos = [
    ("Neural networks", "Needs large labelled datasets; hard to certify", False),
    ("Simulated annealing", "An optimiser — it tunes, it does not control", False),
    ("Genetic algorithm", "An optimiser — offline, not real-time", False),
    ("Swarm intelligence", "An optimiser — no stability guarantee", False),
    ("Fuzzy logic", "Real-time, explainable, small-data, model-free", True),
]
y0 = 1.85
for i, (name, why, chosen) in enumerate(algos):
    y = y0 + i * 0.86
    if chosen:
        card(s, 0.75, y, 6.05, 0.74, fill=RGBColor(0xE3, 0xF2, 0xF1), border=MINT)
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.95), Inches(y + 0.27),
                             Inches(0.2), Inches(0.2))
    dot.fill.solid(); dot.fill.fore_color.rgb = MINT if chosen else BORDER
    dot.line.fill.background(); dot.shadow.inherit = False
    textbox(s, 1.28, y + 0.11, 2.3, 0.3, name, size=13.5, bold=True, color=INK)
    textbox(s, 1.28, y + 0.4, 5.3, 0.28, why, size=11, color=GRAY)

# right: roadmap
card(s, 7.15, 1.8, 5.45, 4.15, fill=LIGHT)
textbox(s, 7.45, 1.96, 4.9, 0.3, "REPORT ROADMAP", size=10, bold=True, color=TEAL)
road = [
    ("Background & existing problem", "3–4"),
    ("Literature survey", "5"),
    ("Idea of solution & system design", "6–8"),
    ("Theory & methodology", "9–13"),
    ("Results & performance", "14–16"),
    ("Discussion, conclusion & demo links", "17–19"),
]
for i, (label, pages) in enumerate(road):
    y = 2.36 + i * 0.56
    textbox(s, 7.45, y, 0.45, 0.3, f"{i+1:02d}", size=11, bold=True, color=MINT)
    textbox(s, 7.95, y, 3.6, 0.3, label, size=12, color=INK)
    textbox(s, 11.55, y, 0.8, 0.3, pages, size=11, color=GRAY, align=PP_ALIGN.RIGHT)

textbox(s, 7.45, 5.55, 4.9, 0.3, "Slides 9–13 carry the technical element of the rubric.",
        size=10.5, color=GRAY, italic=True)
notes(s, "Explain the selection logic in one breath: three of the five tutorials are "
         "optimisers, one needs data we do not have, fuzzy logic is the only one that "
         "maps naturally onto a real-time physiological control loop. Then show the "
         "roadmap so the panel knows where each marking criterion is covered.")

# ======================================================================= 3 == #
s = add_slide()
header(s, "Background", "Type 1 diabetes is a control problem that never sleeps")
kpis = [("8.4 M", "people living with type 1 diabetes in 2021", TEAL),
        ("17.4 M", "projected by 2040 — a doubling", AMBER),
        (">70 %", "time in range target set by the 2019 international consensus", MINT)]
for i, (value, label, color) in enumerate(kpis):
    x = 0.75 + i * 3.98
    card(s, x, 1.82, 3.8, 1.12, fill=WHITE)
    accent_bar(s, x, 1.82, 1.12, color, w=0.07)
    textbox(s, x + 0.22, 1.92, 3.4, 0.45, value, size=25, bold=True, color=color)
    textbox(s, x + 0.22, 2.42, 3.45, 0.45, label, size=10, color=GRAY, line_spacing=1.05)

textbox(s, 0.75, 3.22, 6.4, 0.3, "WHAT THE PATIENT ACTUALLY DOES", size=10, bold=True, color=TEAL)
bullets(s, 0.78, 3.58, 6.1, 2.6, [
    ("No insulin of their own. ", "Survival depends on external insulin, 24/7."),
    ("4–10 decisions a day. ", "Count carbs, dose, wait two hours, correct."),
    ("Same dose, different result. ", "Meals, sport, stress, sleep and illness move sensitivity."),
    ("The daily cost is fear. ", "Over-correction to avoid hypos keeps glucose high."),
], size=12.5, gap=10)

card(s, 7.15, 3.15, 5.45, 3.35, fill=CREAM, border=RGBColor(0xE8, 0xD9, 0xC2))
textbox(s, 7.45, 3.3, 4.9, 0.3, "THE MANUAL CONTROL LOOP", size=10, bold=True, color=AMBER)
steps = [("Read CGM", "every 5 min"), ("Guess carbs", "±30 % error"), ("Bolus", "fixed ratio"),
         ("Wait 2 h", "no feedback"), ("Correct", "and repeat")]
for i, (a, b) in enumerate(steps):
    y = 3.72 + i * 0.52
    textbox(s, 7.45, y, 1.9, 0.3, a, size=12, bold=True, color=INK)
    textbox(s, 9.35, y, 1.6, 0.3, b, size=10.5, color=GRAY)

textbox(s, 10.95, 3.72, 1.45, 2.2, "no model\nno adaptivity\nno safety net at night",
        size=9.5, color=AMBER, line_spacing=1.3)
notes(s, "Frame the medical problem as an engineering problem: a plant with delay, noise, "
         "disturbances and a hard constraint (never go low). Quote the two numbers that "
         "matter: 8.4 million people, and the >70 % time-in-range target.")

# ======================================================================= 4 == #
s = add_slide()
header(s, "Problem statement", "Three gaps in today's automation")
gaps = [
    ("G1", "Open loop is blind", "Fixed basal and fixed carb ratios cannot see the glucose "
     "they produce. The same patient needs different insulin on a sick day, after sport, or "
     "after a late dinner.", AMBER, "→ on a sick day, the programme over-doses."),
    ("G2", "Model-based controllers are brittle", "PID and MPC assume a plant model and "
     "hand-tuned gains. When insulin sensitivity changes by ±60 %, fixed gains either "
     "under-correct or drive the patient low.", PURPLE, "→ re-tuning is manual, slow and rare."),
    ("G3", "Meal announcements are a burden", "Commercial hybrid closed loops need the user "
     "to count carbohydrates and announce meals. Unannounced meals are the main source of "
     "post-meal hyperglycaemia.", TEAL, "→ peaks arrive before the insulin does."),
]
for i, (tag, title, body, color, consequence) in enumerate(gaps):
    x = 0.75 + i * 3.98
    card(s, x, 1.82, 3.8, 2.55, fill=WHITE)
    accent_bar(s, x, 1.82, 0.5, color)
    textbox(s, x + 0.22, 2.0, 0.6, 0.3, tag, size=13, bold=True, color=color)
    textbox(s, x + 0.22, 2.32, 3.35, 0.6, title, size=14, bold=True, color=INK,
            line_spacing=1.05)
    textbox(s, x + 0.22, 2.95, 3.4, 1.0, body, size=10.5, color=GRAY, line_spacing=1.18)
    textbox(s, x + 0.22, 3.95, 3.4, 0.3, consequence, size=9.5, color=color, italic=True)

card(s, 0.75, 4.6, 11.83, 1.28, fill=RGBColor(0xE3, 0xF2, 0xF1), border=MINT)
accent_bar(s, 0.75, 4.6, 1.28, TEAL, w=0.08)
textbox(s, 1.05, 4.72, 1.4, 0.3, "RESEARCH QUESTION", size=9.5, bold=True, color=TEAL)
textbox(s, 1.05, 5.0, 11.2, 0.8,
        "Can a compact, fully transparent Mamdani controller — seeing only CGM level and "
        "trend — hold more time in range than PID and open-loop therapy, never cause "
        "hypoglycaemia, and keep working when insulin sensitivity changes, with settings "
        "fixed once on a single nominal patient?",
        size=13.5, color=INK, line_spacing=1.2)

crit = [("time in range ≥ 70 %", TEAL), ("time below range < 4 %", RED),
        ("no per-patient retuning", PURPLE)]
for i, (text, color) in enumerate(crit):
    x = 0.9 + i * 4.0
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(6.28), Inches(0.13),
                             Inches(0.13))
    dot.fill.solid(); dot.fill.fore_color.rgb = color
    dot.line.fill.background(); dot.shadow.inherit = False
    textbox(s, x + 0.22, 6.18, 3.5, 0.3, text, size=11.5, bold=True, color=INK)
notes(s, "State the three gaps as design requirements, then read the research question "
         "verbatim — it is the contract for the rest of the deck. Point out that the last "
         "clause (settings tuned once) is what makes the study a robustness test, not a "
         "per-patient tuning exercise.")

# ======================================================================= 5 == #
s = add_slide()
header(s, "Literature survey", "What the field already knows — and what is still missing")
rows = [
    ("Zadeh, 1965", "Introduced fuzzy sets: an element can belong to a set with degree 0–1.",
     "No control application; no notion of a closed loop.", "Theory"),
    ("Mamdani & Assilian, 1975", "First linguistic fuzzy controller, steam-engine heat loop.",
     "Mechanical plant; no physiology, no safety envelope.", "Foundation"),
    ("Grant, 2007", "Proposed fuzzy logic plus insulin pump as an artificial pancreas.",
     "Concept paper; no quantitative in-silico comparison.", "BME"),
    ("Battelino et al., 2019", "International consensus on CGM metrics; TIR > 70 % target.",
     "Defines the targets, not a controller.", "Metrics"),
    ("Brown et al., 2019", "Control-IQ RCT: time in range 61 % → 71 % vs sensor-augmented pump.",
     "Proprietary MPC; requires meal announcements and user parameters.", "Clinical"),
    ("Fuzzy AP study, 2025", "Fuzzy-logic artificial pancreas under high meal variability.",
     "Large pipeline; robustness to inter-patient sensitivity not isolated.", "Recent"),
    ("This project", "25-rule Mamdani FIS + deterministic supervisor, fully reproducible.",
     "Evaluated on 3-day nominal and 5-patient sensitivity cohort.", "Ours"),
]
table_shape = s.shapes.add_table(len(rows) + 1, 4, Inches(0.75), Inches(1.78),
                                 Inches(11.83), Inches(4.28))
table = table_shape.table
for i, w in enumerate([2.35, 4.55, 3.85, 1.08]):
    table.columns[i].width = Inches(w)
header_labels = ["Study", "Contribution", "Gap it leaves open", "Role"]
for j, label in enumerate(header_labels):
    set_cell(table.cell(0, j), label, size=10.5, bold=True, color=WHITE, fill=TEAL,
             align=PP_ALIGN.LEFT if j < 3 else PP_ALIGN.CENTER)
table.rows[0].height = Inches(0.36)
for i, row in enumerate(rows, start=1):
    fill = WHITE if i % 2 else RGBColor(0xF6, 0xFA, 0xFA)
    if i == len(rows):
        fill = RGBColor(0xE3, 0xF2, 0xF1)
    for j, value in enumerate(row):
        set_cell(table.cell(i, j), value, size=9.6, bold=(i == len(rows)),
                 fill=fill, align=PP_ALIGN.LEFT if j < 3 else PP_ALIGN.CENTER)
    table.rows[i].height = Inches(0.5)

card(s, 0.75, 5.95, 11.83, 0.62, fill=LIGHT)
textbox(s, 1.0, 6.09, 11.4, 0.4,
        "Gap: fuzzy controllers are usually evaluated on glucose alone — the same rule base "
        "is rarely tested against inter-patient sensitivity with settings frozen.",
        size=11.5, color=INK)
notes(s, "Do not read the table. Pick three rows: Mamdani (the method), Brown (the clinical "
         "benchmark, 61→71 % TIR), and the 2025 fuzzy AP paper (closest competitor). Then "
         "state the gap in one sentence — frozen settings, sensitivity cohort.")

# ======================================================================= 6 == #
s = add_slide()
header(s, "Idea of solution", "Encode the clinician, not the physiology")
card(s, 0.75, 1.8, 7.3, 1.4, fill=RGBColor(0xE3, 0xF2, 0xF1), border=MINT)
accent_bar(s, 0.75, 1.8, 1.4, TEAL, w=0.08)
textbox(s, 1.05, 1.95, 6.7, 1.2,
        "“Glucose high and rising → more insulin.  High but falling fast → ease off.  "
        "Low and still falling → stop.”  Three rules a nurse would say out loud become "
        "25 rules a microcontroller can execute every five minutes.",
        size=12.5, color=INK, line_spacing=1.28, italic=True)

pillars = [
    ("Two inputs a clinician reads", "Glucose error and rate of change — the same "
     "two numbers on every CGM screen. No plant model, no patient parameters.", TEAL),
    ("25 transparent rules", "A 5 × 5 Mamdani rule base: every output can be traced back to "
     "the rules that produced it — auditable by a clinician.", MINT),
    ("A supervisor that cannot be overruled", "Suspension, rate limits and dose caps sit "
     "outside the fuzzy block, so a wrong rule can never become an unsafe command.", AMBER),
]
for i, (title, body, color) in enumerate(pillars):
    y = 3.55 + i * 1.02
    textbox(s, 0.78, y, 0.4, 0.3, f"{i+1}", size=15, bold=True, color=color)
    textbox(s, 1.2, y - 0.02, 2.75, 0.3, title, size=12, bold=True, color=INK)
    textbox(s, 4.05, y - 0.02, 3.95, 0.9, body, size=10.5, color=GRAY, line_spacing=1.15)

card(s, 8.35, 1.8, 4.25, 4.0, fill=LIGHT)
textbox(s, 8.6, 1.96, 3.8, 0.3, "WHAT IS NEW IN THIS PROJECT", size=10, bold=True, color=TEAL)
bullets(s, 8.6, 2.35, 3.7, 3.2, [
    ("Engine written from scratch. ", "numpy only; cross-checked against scikit-fuzzy."),
    ("Frozen-setting test. ", "One tuning session, then five virtual patients."),
    ("Explicit safety envelope. ", "Supervisor behaviours are design, not side effects."),
    ("Reproducible. ", "Notebook + fixed seeds reproduce every number in this deck."),
], size=11, gap=10)
notes(s, "This is the 'idea' slide the rubric asks for. Say the three spoken rules out loud "
         "— it makes the fuzzy rule base feel inevitable rather than arbitrary. Then point "
         "at the four novelty bullets.")

# ======================================================================= 7 == #
s = add_slide()
header(s, "System design", "Architecture — from a glucose reading to an insulin command")
boxes = [
    ("CGM sensor", "5-min samples\n+ noise", TEAL),
    ("Signal conditioning", "EMA filter\n25-min trend", TEAL),
    ("Fuzzy controller", "2 inputs\n25 rules", MINT),
    ("Safety supervisor", "suspend · caps\nrate limit", AMBER),
    ("Insulin pump", "0 – 6 U/h\nsub-cutaneous", PURPLE),
]
bw, gap = 2.05, 0.34
for i, (title, sub, color) in enumerate(boxes):
    x = 0.75 + i * (bw + gap)
    card(s, x, 2.05, bw, 1.15, fill=WHITE)
    accent_bar(s, x, 2.05, 1.15, color, w=0.06)
    textbox(s, x + 0.2, 2.2, bw - 0.3, 0.32, title, size=11.5, bold=True, color=INK)
    textbox(s, x + 0.2, 2.55, bw - 0.3, 0.55, sub, size=9.5, color=GRAY, line_spacing=1.1)
    if i < 4:
        arrow(s, x + bw + 0.03, 2.62, x + bw + gap - 0.05, 2.62, color=GRAY, width=1.4)

# patient block
card(s, 4.4, 3.85, 4.55, 0.95, fill=RGBColor(0xFB, 0xEE, 0xEE), border=RGBColor(0xE8, 0xC9, 0xCD))
textbox(s, 4.6, 3.98, 4.2, 0.3, "VIRTUAL PATIENT", size=9.5, bold=True, color=RED)
textbox(s, 4.6, 4.28, 4.2, 0.4,
        "Bergman minimal model + two-compartment meal absorption", size=10, color=INK)
arrow(s, 6.67, 3.25, 6.67, 3.8, color=PURPLE, width=1.5)

# feedback - drawn as a polyline
arrow(s, 4.35, 4.32, 1.75, 4.32, color=GRAY, width=1.2, dashed=True, head=False)
arrow(s, 1.75, 4.32, 1.75, 3.25, color=GRAY, width=1.2, dashed=True)
textbox(s, 2.0, 4.04, 2.4, 0.25, "glucose → measured every 5 min", size=8.5, color=GRAY)

# bottom explanatory strip
card(s, 0.75, 5.2, 11.83, 1.15, fill=LIGHT)
items = [
    ("Control cycle", "5 min — the CGM sampling period; one decision per sample", TEAL),
    ("Decision path", "fuzzify → 25 rules → min/max aggregate → centroid → supervisor", MINT),
    ("Actuation", "rate-limited commands: the pump never steps abruptly", PURPLE),
]
for i, (title, body, color) in enumerate(items):
    x = 1.0 + i * 3.95
    textbox(s, x, 5.34, 3.6, 0.28, title, size=10, bold=True, color=color)
    textbox(s, x, 5.62, 3.55, 0.65, body, size=9.8, color=GRAY, line_spacing=1.15)
notes(s, "Walk left to right: sensor, conditioning, controller, supervisor, pump, patient, "
         "and back. Emphasise two design decisions: the supervisor sits after the fuzzy "
         "block (it cannot be bypassed), and the loop runs at the CGM period, so the "
         "controller is synchronous with its only sensor.")

# ======================================================================= 8 == #
s = add_slide()
header(s, "System design", "The five-minute cycle, and the rules that keep it safe")
steps = [
    ("Sense", "CGM sample every 5 min; reject out-of-range and stale readings."),
    ("Estimate", "EMA smooth (α = 0.35) and fit a 25-minute slope for the trend."),
    ("Fuzzify", "Map error and trend onto five linguistic terms each."),
    ("Infer", "Evaluate 25 rules (min), aggregate (max), defuzzify (centroid)."),
    ("Supervise", "Clamp, rate-limit, suspend; then send the rate to the pump."),
]
for i, (title, body) in enumerate(steps):
    y = 1.85 + i * 0.98
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.78), Inches(y), Inches(0.42),
                              Inches(0.42))
    circ.fill.solid(); circ.fill.fore_color.rgb = TEAL if i < 4 else AMBER
    circ.line.fill.background(); circ.shadow.inherit = False
    tf = circ.text_frame; tf.margin_left = 0; tf.margin_right = 0
    tf.margin_top = 0; tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(i + 1)
    r.font.name = FONT; r.font.size = Pt(11); r.font.bold = True; r.font.color.rgb = WHITE
    textbox(s, 1.38, y - 0.02, 1.5, 0.3, title, size=12.5, bold=True, color=INK)
    textbox(s, 2.85, y + 0.02, 3.35, 0.7, body, size=10.5, color=GRAY, line_spacing=1.12)

card(s, 6.55, 1.8, 6.05, 4.45, fill=CREAM, border=RGBColor(0xE8, 0xD9, 0xC2))
textbox(s, 6.85, 1.96, 5.4, 0.3, "SAFETY SUPERVISOR — DETERMINISTIC, OUTSIDE THE FIS",
        size=9.5, bold=True, color=AMBER)
safety = [
    ("Low-glucose suspend", "glucose < 80 mg/dL → 0 U/h"),
    ("Predictive suspend", "projected 30-min glucose < 90 mg/dL → 0 U/h"),
    ("Hard ceiling", "6 U/h — six times the programmed basal"),
    ("Rate limit", "≤ 1 U/h change per 5-min cycle"),
    ("Dose cap", "above-basal insulin-in-body < 10 U"),
]
for i, (name, rule) in enumerate(safety):
    y = 2.4 + i * 0.62
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(6.9), Inches(y + 0.1), Inches(0.12),
                             Inches(0.12))
    dot.fill.solid(); dot.fill.fore_color.rgb = AMBER
    dot.line.fill.background(); dot.shadow.inherit = False
    textbox(s, 7.12, y, 2.35, 0.3, name, size=10.5, bold=True, color=INK)
    textbox(s, 9.5, y, 3.0, 0.3, rule, size=10, color=GRAY)
textbox(s, 6.85, 5.62, 5.5, 0.5,
        "Every rule is a hard guard: it can set the rate to zero but can never be "
        "overridden by the fuzzy output.",
        size=10, color=AMBER, italic=True, line_spacing=1.15)
notes(s, "Two messages. First, the cycle is simple enough to run on a microcontroller. "
         "Second, safety is designed as an envelope that the learning-free controller cannot "
         "cross — this is what makes a course project talk like a medical device.")

# ======================================================================= 9 == #
s = add_slide()
header(s, "Theory & methodology", "Linguistic variables and their membership functions")
picture(s, "fig_membership.png", 1.15, 1.72, w=11.0)
for i, (title, body, color) in enumerate([
        ("Asymmetric on purpose", "the controller must react faster to “very high” than to “low”", TEAL),
        ("Overlapping on purpose", "overlap lets two rules share a decision instead of switching hard", MINT),
        ("Bounded output", "0–6 U/h — the fuzzy block cannot exceed the safety ceiling", AMBER)]):
    x = 0.75 + i * 3.98
    accent_bar(s, x, 6.02, 0.72, color, w=0.05)
    textbox(s, x + 0.17, 5.98, 3.6, 0.3, title, size=10, bold=True, color=INK)
    textbox(s, x + 0.17, 6.28, 3.55, 0.6, body, size=9.3, color=GRAY, line_spacing=1.1)
notes(s, "Read the three panels left to right. Error is asymmetric on purpose: the "
         "controller must react faster to 'very high' than to 'low'. The output universe "
         "is bounded 0–6 U/h, which is where the hard ceiling comes from.")
