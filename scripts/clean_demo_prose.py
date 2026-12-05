"""Replace em dashes in the secondary demo script's prose (keeps figure titles)."""
import pathlib

p = pathlib.Path(__file__).resolve().parents[1] / "demo" / "FuzzyAP_Demo.py"
s = p.read_text(encoding="utf-8")

pairs = [
    ("FuzzyAP demo \u2014 runnable with a normal Python interpreter (no Jupyter needed).",
     "FuzzyAP demo, runnable with a normal Python interpreter (no Jupyter needed)."),
    ('rule("1. The controller \u2014 25 readable rules")',
     'rule("1. The controller: 25 readable rules")'),
    ('rule("3. One inference step \u2014 CGM = 130 mg/dL, trend = +0.4 mg/dL/min")',
     'rule("3. One inference step: CGM = 130 mg/dL, trend = +0.4 mg/dL/min")'),
    ("# hours \u2014 second simulated day", "# hours, second simulated day"),
    ('rule("5. Robustness \u2014 frozen settings, five virtual patients")',
     'rule("5. Robustness: frozen settings, five virtual patients")'),
    ("Non-interactive matplotlib backend \u2014 open the PNG files",
     "Non-interactive matplotlib backend, open the PNG files"),
]
for old, new in pairs:
    if old not in s:
        print("not found:", old[:60])
    s = s.replace(old, new)

p.write_text(s, encoding="utf-8")
print("cleaned:", p)
