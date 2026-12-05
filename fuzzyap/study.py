"""In-silico study definition and execution.

Produces the numbers used in the report:

  nominal   - one virtual subject, 3 days, 3 sensor/meal seeds
  cohort    - 5 virtual subjects spanning 0.6x-1.6x insulin sensitivity,
              controller settings tuned once on the nominal subject
  fault     - unannounced exercise stress test (optional)
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import numpy as np

from .controllers import BasalBolus, FixedBasal, FuzzyAP, PID
from .virtualpatient import PatientParams, Scenario, metrics, simulate

# --------------------------------------------------------------------------- #
# Study definition
# --------------------------------------------------------------------------- #
NOMINAL_SCENARIO = Scenario(
    name="nominal",
    meals=[(450, 45), (780, 70), (1140, 75)],   # 07:30 / 13:00 / 19:00
    days=3,
    seed=11,
    meal_jitter_min=20,
    meal_jitter_g=0.10,
)

NOMINAL_SEEDS = (11, 23, 37)

# (label, insulin-sensitivity scale, programmed basal U/h)
# Sensitivity scale multiplies the maximal insulin action.  The basal rate of
# each virtual subject is calibrated so that the subject sits at ~110 mg/dL
# on its own programmed basal (see calibrated_basal).
COHORT = [
    ("P1 resistant x0.6", 0.60, None),
    ("P2 resistant x0.8", 0.80, None),
    ("P3 nominal", 1.00, None),
    ("P4 sensitive x1.3", 1.30, None),
    ("P5 sensitive x1.6", 1.60, None),
]

COHORT_SEEDS = (11, 23)


def calibrated_basal(scale: float, target: float = 110.0) -> float:
    """Basal rate (U/h) that holds a subject of the given sensitivity at target."""
    from .virtualpatient import PatientParams

    p = PatientParams(sensitivity_scale=scale)
    insulin = np.linspace(0.5, 90.0, 4000)          # mU/L
    x_ss = scale * p.X_max * insulin / (insulin + p.K_I)
    egp = p.k_egp * (1.0 - insulin / (insulin + p.Km))
    glucose = egp / np.maximum(x_ss, 1e-9)
    idx = int(np.argmin(np.abs(glucose - target)))
    return float(np.clip(insulin[idx] / p.I_per_unit, 0.35, 2.4))


def arm_factories(basal: float = 1.0) -> Dict[str, Callable]:
    return {
        "Fixed basal": lambda: FixedBasal(basal=basal),
        "Basal-bolus": lambda: BasalBolus(basal=basal),
        "PID": lambda: PID(basal=basal),
        "FuzzyAP": lambda: FuzzyAP(basal=basal),
    }


# --------------------------------------------------------------------------- #
# Runners
# --------------------------------------------------------------------------- #
def run_nominal(seeds=NOMINAL_SEEDS) -> Dict[str, Dict[str, float]]:
    out: Dict[str, Dict[str, float]] = {}
    for name, factory in arm_factories().items():
        runs = [metrics(simulate(factory(), Scenario(
            name=NOMINAL_SCENARIO.name, meals=NOMINAL_SCENARIO.meals,
            days=NOMINAL_SCENARIO.days, seed=seed,
            meal_jitter_min=NOMINAL_SCENARIO.meal_jitter_min,
            meal_jitter_g=NOMINAL_SCENARIO.meal_jitter_g,
        ))) for seed in seeds]
        out[name] = {k: float(np.mean([r[k] for r in runs])) for k in runs[0]}
        out[name]["_sd"] = {k: float(np.std([r[k] for r in runs])) for k in runs[0]}
    return out


def run_cohort(seeds=COHORT_SEEDS) -> Dict[str, List[Dict[str, float]]]:
    """Fixed settings for every subject (robustness to inter-subject variability)."""
    out: Dict[str, List[Dict[str, float]]] = {}
    for _, scale, basal in COHORT:
        basal = basal or calibrated_basal(scale)
        params = PatientParams(sensitivity_scale=scale, basal_rate=basal)
        for name, factory in arm_factories(basal=basal).items():
            runs = [metrics(simulate(factory(), Scenario(
                name=NOMINAL_SCENARIO.name, meals=NOMINAL_SCENARIO.meals,
                days=NOMINAL_SCENARIO.days, seed=seed,
                meal_jitter_min=NOMINAL_SCENARIO.meal_jitter_min,
                meal_jitter_g=NOMINAL_SCENARIO.meal_jitter_g,
            ), params)) for seed in seeds]
            out.setdefault(name, []).append(
                {k: float(np.mean([r[k] for r in runs])) for k in runs[0]})
    return out


def run_scenario(controller, scenario: Scenario, params: PatientParams | None = None):
    return simulate(controller, scenario, params)


def save(results: dict, path: str | Path) -> None:
    Path(path).write_text(json.dumps(results, indent=2), encoding="utf-8")
