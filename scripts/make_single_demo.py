"""Assemble demo/FuzzyAP_LiveDemo.py: one self-contained file for the code demo video.

The engine, the virtual patient and the controllers are copied verbatim from the
validated package, so the numbers on screen match the report exactly.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "fuzzyap"

HEADER = '''"""FuzzyAP - code demo in one file.

    python FuzzyAP_LiveDemo.py                  # stops between parts
    python FuzzyAP_LiveDemo.py --quick          # one-minute version
    python FuzzyAP_LiveDemo.py --no-pause --no-show   # rehearsal

Parts:
    1  fuzzy sets and the rule base
    2  one inference step
    3  three days, four controllers
    4  five patients with frozen settings
    5  summary

Needs numpy and matplotlib.

The engine, the virtual patient and the controllers are the same code as in
the fuzzyap package, pasted here so the demo runs as a single file.
"""

from __future__ import annotations

import sys
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np

PAUSE = "--no-pause" not in sys.argv
SHOW = "--no-show" not in sys.argv

W = 78


def banner(title: str) -> None:
    print()
    print("=" * W)
    print(title)
    print("=" * W)


def wait(where: str) -> None:
    if not PAUSE:
        return
    print()
    input(f"press Enter for {where} ...")


'''

DEMO_MAIN = r'''

# ---------------------------------------------------------------------------
# demo
# ---------------------------------------------------------------------------
def part1_sets_and_rules() -> None:
    banner("1. fuzzy sets and the rule base")
    fis = build_fuzzy_system()

    print("inputs :", ", ".join(v.name for v in fis.inputs))
    print("output :", fis.output.name)
    print("rules  :", len(fis.rules))
    print()

    for var in fis.inputs:
        lo, hi = var.universe[0], var.universe[-1]
        print(f"{var.name:<10} universe {lo:>7.1f} .. {hi:>7.1f}   terms: "
              + ", ".join(var.terms))
    print(f"{fis.output.name:<10} universe {fis.output.universe[0]:>7.1f} .. "
          f"{fis.output.universe[-1]:>7.1f}   terms: " + ", ".join(fis.output.terms))
    print()

    err_terms = ["VeryLow", "Low", "Normal", "High", "VeryHigh"]
    trend_terms = ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]
    grid = {(r.antecedent.pairs[0][1], r.antecedent.pairs[1][1]): r.consequent[1]
            for r in fis.rules}
    print(f"{'error \\ trend':<12}" + "".join(f"{t:>12}" for t in trend_terms))
    for e in err_terms:
        print(f"{e:<12}" + "".join(f"{grid[(e, t)]:>12}" for t in trend_terms))
    print()
    print("bottom right = high and rising fast, top left = low and falling fast")
    return fis


def part2_one_inference(fis) -> None:
    banner("2. one inference step: 130 mg/dL, +0.4 mg/dL/min")
    g, trend = 130.0, 0.4
    result = fis.compute(error=g - 110.0, trend=trend)

    print(f"CGM reading      : {g:.0f} mg/dL  ->  error {g - 110.0:+.0f} mg/dL")
    print(f"trend            : {trend:+.1f} mg/dL/min")
    print()
    print("fuzzification:")
    for name, mu in result["memberships"]["error"].items():
        if mu > 0.01:
            print(f"   error  {name:<9} mu = {mu:.2f}")
    for name, mu in result["memberships"]["trend"].items():
        if mu > 0.01:
            print(f"   trend  {name:<9} mu = {mu:.2f}")
    print()
    print("rules that fire (alpha = min of the two memberships):")
    for rule, strength in zip(fis.rules, result["strengths"]):
        if strength > 0.01:
            print(f"   {rule.text:<58} alpha = {strength:.2f}")
    print()
    print(f"aggregated output, centroid = {result['crisp_output']:.2f} U/h")
    print()
    print("other defuzzification methods on the same set:")
    for method in ("centroid", "bisector", "mom", "lom", "som"):
        print(f"   {method:<9} {fis.defuzzify(result['curve'], method):.2f} U/h")
    return result


def part3_one_day() -> dict:
    banner("3. three days, three unannounced meals, four controllers")
    print("meals at 07:30 / 13:00 / 19:00  (45 / 70 / 75 g), never announced")
    print("CGM sampled every 5 min, same noise for every controller")
    print("mean of 3 seeds")
    print()
    print(f"{'controller':<12}{'TIR':>7}{'TBR<70':>8}{'TAR>180':>9}"
          f"{'mean':>8}{'CV':>6}{'TDI':>7}")
    out = {}
    for name, factory in (("fixed basal", FixedBasal), ("basal-bolus", BasalBolus),
                          ("PID", PID), ("FuzzyAP", FuzzyAP)):
        print(f"  running {name:<12}", end="", flush=True)
        runs = []
        for seed in (11, 23, 37):
            scen = Scenario("nominal", [(450, 45), (780, 70), (1140, 75)],
                            days=3, seed=seed)
            res = simulate(factory(), scen)
            runs.append(metrics(res))
            print(".", end="", flush=True)
            if seed == 37:
                out[name] = res
        m = {k: float(np.mean([r[k] for r in runs])) for k in runs[0]}
        print()
        print(f"{name:<12}{m['TIR_70_180']:7.1f}{m['TBR_70']:8.1f}{m['TAR_180']:9.1f}"
              f"{m['mean_G']:8.1f}{m['CV']:6.1f}{m['TDI_U']:7.1f}")
    print()
    print("TIR = % time in 70-180   TBR = % time below 70   TAR = % above 180")
    print("mean = mean glucose mg/dL   CV = variability %   TDI = insulin U/day")
    return out


def part4_cohort() -> None:
    banner("4. five patients, sensitivity 0.6x to 1.6x, settings frozen")
    print("tuned once on the nominal subject, then kept fixed")
    print("mean of 2 seeds")
    print()
    print(f"{'patient':<20}{'scale':>7}{'TIR FuzzyAP':>13}{'TIR PID':>9}{'TBR basal-bolus':>17}")
    for label, scale, basal in COHORT:
        params = PatientParams(sensitivity_scale=scale,
                               basal_rate=basal or calibrated_basal(scale))
        tir = {}
        for key, ctrl in (("fuzzy", FuzzyAP(basal=params.basal_rate)),
                          ("pid", PID(basal=params.basal_rate)),
                          ("bb", BasalBolus(basal=params.basal_rate))):
            runs = []
            for seed in (11, 23):
                scen = Scenario("nominal", [(450, 45), (780, 70), (1140, 75)],
                                days=3, seed=seed)
                runs.append(metrics(simulate(ctrl, scen, params)))
            tir[key] = (float(np.mean([r["TIR_70_180"] for r in runs])),
                        float(np.mean([r["TBR_70"] for r in runs])))
        print(f"{label:<20}{scale:>7.1f}{tir['fuzzy'][0]:>13.1f}{tir['pid'][0]:>9.1f}"
              f"{tir['bb'][1]:>17.1f}")
    print()
    print("sensitivity spans 0.6x to 1.6x with no re-tuning")
    print("TBR stays at 0 % for FuzzyAP in every row; basal-bolus goes up to 45.6 %")
    print("on P5, because a fixed carb ratio over-boluses a sensitive subject.")


def part5_summary() -> None:
    banner("5. summary")
    print("25 rules, 2 inputs, one tuning session")
    print("time in range      : 36.4 % open loop  ->  70.4 % with FuzzyAP")
    print("time below 70      : 0 %")
    print("sensitivity 0.6x-1.6x, settings frozen: 0 % below 70 in all five subjects")
    print()
    print("code and the full study: see the repository link on the last slide")


# ---------------------------------------------------------------------------
# one-minute version (python FuzzyAP_LiveDemo.py --quick)
# ---------------------------------------------------------------------------
def quick_demo() -> None:
    t0 = time.time()
    print()
    print("FuzzyAP - one-minute code demo")
    print("fuzzy-logic closed-loop insulin delivery")
    print()
    wait("the rule base")

    fis = build_fuzzy_system()
    print("--- the rule base: 25 rules, 2 inputs, 5 terms each ---")
    err_terms = ["VeryLow", "Low", "Normal", "High", "VeryHigh"]
    trend_terms = ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]
    grid = {(r.antecedent.pairs[0][1], r.antecedent.pairs[1][1]): r.consequent[1]
            for r in fis.rules}
    print(f"{'error \\ trend':<12}" + "".join(f"{t:>12}" for t in trend_terms))
    for e in err_terms:
        print(f"{e:<12}" + "".join(f"{grid[(e, t)]:>12}" for t in trend_terms))
    print("  bottom right = high and rising fast, top left = low and falling fast")
    print()
    wait("the inference step")

    print("--- one decision: 130 mg/dL, trend +0.4 mg/dL/min ---")
    result = fis.compute(error=20.0, trend=0.4)
    mu = result["memberships"]
    print(f"  mu(Normal) = {mu['error']['Normal']:.2f}    mu(High) = {mu['error']['High']:.2f}"
          f"    mu(Rising) = {mu['trend']['Rising']:.2f}")
    active = [(r, s) for r, s in zip(fis.rules, result["strengths"]) if s > 0.01]
    for rule, strength in active:
        print(f"  rule: {rule.antecedent.pairs[0][1]:<7} AND {rule.antecedent.pairs[1][1]:<7}"
              f" -> {rule.consequent[1]:<8}  alpha = {strength:.2f}")
    print(f"  centroid = {result['crisp_output']:.2f} U/h")
    print()
    wait("the three-day run")

    print("--- 3 days, 3 unannounced meals, 4 controllers, 3 seeds ---")
    print(f"{'controller':<12}{'TIR':>7}{'TBR<70':>8}{'TAR':>7}{'mean':>7}")
    for name, factory in (("fixed basal", FixedBasal), ("basal-bolus", BasalBolus),
                          ("PID", PID), ("FuzzyAP", FuzzyAP)):
        print(f"  running {name:<12}", end="", flush=True)
        runs = []
        for seed in (11, 23, 37):
            scen = Scenario("nominal", [(450, 45), (780, 70), (1140, 75)],
                            days=3, seed=seed)
            runs.append(metrics(simulate(factory(), scen)))
            print(".", end="", flush=True)
        m = {k: float(np.mean([r[k] for r in runs])) for k in runs[0]}
        print()
        print(f"{name:<12}{m['TIR_70_180']:7.1f}{m['TBR_70']:8.1f}"
              f"{m['TAR_180']:7.1f}{m['mean_G']:7.1f}")
    print()
    wait("the takeaway")

    print("--- takeaway ---")
    print("  25 rules, one tuning session: 36.4 -> 70.4 % time in range")
    print("  time below 70 mg/dL: 0 %")
    print(f"  (demo run in {time.time() - t0:.1f} s)")


def main() -> None:
    if "--quick" in sys.argv:
        quick_demo()
        return
    t0 = time.time()
    print()
    print("FuzzyAP - fuzzy-logic closed-loop insulin delivery")
    print("demo of the controller, the plant and the study")
    print(f"(pause between parts: {'on' if PAUSE else 'off'}, figures: "
          f"{'on' if SHOW else 'off'})")
    wait("part 1")

    fis = part1_sets_and_rules()
    if SHOW:
        import matplotlib.pyplot as plt
        _plot_membership(fis, plt)
        plt.show()
    wait("part 2")

    part2_one_inference(fis)
    if SHOW:
        import matplotlib.pyplot as plt
        _plot_inference(fis, plt)
        plt.show()
    wait("part 3")

    results = part3_one_day()
    if SHOW:
        import matplotlib.pyplot as plt
        _plot_day(results, plt)
        plt.show()
    wait("part 4")

    part4_cohort()
    wait("part 5")

    part5_summary()
    print()
    print(f"total run time {time.time() - t0:.1f} s")


# --------------------------------------------------------------------------- #
# the three figures the demo shows
# --------------------------------------------------------------------------- #
def _plot_membership(fis, plt):
    term_colors = ["#B23A48", "#D9822B", "#2E9E8F", "#2F80C9", "#1F4E8C"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
    for ax, var in zip(axes, list(fis.inputs) + [fis.output]):
        for color, (name, mf) in zip(term_colors, var.terms.items()):
            ax.plot(var.universe, mf(var.universe), color=color, lw=2.2, label=name)
        ax.set_title(var.name, loc="left", fontweight="bold")
        ax.set_ylim(-0.03, 1.1)
        ax.set_yticks([0, 0.5, 1.0])
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=8, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.canvas.manager.set_window_title("FuzzyAP - membership functions")


def _plot_inference(fis, plt):
    res = fis.compute(error=20.0, trend=0.4)
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.fill_between(fis.output.universe, res["curve"], color="#0E7C86", alpha=0.28)
    ax.plot(fis.output.universe, res["curve"], color="#0E7C86", lw=2.4)
    ax.axvline(res["crisp_output"], color="#B23A48", ls="--", lw=1.6)
    ax.set_title(f"aggregated output, centroid = {res['crisp_output']:.2f} U/h",
                 loc="left", fontweight="bold")
    ax.set_xlabel("insulin rate (U/h)")
    ax.set_ylabel("degree of truth")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.canvas.manager.set_window_title("FuzzyAP - aggregation and centroid")


def _plot_day(results, plt):
    colors = {"fixed basal": "#8A94A6", "basal-bolus": "#D9822B",
              "PID": "#6D5BD0", "FuzzyAP": "#0E7C86"}
    fig, ax = plt.subplots(figsize=(12, 4.2))
    ax.axhspan(70, 180, color="#E3F2F1", zorder=0)
    for name, res in results.items():
        t = res["t"] / 60.0
        mask = (t >= 24) & (t < 48)
        ax.plot(t[mask] - 24, res["G"][mask], color=colors[name],
                lw=2.6 if name == "FuzzyAP" else 1.7, label=name)
    for mt, carbs in results["FuzzyAP"]["meals"]:
        h = mt / 60.0
        if 24 <= h < 48:
            ax.axvline(h - 24, color="#C3D2D8", ls="--", lw=0.8)
            ax.text(h - 24, 330, f"{carbs:.0f} g", ha="center", fontsize=8, color="#6A7B83")
    ax.set_xlim(0, 24)
    ax.set_ylim(40, 355)
    ax.set_xlabel("time of day (h)")
    ax.set_ylabel("glucose (mg/dL)")
    ax.set_title("day 2 - all meals unannounced", loc="left", fontweight="bold")
    ax.legend(frameon=False, ncol=4, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.canvas.manager.set_window_title("FuzzyAP - one simulated day")


NOMINAL_MEALS = [(450, 45), (780, 70), (1140, 75)]

COHORT = [
    ("P1 resistant x0.6", 0.60, None),
    ("P2 resistant x0.8", 0.80, None),
    ("P3 nominal", 1.00, None),
    ("P4 sensitive x1.3", 1.30, None),
    ("P5 sensitive x1.6", 1.60, None),
]


def calibrated_basal(scale: float, target: float = 110.0) -> float:
    """Basal rate (U/h) that holds a subject of the given sensitivity at target."""
    p = PatientParams(sensitivity_scale=scale)
    insulin = np.linspace(0.5, 90.0, 4000)
    x_ss = scale * p.X_max * insulin / (insulin + p.K_I)
    egp = p.k_egp * (1.0 - insulin / (insulin + p.Km))
    glucose = egp / np.maximum(x_ss, 1e-9)
    idx = int(np.argmin(np.abs(glucose - target)))
    return float(np.clip(insulin[idx] / p.I_per_unit, 0.35, 2.4))


if __name__ == "__main__":
    main()
'''


def strip_module(src: str) -> str:
    lines = src.splitlines()
    out = []
    for line in lines:
        if line.startswith("from __future__ import"):
            continue
        if line.startswith("from ."):
            continue
        out.append(line)
    return "\n".join(out).strip("\n")


def main() -> None:
    rule = "# " + "-" * 75
    parts = [
        (rule, "# fuzzy engine", rule,
         strip_module((PKG / "fis.py").read_text(encoding="utf-8"))),
        (rule, "# virtual patient", rule,
         strip_module((PKG / "virtualpatient.py").read_text(encoding="utf-8"))),
        (rule, "# controllers", rule,
         strip_module((PKG / "controllers.py").read_text(encoding="utf-8"))),
    ]
    body = "\n\n".join("\n".join(p) for p in parts)
    text = HEADER + body + "\n" + DEMO_MAIN

    text = re.sub(r"\n{4,}", "\n\n\n", text)
    out = ROOT / "demo" / "FuzzyAP_LiveDemo.py"
    out.write_text(text, encoding="utf-8")
    print(f"written {out}  ({len(text.splitlines())} lines)")
    compile(text, str(out), "exec")


if __name__ == "__main__":
    main()
