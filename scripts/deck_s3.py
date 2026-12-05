"""Slides 16-19 for the FuzzyAP report deck."""
from deck_base import *  # noqa: F401,F403
import deck_base as B

# ====================================================================== 16 == #
s = add_slide()
header(s, "Results & performance", "Frozen settings, five patients — which controller degrades?")
picture(s, "fig_cohort.png", 0.6, 1.66, w=12.1)
for i, (title, body, color) in enumerate([
        ("FuzzyAP 70.0 ± 8.5 %", "highest mean TIR, 0 % below range in every subject", TEAL),
        ("PID 66.1 ± 7.8 %", "safe, but consistently below the fuzzy controller", PURPLE),
        ("Basal-bolus 67.5 ± 10.6 %", "18 % mean time below range — up to 46 % in P5", AMBER)]):
    x = 0.75 + i * 3.98
    accent_bar(s, x, 5.72, 0.55, color, w=0.05)
    textbox(s, x + 0.17, 5.68, 3.65, 0.3, title, size=10.5, bold=True, color=INK)
    textbox(s, x + 0.17, 5.99, 3.65, 0.4, body, size=9.2, color=GRAY, line_spacing=1.1)
notes(s, "The key sentence: when insulin sensitivity changes by 2.6-fold and nobody re-tunes "
         "anything, only the fuzzy controller and PID stay safe — and fuzzy keeps the most "
         "time in range. Basal-bolus fails precisely because a fixed carb ratio is a model "
         "assumption.")

# ====================================================================== 17 == #
s = add_slide()
header(s, "Discussion", "What these results do and do not prove")
card(s, 0.75, 1.8, 5.75, 1.95, fill=RGBColor(0xE9, 0xF4, 0xF2), border=MINT)
textbox(s, 1.0, 1.92, 5.2, 0.3, "SUPPORTED BY THE EVIDENCE", size=9.5, bold=True, color=TEAL)
bullets(s, 1.0, 2.26, 5.25, 1.35, [
    "Model-free control is enough for the glucose loop: no plant model, no gain schedule.",
    "The five defuzzification methods all land within 4.4–6.0 U/h of one another.",
    "Safety must be architectural: a separate supervisor kept all five patients above 70.",
], size=9.8, gap=5)

card(s, 6.85, 1.8, 5.73, 1.95, fill=RGBColor(0xFB, 0xEE, 0xEE), border=RGBColor(0xE8, 0xC9, 0xCD))
textbox(s, 7.1, 1.92, 5.2, 0.3, "NOT PROVEN — AND WHY IT MATTERS", size=9.5, bold=True, color=RED)
bullets(s, 7.1, 2.26, 5.25, 1.35, [
    "One virtual subject per class: inter-subject spread is modelled, not measured.",
    "No exercise, alcohol, illness or sensor-fault scenarios in the main table.",
    "Insulin use is high (69 U/day): real tissue absorption may differ.",
    "No pump-fault or occlusion test: the supervisor assumes the pump obeys.",
], size=9.8, gap=5)

textbox(s, 0.75, 4.0, 11.83, 0.3, "THREATS TO VALIDITY, DEALT WITH ONE BY ONE", size=9.5,
        bold=True, color=GRAY)
threats = [
    ("Is it just the safety layer?", "PID with the same supervisor: 67.3 % vs 70.4 % — the gain "
     "comes from the rules, not only the limiter."),
    ("Is it a lucky seed?", "3 seeds × 3 days; the spread is quoted, and the ordering never "
     "reverses."),
    ("Is it one lucky patient?", "Five sensitivity levels from 0.6× to 1.6×, settings frozen."),
    ("Is the model credible?", "Parameters anchored to 110 mg/dL on basal and to a 60 g meal "
     "peak near 240 mg/dL."),
]
for i, (q, a) in enumerate(threats):
    y = 4.4 + i * 0.58
    textbox(s, 0.78, y, 3.2, 0.3, q, size=10.2, bold=True, color=INK)
    textbox(s, 4.15, y, 8.3, 0.45, a, size=9.7, color=GRAY, line_spacing=1.1)
notes(s, "Show scientific maturity: say what the experiments cannot establish before the "
         "panel asks. The four 'threats' lines are the answers to the four most likely "
         "questions, so the Q&A section stays short.")

# ====================================================================== 18 == #
s = add_slide()
header(s, "Conclusion & impact", "What the project shows — and who it could matter to")
card(s, 0.75, 1.8, 5.9, 3.2, fill=LIGHT)
textbox(s, 1.0, 1.94, 5.3, 0.3, "CONCLUSION", size=9.5, bold=True, color=TEAL)
bullets(s, 1.0, 2.32, 5.35, 2.5, [
    ("A 25-rule fuzzy controller ", "beat PID (70.4 % vs 67.3 % TIR) and open loop "
     "(36.4 %) on unannounced meals."),
    ("It caused no hypoglycaemia ", "in three days of simulation and in all five virtual "
     "patients."),
    ("It survived a 2.6-fold change in insulin sensitivity ", "with settings tuned once."),
    ("The method is auditable. ", "Every output traces to rules a clinician can read."),
], size=10.3, gap=8)

