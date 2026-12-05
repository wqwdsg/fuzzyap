"""Numbers quoted in the deck (validation + defuzzification)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np

from fuzzyap.controllers import build_fuzzy_system
from fuzzyap.fis import Antecedent, FuzzyVariable, MamdaniFIS
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# ---- 1. cross-check against scikit-fuzzy on the tutorial fan example ----- #
T = ctrl.Antecedent(np.arange(0, 41, 1), "temperature")
F = ctrl.Consequent(np.arange(0, 100.5, 0.5), "fan_speed")
T["low"] = fuzz.trimf(T.universe, [0, 0, 20])
T["medium"] = fuzz.trimf(T.universe, [10, 20, 30])
T["high"] = fuzz.trimf(T.universe, [20, 40, 40])
F["low"] = fuzz.trimf(F.universe, [0, 0, 25])
F["medium"] = fuzz.trimf(F.universe, [25, 50, 75])
F["high"] = fuzz.trimf(F.universe, [75, 100, 100])
sim = ctrl.ControlSystemSimulation(ctrl.ControlSystem([
    ctrl.Rule(T["low"], F["low"]), ctrl.Rule(T["medium"], F["medium"]),
    ctrl.Rule(T["high"], F["high"])]))

t = FuzzyVariable("temperature", np.arange(0, 41, 1))
t.tri("low", 0, 0, 20); t.tri("medium", 10, 20, 30); t.tri("high", 20, 40, 40)
f = FuzzyVariable("fan_speed", np.arange(0, 100.01, 0.05))
f.tri("low", 0, 0, 25); f.tri("medium", 25, 50, 75); f.tri("high", 75, 100, 100)
fis = MamdaniFIS([t], f)
for name, term in (("low", "low"), ("medium", "medium"), ("high", "high")):
    fis.rule(Antecedent([(t, name)]), (f, term))

rows = []
worst = 0.0
for T_ in range(0, 41, 2):
    sim.input["temperature"] = T_
    sim.compute()
    ref = float(sim.output["fan_speed"])
    mine = fis.compute(temperature=T_)["crisp_output"]
    worst = max(worst, abs(ref - mine))
    rows.append((T_, ref, mine))
print("scikit-fuzzy vs own engine (tutorial fan example)")
print(f"  max |delta| over 0-40 C: {worst:.2e} percentage points")
print(f"  at 8 C: skfuzzy {rows[4][1]:.4f}  ours {rows[4][2]:.4f}")

# ---- 2. defuzzification methods on the insulin FIS ----------------------- #
ap = build_fuzzy_system()
res = ap.compute(error=100.0, trend=1.8)
print("\ndefuzzification of the same aggregated set (G=210, trend +1.8):")
values = {}
for method in ["centroid", "bisector", "mom", "lom", "som"]:
    v = ap.defuzzify(res["curve"], method)
    values[method] = float(v)
    print(f"  {method:<9} {v:.3f} U/h")

# ---- 3. rule activation for the worked example --------------------------- #
print("\nrule strengths (G=210, trend +1.8):")
mu_e = res["memberships"]["error"]
mu_t = res["memberships"]["trend"]
for k, v in mu_e.items():
    if v > 0.001:
        print(f"  error {k:<9} mu={v:.3f}")
for k, v in mu_t.items():
    if v > 0.001:
        print(f"  trend {k:<12} mu={v:.3f}")
active = [(r, s) for r, s in zip(ap.rules, res["strengths"]) if s > 0.001]
print(f"  active rules: {len(active)}/{len(ap.rules)}")
for r, s in active:
    print(f"    IF {r.antecedent.pairs[0][0].name} is {r.antecedent.pairs[0][1]} "
          f"AND {r.antecedent.pairs[1][0].name} is {r.antecedent.pairs[1][1]} "
          f"-> {r.consequent[1]}  (alpha={s:.3f})")

Path(ROOT / "results" / "validation.json").write_text(
    json.dumps({"max_delta": worst, "defuzz": values}, indent=2), encoding="utf-8")
