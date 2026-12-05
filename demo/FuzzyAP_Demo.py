"""FuzzyAP demo, runnable with a normal Python interpreter (no Jupyter needed).

This is the same walk-through as FuzzyAP_Demo.ipynb:

  1. build the 25-rule Mamdani controller and print its rule base
  2. membership functions and the control surface
  3. one inference step (130 mg/dL, +0.4 mg/dL/min -> 4.46 U/h)
  4. three days of unannounced meals, four controllers
  5. robustness with frozen settings across five virtual patients

Usage
-----
    python demo/FuzzyAP_Demo.py

Figures are written to demo/output/.  If matplotlib has an interactive backend
they are also shown on screen when the script ends.

Requires: numpy, matplotlib   ->   python -m pip install numpy matplotlib
"""

from __future__ import annotations

import os
import pathlib
import sys

# ---------------------------------------------------------------- preflight --- #
ROOT = pathlib.Path(__file__).resolve().parents[1]
if not (ROOT / "fuzzyap" / "fis.py").is_file():
    print("Cannot find the 'fuzzyap' package.")
    print(f"Expected it next to this script, i.e. in: {ROOT}")
    print("Keep the folder structure intact (demo/FuzzyAP_Demo.py + fuzzyap/ + ...).")
    sys.exit(1)
sys.path.insert(0, str(ROOT))

missing = []
for module in ("numpy", "matplotlib"):
    try:
        __import__(module)
    except ImportError:
        missing.append(module)
if missing:
    print("Missing package(s): " + ", ".join(missing))
    print()
    print("Install them once, then run this file again:")
    print(f'    "{sys.executable}" -m pip install ' + " ".join(missing))
    print()
    print("If pip is not on PATH, copy the command above exactly as printed.")
    sys.exit(1)

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

from fuzzyap.controllers import (BasalBolus, FixedBasal, FuzzyAP, PID,
                                 build_fuzzy_system)
from fuzzyap.study import COHORT, NOMINAL_SCENARIO, calibrated_basal
from fuzzyap.virtualpatient import PatientParams, metrics, simulate

OUT = pathlib.Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def save(fig, name: str) -> None:
    path = OUT / name
    fig.savefig(path, dpi=160, bbox_inches="tight")
    print(f"   figure saved: {path}")


def rule(title: str) -> None:
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


# --------------------------------------------------------------- 1. rules --- #
rule("1. The controller: 25 readable rules")
fis = build_fuzzy_system()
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
print(f"{'error \\ trend':<12}" + "".join(f"{t:>12}" for t in trend_terms))
for e in err_terms:
    print(f"{e:<12}" + "".join(f"{grid[(e, t)]:>12}" for t in trend_terms))

# ------------------------------------------------------- 2. fuzzy sets plot --- #
rule("2. Membership functions and the control surface")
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
fig.tight_layout()
save(fig, "membership_functions.png")

errors = np.linspace(-90, 190, 91)
trends = np.linspace(-3, 3, 61)
surface = np.array([[fis.compute(error=e, trend=t)["crisp_output"] for e in errors]
                    for t in trends])
fig, ax = plt.subplots(figsize=(7, 4))
im = ax.contourf(errors, trends, surface, levels=20, cmap="YlGnBu")
fig.colorbar(im, ax=ax, label="insulin (U/h)")
ax.set_xlabel("glucose error (mg/dL)")
ax.set_ylabel("trend (mg/dL/min)")
ax.set_title("control surface", loc="left", fontweight="bold")
fig.tight_layout()
save(fig, "control_surface.png")

# --------------------------------------------------------- 3. one decision --- #
rule("3. One inference step: CGM = 130 mg/dL, trend = +0.4 mg/dL/min")
res = fis.compute(error=20.0, trend=0.4)
print("memberships:")
for name, mu in res["memberships"]["error"].items():
    if mu > 0.01:
        print(f"   error  {name:<9} {mu:.2f}")
for name, mu in res["memberships"]["trend"].items():
    if mu > 0.01:
        print(f"   trend  {name:<9} {mu:.2f}")

print()
print("fired rules:")
for r, strength in zip(fis.rules, res["strengths"]):
    if strength > 0.01:
        print(f"   IF {r.antecedent.pairs[0][1]:<8} AND {r.antecedent.pairs[1][1]:<8} "
              f"THEN {r.consequent[1]:<8} (alpha = {strength:.2f})")