textbox(s, 7.05, 1.9, 5.5, 0.3, "CORE IMPACT", size=9.5, bold=True, color=TEAL)
impacts = [
    ("Clinical", "Closed-loop control without carb counting could raise time in range in the "
     "patients who struggle most with dose estimation.", TEAL),
    ("Safety", "An explicit, testable safety envelope is easier to certify than the opaque "
     "gains of a black-box controller.", MINT),
    ("Access", "Runs on a microcontroller: an affordable option for low-resource clinics.",
     AMBER),
]
for i, (title, body, color) in enumerate(impacts):
    y = 2.3 + i * 1.02
    accent_bar(s, 7.05, y, 0.78, color, w=0.05)
    textbox(s, 7.25, y, 5.2, 0.3, title, size=11.5, bold=True, color=INK)
    textbox(s, 7.25, y + 0.28, 5.2, 0.65, body, size=9.5, color=GRAY, line_spacing=1.12)

card(s, 0.75, 5.55, 11.83, 1.05, fill=RGBColor(0xE3, 0xF2, 0xF1), border=MINT)
textbox(s, 1.05, 5.68, 1.6, 0.3, "NEXT STEPS", size=9.5, bold=True, color=TEAL)
textbox(s, 1.05, 5.96, 11.2, 0.5,
        "Add exercise and sensor-fault scenarios  ·  replace the single virtual patient with "
        "a validated cohort model (UVA/Padova)  ·  add a fault-injection test bench  ·  "
        "compare against a model-predictive baseline.",
        size=10.3, color=INK, line_spacing=1.2)
notes(s, "Land the four conclusion bullets, then connect to impact: this is why the rubric's "
         "'core impact' matters. Finish with the next steps so the project reads as a "
         "starting point, not a toy.")

# ====================================================================== 19 == #
s = add_slide()
header(s, "Demo & links", "Watch it run, read the code, open the slides")
links = [
    ("Demo video", "youtube.com/watch?v=<video-id>", "3-minute walkthrough: day trace, live "
     "rule activation, cohort comparison", RED),
    ("Code repository", "github.com/<username>/fuzzyap", "engine, virtual patient, study, "
     "figures, tests", INK),
    ("Notebook", "colab.research.google.com/…/FuzzyAP_Demo.ipynb", "runs end-to-end in "
     "under two minutes", AMBER),
    ("This deck", "drive.google.com/…/FuzzyAP_Project_Report.pptx", "the file you are "
     "looking at", TEAL),
]
for i, (title, link, desc, color) in enumerate(links):
    y = 1.85 + i * 1.22
    card(s, 0.75, y, 7.55, 1.08, fill=WHITE)
    accent_bar(s, 0.75, y, 1.08, color, w=0.06)
    textbox(s, 1.0, y + 0.12, 2.0, 0.3, title, size=10, bold=True, color=GRAY)
    textbox(s, 1.0, y + 0.38, 6.9, 0.3, link, size=12, bold=True, color=color)
    textbox(s, 1.0, y + 0.68, 6.9, 0.3, desc, size=9, color=GRAY)

card(s, 8.6, 1.85, 3.98, 2.55, fill=LIGHT)
textbox(s, 8.85, 1.99, 3.5, 0.3, "REPRODUCE IN THREE STEPS", size=9.5, bold=True, color=TEAL)
richbox(s, 8.85, 2.32, 3.5, 1.9, [
    [("1.  ", {"bold": True, "size": 10, "color": TEAL}),
     ("pip install numpy scikit-fuzzy matplotlib", {"size": 9.3, "color": INK})],
    [("2.  ", {"bold": True, "size": 10, "color": TEAL}),
     ("python scripts/run_study.py", {"size": 9.3, "color": INK})],
    [("3.  ", {"bold": True, "size": 10, "color": TEAL}),
     ("python scripts/make_figures.py", {"size": 9.3, "color": INK})],
    [("", {"size": 6})],
    [("Fixed seeds → identical numbers.", {"size": 9.3, "color": GRAY, "italic": True})],
], line_spacing=1.7)

card(s, 8.6, 4.6, 3.98, 1.25, fill=CREAM, border=RGBColor(0xE8, 0xD9, 0xC2))
textbox(s, 8.85, 4.72, 3.5, 0.3, "BEFORE SUBMISSION", size=9.5, bold=True, color=AMBER)
textbox(s, 8.85, 5.0, 3.55, 0.8,
        "Replace the four link placeholders on this slide, the title-page names, and upload "
        "the video as unlisted on YouTube.",
        size=9.2, color=INK, line_spacing=1.2)
notes(s, "End with the demo links. If the video cannot be shown live, open the notebook and "
         "run one day so the panel sees the controller working in real time.")
