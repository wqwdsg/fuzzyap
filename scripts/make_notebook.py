"""Generate FuzzyAP_Demo.ipynb — the runnable demo used for the video."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": text.splitlines(True)})


def code(text):
    cells.append({"cell_type": "code", "execution_count": None, "metadata": {},
                  "outputs": [], "source": text.splitlines(True)})


md("""# FuzzyAP — fuzzy-logic closed-loop insulin delivery

**Demo notebook for the project report.**

This notebook runs the complete pipeline in about 90 seconds:

1. build the 25-rule Mamdani controller and print its rule base;
2. show the membership functions and the control surface;
3. walk through one inference step from a CGM reading to an insulin rate;
4. simulate three days of unannounced meals for four controllers;
5. compare time in range, time below range and insulin use.

Everything runs on the code in the `fuzzyap/` package — the fuzzy engine is
written from scratch (numpy only) and is cross-checked against `scikit-fuzzy`.
""")

code("""# If you are on Colab, uncomment the two lines below and set the repository URL
# !git clone https://github.com/<username>/fuzzyap.git
# %cd fuzzyap

import sys, pathlib
root = pathlib.Path.cwd()
while root.name and not (root / "fuzzyap").is_dir():
    root = root.parent
sys.path.insert(0, str(root))
print("project root:", root)

import numpy as np
from fuzzyap.controllers import FuzzyAP, PID, BasalBolus, FixedBasal, build_fuzzy_system
from fuzzyap.study import NOMINAL_SCENARIO
from fuzzyap.virtualpatient import metrics, simulate
""")

md("""## 1. The controller

Two inputs (glucose error and trend), five linguistic terms each, one output.
The rule base is a 5 × 5 grid — read a row as *"error is …"* and a column as
*"trend is …"*; the cell is the insulin-rate term the rule fires.
""")

code("""fis = build_fuzzy_system()
print("inputs :", [v.name for v in fis.inputs])
print("output :", fis.output.name)
print("rules  :", len(fis.rules))

err_terms = ["VeryLow", "Low", "Normal", "High", "VeryHigh"]
trend_terms = ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]
grid = {}
for r in fis.rules:
    e = r.antecedent.pairs[0][1]
    t = r.antecedent.pairs[1][1]
    grid[(e, t)] = r.consequent[1]

print()
print(f"{'error \\\\ trend':<12}" + "".join(f"{t:>12}" for t in trend_terms))
for e in err_terms:
    print(f"{e:<12}" + "".join(f"{grid[(e, t)]:>12}" for t in trend_terms))
""")

md("""## 2. Membership functions and the surface""")

code("""import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
for ax, var, terms, title in [
        (axes[0], fis.inputs[0], err_terms, "glucose error (mg/dL)"),
        (axes[1], fis.inputs[1], trend_terms, "glucose trend (mg/dL/min)"),
        (axes[2], fis.output, ["Zero", "Low", "Basal", "High", "VeryHigh"], "insulin (U/h)")]:
    for t in terms:
        ax.plot(var.universe, var.terms[t](var.universe), lw=2, label=t)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylim(-0.03, 1.1)
    ax.set_yticks([0, 0.5, 1.0])
    ax.spines[["top", "right"]].set_visible(False)
axes[2].legend(fontsize=8, frameon=False)
plt.tight_layout(); plt.show()
""")

code("""eg = np.linspace(-90, 190, 121)
tg = np.linspace(-3, 3, 91)
Z = np.array([[fis.compute(error=e, trend=t)["crisp_output"] for e in eg] for t in tg])

plt.figure(figsize=(7, 4))
plt.contourf(eg, tg, Z, levels=20, cmap="YlGnBu")
plt.colorbar(label="insulin (U/h)")
plt.xlabel("glucose error (mg/dL)"); plt.ylabel("trend (mg/dL/min)")
plt.title("control surface", loc="left", fontweight="bold")
plt.tight_layout(); plt.show()
""")

md("""## 3. One inference step

CGM reads 130 mg/dL and rising 0.4 mg/dL/min. Error = +20 mg/dL.
""")

