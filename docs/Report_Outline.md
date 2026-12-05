# Report outline — slide by slide, mapped to the brief

## A. CityU-template deck (26 slides, `FuzzyAP_Project_Report_CityU.pptx`)

| # | Slide | Required section | Marking criterion |
|---|---|---|---|
| 1 | Cover (CityU template) | — | — |
| 2 | Contents — six sections | Scope | logical presentation |
| 3 | Divider 01 | — | — |
| 4 | Type 1 diabetes is a control problem | Background & existing problem | idea and problem statement (2 %) |
| 5 | Three gaps + research question | Background & existing problem | idea and problem statement (2 %) |
| 6 | Divider 02 | — | — |
| 7 | Literature table | Literature survey | — |
| 8 | Divider 03 | — | — |
| 9 | Encode the clinician (idea + why fuzzy) | Idea of solution | idea and problem statement (2 %) |
| 10 | Architecture | System design | system design (2 %) |
| 11 | Five-minute cycle + safety supervisor | System design | system design (2 %) |
| 12 | Divider 04 | — | — |
| 13 | Membership functions | Theory & methodology | technical element (2 %) |
| 14 | Rule base + worked example | Theory & methodology | technical element (2 %) |
| 15 | Inference walkthrough | Theory & methodology | technical element (2 %) |
| 16 | Control surface + engine cross-check | Theory & methodology | technical element (2 %) |
| 17 | Testing plan | Methodology | technical element (2 %) |
| 18 | Divider 05 | — | — |
| 19 | One day of unannounced meals | Results & performance | result and demo (2 %) |
| 20 | Three days, three seeds | Results & performance | result and demo (2 %) |
| 21 | Frozen settings, five patients | Results & performance | core impact (2 %) + technical |
| 22 | Divider 06 | — | — |
| 23 | What the results do and do not prove | Discussion | core impact (2 %) |
| 24 | Conclusion + core impact | Conclusion | core impact (2 %) |
| 25 | Demo & links | Conclusion with demo + ppt links | demo links (10 % overall) |
| 26 | Thank you (template closing) | — | — |

> Every slide carries an English speaker note. For a 15-minute slot: slides 1–2 (1 min),
> 3–7 (2.5 min), 8–11 (2.5 min), 12–17 (3.5 min), 18–21 (3 min), 22–26 (2 min).
> The six dividers take about three seconds each — say the section name and move on.

## B. Neutral 19-slide deck (`FuzzyAP_Project_Report.pptx`)

| # | Slide | Required section | Marking criterion |
|---|---|---|---|
| 1 | Title | — | — |
| 2 | Five algorithms, one choice — and why | Scope | logical presentation |
| 3 | Type 1 diabetes is a control problem that never sleeps | Background & existing problem | idea and problem statement (2 %) |
| 4 | Three gaps in today's automation + research question | Background & existing problem | idea and problem statement (2 %) |
| 5 | What the field already knows — and what is still missing | Literature survey | — |
| 6 | Encode the clinician, not the physiology | Idea of solution | idea and problem statement (2 %) |
| 7 | Architecture — from a glucose reading to an insulin command | System design | system design (2 %) |
| 8 | The five-minute cycle, and the rules that keep it safe | System design | system design (2 %) |
| 9 | Linguistic variables and their membership functions | Theory & methodology | technical element (2 %) |
| 10 | The rule base is the controller — 25 rules | Theory & methodology | technical element (2 %) |
| 11 | Inference, step by step | Theory & methodology | technical element (2 %) |
| 12 | The control surface + cross-check vs scikit-fuzzy | Theory & methodology | technical element (2 %) |
| 13 | Testing plan: virtual patient, nominal day, cohort | Methodology | technical element (2 %) |
| 14 | One day of unannounced meals | Results & performance | result and demo (2 %) |
| 15 | Three days, three seeds — the numbers | Results & performance | result and demo (2 %) |
| 16 | Frozen settings, five patients | Results & performance | core impact (2 %) + technical |
| 17 | What these results do and do not prove | Discussion | core impact (2 %) |
| 18 | What the project shows — and who it could matter to | Conclusion + Core impact | core impact (2 %) |
| 19 | Watch it run, read the code, open the slides | Conclusion with demo + ppt links | demo links (10 % overall) |

## Key numbers to remember when presenting

| Metric | Fixed basal | Basal-bolus | PID | **FuzzyAP** |
|---|---|---|---|---|
| Time in range 70–180 % | 36.4 | 78.6 | 67.3 | **70.4** |
| Time below 70 % | 0.0 | 8.0 | 0.0 | **0.0** |
| Mean glucose mg/dL | 203.2 | 116.2 | 156.2 | **140.9** |
| Total daily insulin U | 24.0 | 44.8 | 55.4 | **69.0** |

Cohort (settings frozen, sensitivity 0.6×–1.6×): FuzzyAP 70.0 ± 8.5 % TIR and 0 % below
range; PID 66.1 ± 7.8 %; basal-bolus 67.5 ± 10.6 % with **18 %** mean time below range.

## Speaking order for the demo (15 minutes)

1. Slides 1–2 (1 min) — problem and roadmap.
2. Slides 3–5 (2 min) — why this problem, what the literature leaves open.
3. Slides 6–8 (2 min) — the idea and the architecture; point at the supervisor.
4. Slides 9–12 (3 min) — walk one rule, one inference step, one cross-check number.
5. Slides 13–16 (3 min) — method, then the three results.
6. Slides 17–18 (2 min) — limitations first, then impact.
7. Slide 19 (1 min) — links and close; do not skip the limitations line.

## Likely questions and short answers

**Q: Why fuzzy logic rather than a neural network?**
Data for physiological control is scarce and safety-critical; fuzzy rules are auditable
and need no training data. The three other tutorials are optimisers, not controllers.

**Q: Why does FuzzyAP use more insulin than PID?**
It trades insulin for time in range: it reacts earlier to a rise and therefore lands more
samples inside 70–180. That trade-off is stated on slide 15.

**Q: Is the virtual patient real?**
No — it is a Bergman-style minimal model calibrated to a 110 mg/dL basal and a 60 g meal
peak near 240 mg/dL, with CGM lag and noise. This is stated on slides 13 and 17.

**Q: What would you do next?**
Exercise and sensor-fault scenarios, a validated cohort model (UVA/Padova), and a
model-predictive baseline — slide 18.