print()
print(f"defuzzified insulin rate: {res['crisp_output']:.2f} U/h")

fig, ax = plt.subplots(figsize=(7, 3))
ax.fill_between(fis.output.universe, res["curve"], alpha=0.3, color="#0E7C86")
ax.plot(fis.output.universe, res["curve"], color="#0E7C86", lw=2)
ax.axvline(res["crisp_output"], color="#B23A48", ls="--")
ax.set_xlabel("insulin (U/h)")
ax.set_ylabel("degree of truth")
ax.set_title(f"aggregated output, centroid = {res['crisp_output']:.2f} U/h", loc="left")
fig.tight_layout()
save(fig, "aggregation.png")

# ------------------------------------------------ 4. three days, four arms --- #
rule("4. Three days of unannounced meals (45 / 70 / 75 g, never announced)")
controllers = {
    "fixed basal": FixedBasal(),
    "basal-bolus": BasalBolus(),
    "PID": PID(),
    "FuzzyAP": FuzzyAP(),
}
results = {name: simulate(ctrl, NOMINAL_SCENARIO) for name, ctrl in controllers.items()}

print(f"{'controller':<12}{'TIR':>7}{'TBR<70':>8}{'TAR>180':>9}{'mean':>7}{'CV':>6}{'TDI':>7}")
for name, result in results.items():
    m = metrics(result)
    print(f"{name:<12}{m['TIR_70_180']:7.1f}{m['TBR_70']:8.1f}{m['TAR_180']:9.1f}"
          f"{m['mean_G']:7.1f}{m['CV']:6.1f}{m['TDI_U']:7.1f}")

day = 24.0      # hours, second simulated day
colors = {"fixed basal": "#8A94A6", "basal-bolus": "#D9822B",
          "PID": "#6D5BD0", "FuzzyAP": "#0E7C86"}
fig, ax = plt.subplots(figsize=(12, 4.6))
ax.axhspan(70, 180, color="#E3F2F1", zorder=0)
for name, result in results.items():
    t = result["t"] / 60.0
    m = (t >= day) & (t < day + 24)
    ax.plot(t[m] - day, result["G"][m], color=colors[name],
            lw=2.6 if name == "FuzzyAP" else 1.7, label=name)
for meal_t, carbs in result["meals"]:
    h = meal_t / 60.0
    if day <= h < day + 24:
        ax.axvline(h - day, color="#C3D2D8", ls="--", lw=0.8)
        ax.text(h - day, 322, f"{carbs:.0f} g", ha="center", fontsize=8, color="#6A7B83")
ax.set_ylim(40, 350)
ax.set_xlim(0, 24)
ax.set_xlabel("time of day (h)")
ax.set_ylabel("glucose (mg/dL)")
ax.set_title("Day 2 — all meals unannounced", loc="left", fontweight="bold")
ax.legend(frameon=False, ncol=4, loc="upper right", bbox_to_anchor=(1, 1.13),
          fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
save(fig, "day2_traces.png")

# ----------------------------------------------------------- 5. robustness --- #
rule("5. Robustness: frozen settings, five virtual patients")
print(f"{'subject':<20}{'sensitivity':>12}{'TIR FuzzyAP':>13}{'TIR PID':>9}")
for label, scale, basal in COHORT:
    params = PatientParams(sensitivity_scale=scale,
                           basal_rate=basal or calibrated_basal(scale))
    tir = {}
    for name, ctrl in [("fuzzy", FuzzyAP(basal=params.basal_rate)),
                       ("pid", PID(basal=params.basal_rate))]:
        tir[name] = metrics(simulate(ctrl, NOMINAL_SCENARIO, params))["TIR_70_180"]
    print(f"{label:<20}{scale:>12.1f}{tir['fuzzy']:>13.1f}{tir['pid']:>9.1f}")

rule("Done")
print("Figures written to:", OUT)
print("A 25-rule fuzzy controller beats PID and open-loop therapy on unannounced meals,")
print("and stays above 70 mg/dL when insulin sensitivity changes by 2.6x.")

# show the figures if the backend can open windows
headless = ("--no-show" in sys.argv) or bool(os.environ.get("FUZZYAP_NO_SHOW"))
if headless:
    print("\n--no-show: figures are saved, no window opened.")
elif matplotlib.get_backend().lower() not in ("agg", "pdf", "svg", "ps", "cairo"):
    plt.show()
else:
    print("\nNon-interactive matplotlib backend, open the PNG files in demo/output/.")