code("""res = fis.compute(error=20.0, trend=0.4)
print("memberships:")
for name, mu in res["memberships"]["error"].items():
    if mu > 0.01:
        print(f"   error  {name:<9} {mu:.2f}")
for name, mu in res["memberships"]["trend"].items():
    if mu > 0.01:
        print(f"   trend  {name:<9} {mu:.2f}")

print("\\nfired rules:")
for rule, strength in zip(fis.rules, res["strengths"]):
    if strength > 0.01:
        print(f"   {rule.text:<60} alpha = {strength:.2f}")

print(f"\\ndefuzzified insulin rate: {res['crisp_output']:.2f} U/h")

plt.figure(figsize=(7, 3))
plt.fill_between(fis.output.universe, res["curve"], alpha=0.3, color="#0E7C86")
plt.plot(fis.output.universe, res["curve"], color="#0E7C86", lw=2)
plt.axvline(res["crisp_output"], color="#B23A48", ls="--")
plt.xlabel("insulin (U/h)"); plt.ylabel("degree of truth")
plt.title(f"aggregated output, centroid = {res['crisp_output']:.2f} U/h", loc="left")
plt.tight_layout(); plt.show()
""")

md("""## 4. Three days of unannounced meals

Meals at 07:30, 13:00 and 19:00 (45 / 70 / 75 g) are **never announced** to any
controller — this is the hard case for automation.
""")

code("""controllers = {
    "fixed basal": FixedBasal(),
    "basal-bolus": BasalBolus(),
    "PID": PID(),
    "FuzzyAP": FuzzyAP(),
}
results = {name: simulate(ctrl, NOMINAL_SCENARIO) for name, ctrl in controllers.items()}
""")

code("""print(f"{'controller':<12}{'TIR':>7}{'TBR<70':>8}{'TAR>180':>9}{'mean':>7}{'CV':>6}{'TDI':>7}")
for name, res in results.items():
    m = metrics(res)
    print(f"{name:<12}{m['TIR_70_180']:7.1f}{m['TBR_70']:8.1f}{m['TAR_180']:9.1f}"
          f"{m['mean_G']:7.1f}{m['CV']:6.1f}{m['TDI_U']:7.1f}")
""")

code("""day = 24.0  # hours, second simulated day
plt.figure(figsize=(12, 4.6))
plt.axhspan(70, 180, color="#E3F2F1", zorder=0)
for name, res in results.items():
    t = res["t"] / 60.0
    m = (t >= day) & (t < day + 24)
    plt.plot(t[m] - day, res["G"][m], lw=2.4 if name == "FuzzyAP" else 1.6, label=name)
for mt, carbs in res["meals"]:
    h = mt / 60.0
    if day <= h < day + 24:
        plt.axvline(h - day, color="#C3D2D8", ls="--", lw=0.8)
        plt.text(h - day, 320, f"{carbs:.0f} g", ha="center", fontsize=8, color="#6A7B83")
plt.ylim(40, 350); plt.xlabel("time of day (h)"); plt.ylabel("glucose (mg/dL)")
plt.legend(frameon=False, ncol=4, loc="upper left")
plt.tight_layout(); plt.show()
""")

md("""## 5. Robustness: frozen settings, five patients

Insulin sensitivity varies from 0.6× to 1.6×. The controller settings are
tuned once on the nominal subject and never changed.
""")

code("""from fuzzyap.study import COHORT, calibrated_basal
from fuzzyap.virtualpatient import PatientParams

print(f"{'subject':<20}{'sensitivity':>12}{'TIR FuzzyAP':>13}{'TIR PID':>9}")
for label, scale, basal in COHORT:
    params = PatientParams(sensitivity_scale=scale, basal_rate=basal or calibrated_basal(scale))
    tir = {}
    for name, ctrl in [("fuzzy", FuzzyAP(basal=params.basal_rate)),
                       ("pid", PID(basal=params.basal_rate))]:
        tir[name] = metrics(simulate(ctrl, NOMINAL_SCENARIO, params))["TIR_70_180"]
    print(f"{label:<20}{scale:>12.1f}{tir['fuzzy']:>13.1f}{tir['pid']:>9.1f}")
""")

md("""## 6. Take-away

* A 25-rule Mamdani controller beats PID and open-loop therapy on unannounced meals.
* It never goes below 70 mg/dL, and stays safe when insulin sensitivity changes by 2.6×.
* Every number in the report is produced by this code with fixed seeds.
""")

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
out = ROOT / "demo" / "FuzzyAP_Demo.ipynb"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print("written", out)
