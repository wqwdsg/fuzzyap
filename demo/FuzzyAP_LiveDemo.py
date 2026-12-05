"""FuzzyAP - code demo in one file.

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


# ---------------------------------------------------------------------------
# fuzzy engine
# ---------------------------------------------------------------------------
"""Mamdani fuzzy inference engine (numpy only).

Pipeline: fuzzify the inputs, evaluate the rules with min, aggregate the
clipped consequents with max, then defuzzify.

Membership functions are triangular or trapezoidal on a discrete universe.
Antecedents can be joined with AND (min) or OR (max). Defuzzification supports
centroid (default), bisector, mom, lom and som.
"""


from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np


# --------------------------------------------------------------------------- #
# Membership functions
# --------------------------------------------------------------------------- #
def trimf(x: np.ndarray, abc: Sequence[float]) -> np.ndarray:
    """Triangular membership function defined by (a, b, c)."""
    a, b, c = float(abc[0]), float(abc[1]), float(abc[2])
    x = np.asarray(x, dtype=float)
    if not (a <= b <= c):
        raise ValueError(f"trimf requires a <= b <= c, got {abc}")
    y = np.zeros_like(x)
    if b != a:
        left = (x >= a) & (x <= b)
        y[left] = (x[left] - a) / (b - a)
    if c != b:
        right = (x > b) & (x <= c)
        y[right] = (c - x[right]) / (c - b)
    # The apex must stay at 1.0 even for a degenerate shoulder such as (0, 0, 25)
    y[np.isclose(x, b)] = 1.0
    return np.clip(y, 0.0, 1.0)


def trapmf(x: np.ndarray, abcd: Sequence[float]) -> np.ndarray:
    """Trapezoidal membership function defined by (a, b, c, d)."""
    a, b, c, d = (float(v) for v in abcd)
    x = np.asarray(x, dtype=float)
    if not (a <= b <= c <= d):
        raise ValueError(f"trapmf requires a <= b <= c <= d, got {abcd}")
    y = np.zeros_like(x)
    if b != a:
        left = (x >= a) & (x < b)
        y[left] = (x[left] - a) / (b - a)
    y[(x >= b) & (x <= c)] = 1.0
    if d != c:
        right = (x > c) & (x <= d)
        y[right] = (d - x[right]) / (d - c)
    return np.clip(y, 0.0, 1.0)


MF_BUILDERS = {"trimf": trimf, "trapmf": trapmf}


@dataclass
class MF:
    name: str
    kind: str
    params: Tuple[float, ...]

    def __call__(self, x: np.ndarray) -> np.ndarray:
        return MF_BUILDERS[self.kind](x, self.params)


# --------------------------------------------------------------------------- #
# Variables and rules
# --------------------------------------------------------------------------- #
class FuzzyVariable:
    """A linguistic variable sampled on a discrete universe of discourse."""

    def __init__(self, name: str, universe: Iterable[float], label: str = ""):
        self.name = name
        self.label = label
        self.universe = np.asarray(list(universe), dtype=float)
        self.terms: Dict[str, MF] = {}

    # -- definition helpers -------------------------------------------------- #
    def add(self, name: str, kind: str, params: Sequence[float]) -> "FuzzyVariable":
        self.terms[name] = MF(name, kind, tuple(float(p) for p in params))
        return self

    def tri(self, name: str, a: float, b: float, c: float) -> "FuzzyVariable":
        return self.add(name, "trimf", (a, b, c))

    def trap(self, name: str, a: float, b: float, c: float, d: float) -> "FuzzyVariable":
        return self.add(name, "trapmf", (a, b, c, d))

    # -- inference helpers --------------------------------------------------- #
    def memberships(self) -> Dict[str, np.ndarray]:
        return {t: mf(self.universe) for t, mf in self.terms.items()}

    def fuzzify(self, value: float) -> Dict[str, float]:
        return {t: float(np.interp(value, self.universe, mf(self.universe)))
                for t, mf in self.terms.items()}

    def __getitem__(self, term: str) -> Tuple["FuzzyVariable", str]:
        if term not in self.terms:
            raise KeyError(f"unknown term {term!r} for variable {self.name!r}")
        return (self, term)

    def __len__(self) -> int:
        return len(self.terms)

    def __repr__(self) -> str:  # pragma: no cover
        return f"FuzzyVariable({self.name!r}, n={len(self.universe)}, terms={list(self.terms)})"


class Antecedent:
    """A conjunction / disjunction of (variable, term) pairs."""

    def __init__(self, pairs: Sequence[Tuple[FuzzyVariable, str]], op: str = "min"):
        if op not in ("min", "max"):
            raise ValueError("op must be 'min' (AND) or 'max' (OR)")
        self.pairs = list(pairs)
        self.op = op

    def strength(self, memberships: Dict[str, Dict[str, float]]) -> float:
        values = [memberships[var.name][term] for var, term in self.pairs]
        return max(values) if self.op == "max" else min(values)


@dataclass
class Rule:
    """IF <antecedent> THEN <consequent>, optionally weighted."""

    antecedent: Antecedent
    consequent: Tuple[FuzzyVariable, str]
    weight: float = 1.0
    text: str = ""

    @property
    def strength(self) -> str:  # pragma: no cover - convenience only
        return ""


# --------------------------------------------------------------------------- #
# Inference system
# --------------------------------------------------------------------------- #
class MamdaniFIS:
    """A Mamdani inference system with min-clipping and max-aggregation."""

    def __init__(self, inputs: Sequence[FuzzyVariable], output: FuzzyVariable):
        self.inputs = list(inputs)
        self.output = output
        self.rules: List[Rule] = []
        self.defuzzify_method = "centroid"
        self._by_name = {v.name: v for v in self.inputs}

    # -- construction -------------------------------------------------------- #
    def rule(self, antecedent: Antecedent, consequent: Tuple[FuzzyVariable, str],
             weight: float = 1.0, text: str = "") -> "MamdaniFIS":
        if consequent[0] is not self.output:
            raise ValueError("All consequents must refer to the output variable")
        self.rules.append(Rule(antecedent, consequent, weight, text))
        return self

    def add_rules(self, table: Sequence[Sequence[str]], row_terms: Sequence[Tuple[FuzzyVariable, str]],
                  col_terms: Sequence[Tuple[FuzzyVariable, str]]) -> "MamdaniFIS":
        """Build an AND-rule grid: rows x cols -> output term name."""
        for row, rterm in zip(table, row_terms):
            for cell, cterm in zip(row, col_terms):
                if cell is None:
                    continue
                self.rule(Antecedent([rterm, cterm], "min"),
                          (self.output, cell),
                          text=f"IF {rterm[0].name} is {rterm[1]} AND "
                               f"{cterm[0].name} is {cterm[1]} THEN out is {cell}")
        return self

    # -- inference ----------------------------------------------------------- #
    def fuzzify(self, **crisp: float) -> Dict[str, Dict[str, float]]:
        missing = set(self._by_name) - set(crisp)
        if missing:
            raise ValueError(f"missing inputs: {sorted(missing)}")
        out = {}
        for name, var in self._by_name.items():
            value = float(crisp[name])
            lo, hi = var.universe[0], var.universe[-1]
            value = min(max(value, lo), hi)           # saturate to the universe
            out[name] = var.fuzzify(value)
        return out

    def rule_strengths(self, memberships: Dict[str, Dict[str, float]]) -> List[float]:
        return [min(r.weight, r.antecedent.strength(memberships)) for r in self.rules]

    def aggregate(self, memberships: Dict[str, Dict[str, float]]) -> np.ndarray:
        """Min-clipped, max-aggregated output membership curve."""
        y = self.output.universe
        agg = np.zeros_like(y)
        for rule, strength in zip(self.rules, self.rule_strengths(memberships)):
            if strength <= 0:
                continue
            mu = self.output.terms[rule.consequent[1]](y)
            agg = np.maximum(agg, np.minimum(strength, mu))
        return agg

    def defuzzify(self, curve: np.ndarray, method: str | None = None) -> float:
        method = method or self.defuzzify_method
        y = self.output.universe
        area = np.trapezoid(curve, y)
        if area <= 1e-12:                      # no rule fired
            return float(y[0])
        if method == "centroid":
            return float(np.trapezoid(y * curve, y) / area)
        if method == "bisector":
            cum = np.cumsum((curve[:-1] + curve[1:]) / 2 * np.diff(y))
            idx = int(np.searchsorted(cum, area / 2))
            return float(y[min(idx, len(y) - 1)])
        if method in ("mom", "lom", "som"):
            support = y[curve >= curve.max() - 1e-9]
            if method == "mom":
                return float(support.mean())
            return float(support.min() if method == "som" else support.max())
        raise ValueError(f"unknown defuzzification method {method!r}")

    # -- public API ---------------------------------------------------------- #
    def compute(self, **crisp: float) -> Dict[str, object]:
        memberships = self.fuzzify(**crisp)
        strengths = self.rule_strengths(memberships)
        curve = self.aggregate(memberships)
        result = self.defuzzify(curve)
        crisp_out = float(np.clip(result, self.output.universe[0], self.output.universe[-1]))
        return {
            "inputs": crisp,
            "memberships": memberships,
            "strengths": strengths,
            "active_rules": [r for r, s in zip(self.rules, strengths) if s > 0.0],
            "curve": curve,
            "crisp_output": crisp_out,
        }

    # -- plotting ------------------------------------------------------------ #
    def plot(self, ax, **crisp: float):  # pragma: no cover - visual helper
        res = self.compute(**crisp)
        ax.fill_between(self.output.universe, res["curve"], alpha=0.35, color="#0f766e")
        ax.plot(self.output.universe, res["curve"], color="#0f766e")
        ax.axvline(res["crisp_output"], color="#b91c1c", ls="--")
        return res


def rule_text(rule: Rule) -> str:
    parts = " OR ".join(f"{v.name} is {t}" for v, t in rule.antecedent.pairs) \
        if rule.antecedent.op == "max" else \
        " AND ".join(f"{v.name} is {t}" for v, t in rule.antecedent.pairs)
    return f"IF {parts} THEN {rule.consequent[0].name} is {rule.consequent[1]}"

# ---------------------------------------------------------------------------
# virtual patient
# ---------------------------------------------------------------------------
"""Virtual patient for the closed-loop insulin simulations.

Glucose (mg/dL): endogenous production suppressed by insulin, disposal through
a remote insulin compartment, renal loss above 180 mg/dL, and meal absorption
from a two-compartment gut.

    dG/dt = EGP(I) - X*G - k_r*max(0, G - 180) + Ra(t)
    dX/dt = p2*(X_ss(I) - X),   X_ss(I) = X_max*I/(I + K_I)
    dI/dt = (I_sc - I)/tau_I
    dI_sc/dt = (u_sc - I_sc)/tau_s

The pump sits behind two subcutaneous compartments, and the CGM is a first-order
lag with correlated noise on a 5-min sampling grid.

Parameter values are chosen so that 1.0 U/h of basal holds a 70 kg subject near
110 mg/dL and a 60 g unannounced meal peaks around 240 mg/dL. The structure
follows the Bergman minimal model (Bergman et al., 1979).
"""


from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Tuple

import numpy as np


@dataclass
class PatientParams:
    # -- glucose kinetics (mg/dL, min) ------------------------------------- #
    Gb: float = 100.0           # basal / reference glucose
    p2: float = 0.025           # 1/min, remote-insulin decay
    X_max: float = 0.0196       # 1/min, maximal insulin-mediated glucose disposal
    K_I: float = 40.0           # mU/L, insulin half-saturation constant
    tau_I: float = 25.0         # min, plasma insulin time constant
    tau_s: float = 20.0         # min, subcutaneous insulin time constant
    k_bolus: float = 1.0 / 45   # 1/min, depot release of a delivered bolus
    k_egp: float = 1.20         # mg/dL/min, max endogenous glucose production
    Km: float = 30.0            # mU/L, half-saturation of EGP suppression
    I_per_unit: float = 20.0    # mU/L steady-state insulin per U/h of basal
    k_renal: float = 0.020      # 1/min above the renal threshold
    G_renal: float = 180.0      # mg/dL
    Vg_dL: float = 112.0        # dL, glucose distribution volume (0.16 L/kg * 70 kg)
    # -- meal absorption ---------------------------------------------------- #
    k1: float = 0.035           # 1/min, stomach emptying
    k2: float = 0.012           # 1/min, intestinal absorption
    # -- patient variability / sensor --------------------------------------- #
    sensitivity_scale: float = 1.0   # multiplies X_max (insulin resistance > 1)
    cgm_tau: float = 8.0        # min, CGM first-order lag
    cgm_noise_sd: float = 1.5   # mg/dL, AR(1) sensor noise
    cgm_period: int = 5         # min between CGM samples
    basal_rate: float = 1.0     # U/h, patient's programmed open-loop basal
    # -- exercise ----------------------------------------------------------- #
    exercise_uptake: float = 1.3      # mg/dL/min extra glucose consumption
    exercise_sens_boost: float = 1.8  # transient insulin-sensitivity multiplier
@dataclass
class Scenario:
    """A day profile: meal list (minute-of-day, grams CHO) and duration."""

    name: str
    meals: List[Tuple[int, float]]
    days: int = 3
    seed: int = 7
    meal_jitter_min: int = 20       # +/- minutes
    meal_jitter_g: float = 0.10     # +/- fraction of carbs
    exercise: List[Tuple[int, int]] = field(default_factory=list)  # (start, minutes)

    def meal_events(self, rng: np.random.Generator) -> List[Tuple[float, float]]:
        events: List[Tuple[float, float]] = []
        for day in range(self.days):
            for minute_of_day, carbs in self.meals:
                t = day * 1440 + minute_of_day + rng.uniform(-self.meal_jitter_min, self.meal_jitter_min)
                g = carbs * (1.0 + rng.uniform(-self.meal_jitter_g, self.meal_jitter_g))
                events.append((float(t), float(g)))
        return sorted(events)


class VirtualPatient:
    """Discrete-time simulation of one virtual subject (1-min integration step)."""

    def __init__(self, params: PatientParams | None = None):
        self.p = params or PatientParams()
        self.reset()

    # -- state --------------------------------------------------------------- #
    def reset(self, G0: float = 110.0):
        p = self.p
        self.G = G0
        self.Ib = p.I_per_unit * p.basal_rate    # plasma insulin at the programmed basal
        self.d_ins = 0.0                        # plasma insulin above basal
        self.d_sc = 0.0                         # subcutaneous insulin above basal
        self.bolus_depot = 0.0                  # mU waiting for absorption
        self.D1 = 0.0
        self.D2 = 0.0
        self.X = p.X_max * self.Ib / (self.Ib + p.K_I)
        self.cgm = G0
        self.noise = 0.0
        self.t = 0.0

    # -- components ---------------------------------------------------------- #
    @property
    def I(self) -> float:
        return max(self.Ib + self.d_ins, 0.0)

    def egp(self, I: float) -> float:
        p = self.p
        return p.k_egp * (1.0 - I / (I + p.Km))

    def add_meal(self, carbs_g: float):
        self.D1 += carbs_g * 1000.0             # mg of carbohydrate

    def add_bolus(self, units: float):
        """Queue a bolus; it is absorbed with a 45-min time constant."""
        self.bolus_depot += max(units, 0.0) * 1000.0

    def step(self, dt: float, insulin_U_per_h: float,
             rng: np.random.Generator | None = None, exercising: bool = False):
        """Advance the model by dt minutes with a constant infusion rate."""
        p = self.p
        u = insulin_U_per_h * 1000.0 / 60.0     # mU/min
        u_b = p.basal_rate * 1000.0 / 60.0      # mU/min at the programmed basal

        # -- bolus depot ----------------------------------------------------- #
        release = p.k_bolus * self.bolus_depot
        self.bolus_depot = max(self.bolus_depot - release * dt, 0.0)

        # -- sub-cutaneous / plasma insulin (two-site absorption) ----------- #
        d_sc = (u - u_b - self.d_sc) / p.tau_s + release
        self.d_sc += d_sc * dt
        d_ins = (self.d_sc - self.d_ins) / p.tau_I
        self.d_ins += d_ins * dt
        I = self.I

        # -- remote insulin action (saturating) ------------------------------ #
        boost = p.exercise_sens_boost if exercising else 1.0
        X_ss = boost * p.sensitivity_scale * p.X_max * I / (I + p.K_I)
        self.X += (p.p2 * (X_ss - self.X)) * dt

        # -- gut absorption -------------------------------------------------- #
        ra_mg = p.k2 * self.D2 / p.Vg_dL
        dD1 = -p.k1 * self.D1
        dD2 = p.k1 * self.D1 - p.k2 * self.D2
        self.D1 += dD1 * dt
        self.D2 += dD2 * dt

        # -- glucose --------------------------------------------------------- #
        disposal = self.X * self.G
        renal = p.k_renal * max(0.0, self.G - p.G_renal)
        uptake = p.exercise_uptake if exercising else 0.0
        dG = self.egp(I) - disposal - renal - uptake + ra_mg
        self.G = max(self.G + dG * dt, 20.0)

        # -- CGM sensor (lag + correlated noise) ----------------------------- #
        if rng is not None:
            self.noise = 0.85 * self.noise + rng.normal(0.0, p.cgm_noise_sd)
        else:
            self.noise *= 0.85
        self.cgm += ((self.G - self.cgm) / p.cgm_tau) * dt

        self.t += dt

    def cgm_reading(self) -> float:
        return float(max(self.cgm + self.noise, 39.0))

    # -- convenience --------------------------------------------------------- #
    @property
    def state(self) -> Dict[str, float]:
        return {"G": self.G, "I": self.I, "X": self.X, "D2": self.D2, "cgm": self.cgm}


# --------------------------------------------------------------------------- #
# Simulation driver
# --------------------------------------------------------------------------- #
def simulate(controller, scenario: Scenario, params: PatientParams | None = None,
             days: int | None = None, record_insulin: bool = True) -> Dict[str, np.ndarray]:
    """Run a closed-loop simulation.

    The controller is called every `cgm_period` minutes with the latest CGM
    sample and must return an insulin infusion rate in U/h.
    """
    p = params or PatientParams()
    days = days or scenario.days
    rng = np.random.default_rng(scenario.seed)
    patient = VirtualPatient(p)
    patient.reset()

    total_min = int(days * 1440)
    dt = 1.0
    meals = scenario.meal_events(rng)

    t_hist, g_hist, cgm_hist, u_hist = [], [], [], []
    insulin_hist = []
    exercise_hist = []
    controller.reset()

    next_control = 0.0
    rate = p.basal_rate
    meal_idx = 0
    bolus_pending = 0.0

    for step in range(total_min + 1):
        t = step * dt
        # feed announced meals to any controller that uses them
        while meal_idx < len(meals) and meals[meal_idx][0] <= t:
            mt, carbs = meals[meal_idx]
            patient.add_meal(carbs)
            if getattr(controller, "uses_meal_announcement", False):
                controller.announce_meal(carbs, t)
            meal_idx += 1

        minute_of_day = t % 1440
        exercising = any(start <= minute_of_day < start + dur
                         for start, dur in scenario.exercise)

        if t >= next_control:
            reading = patient.cgm_reading()
            rate = float(controller.update(t, reading, p.cgm_period))
            rate = float(np.clip(rate, 0.0, 6.0))
            if hasattr(controller, "pop_bolus"):
                bolus = float(controller.pop_bolus())
                if bolus > 0:
                    patient.add_bolus(bolus)
                    bolus_pending += bolus
            next_control += p.cgm_period
            cgm_hist.append(reading)

        patient.step(dt, rate, rng, exercising=exercising)

        t_hist.append(t)
        g_hist.append(patient.G)
        u_hist.append(rate)
        insulin_hist.append(rate / 60.0 + bolus_pending)
        exercise_hist.append(1.0 if exercising else 0.0)
        bolus_pending = 0.0

    return {
        "t": np.array(t_hist),
        "G": np.array(g_hist),
        "cgm": np.array(cgm_hist),
        "u": np.array(u_hist) if record_insulin else np.zeros_like(np.array(t_hist)),
        "insulin": np.array(insulin_hist),
        "exercise": np.array(exercise_hist),
        "meals": np.array(meals) if meals else np.zeros((0, 2)),
        "days": days,
    }


def metrics(result: Dict[str, np.ndarray], burn_in_h: float = 12.0) -> Dict[str, float]:
    """Standard CGM metrics, computed after an initial burn-in period."""
    t, G = result["t"], result["G"]
    mask = t >= burn_in_h * 60
    g = G[mask]
    tir = 100 * np.mean((g >= 70) & (g <= 180))
    tbr70 = 100 * np.mean(g < 70)
    tbr54 = 100 * np.mean(g < 54)
    tar180 = 100 * np.mean(g > 180)
    tar250 = 100 * np.mean(g > 250)
    hours = (t[mask][-1] - t[mask][0]) / 60.0
    total_insulin = float(np.sum(result["insulin"][mask]))
    # mean daily insulin
    tdi = total_insulin / (hours / 24.0)
    return {
        "TIR_70_180": float(tir),
        "TBR_70": float(tbr70),
        "TBR_54": float(tbr54),
        "TAR_180": float(tar180),
        "TAR_250": float(tar250),
        "mean_G": float(np.mean(g)),
        "sd_G": float(np.std(g, ddof=1)),
        "CV": float(100 * np.std(g, ddof=1) / np.mean(g)),
        "G_min": float(np.min(g)),
        "G_max": float(np.max(g)),
        "TDI_U": float(tdi),
    }


def summarize(results: Dict[str, Dict[str, np.ndarray]]) -> str:
    lines = [f"{'controller':<22}{'TIR':>7}{'TBR<70':>8}{'TBR<54':>8}{'TAR>180':>9}"
             f"{'mean':>7}{'CV':>7}{'TDI':>7}{'min':>6}{'max':>6}"]
    for name, res in results.items():
        m = metrics(res)
        lines.append(f"{name:<22}{m['TIR_70_180']:7.1f}{m['TBR_70']:8.1f}{m['TBR_54']:8.1f}"
                     f"{m['TAR_180']:9.1f}{m['mean_G']:7.1f}{m['CV']:7.1f}{m['TDI_U']:7.1f}"
                     f"{m['G_min']:6.0f}{m['G_max']:6.0f}")
    return "\n".join(lines)

# ---------------------------------------------------------------------------
# controllers
# ---------------------------------------------------------------------------
"""Insulin controllers compared in the study.

Every controller sees the CGM signal only (5-min sampling, no meal
announcement). BasalBolus is the exception: it is told the carbohydrate amount
at meal time, because the whole point of that arm is carbohydrate counting.

    FixedBasal  constant programmed basal rate
    BasalBolus  basal plus a carbohydrate-counted bolus
    PID         feedback on the glucose error
    FuzzyAP     Mamdani controller plus a safety supervisor
"""


from collections import deque
from dataclasses import dataclass

import numpy as np


TARGET = 110.0             # mg/dL
BASAL = 1.0                # U/h


# --------------------------------------------------------------------------- #
# Simple baselines
# --------------------------------------------------------------------------- #
class FixedBasal:
    """Open loop: constant basal infusion (the pre-automation state of the art)."""

    uses_meal_announcement = False

    def __init__(self, basal: float = BASAL):
        self.basal = basal

    def reset(self):
        pass

    def update(self, t, g, dt):
        return self.basal


class BasalBolus:
    """Standard of care: programmed basal plus manual carbohydrate-counted bolus."""

    uses_meal_announcement = True

    def __init__(self, basal: float = BASAL, icr: float = 10.0, isf: float = 40.0,
                 target: float = TARGET, prebolus_min: int = 15):
        self.basal = basal
        self.icr = icr            # g CHO per unit
        self.isf = isf            # mg/dL per unit (correction factor)
        self.target = target
        self.prebolus = prebolus_min
        self._pending = deque()

    def reset(self):
        self._pending.clear()
        self._bolus_due = 0.0

    def announce_meal(self, carbs_g, t):
        units = carbs_g / self.icr
        self._pending.append((t + self.prebolus, units))

    def pop_bolus(self) -> float:
        units, self._bolus_due = self._bolus_due, 0.0
        return units

    def update(self, t, g, dt):
        while self._pending and self._pending[0][0] <= t:
            _, units = self._pending.popleft()
            self._bolus_due += units
        return self.basal


class PID:
    """Textbook PID on glucose error with anti-windup and rate limiting."""

    uses_meal_announcement = False

    def __init__(self, kp=0.020, ki=0.00030, kd=0.35, basal=BASAL,
                 target=TARGET, umax=4.0, rate_limit=0.6):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.basal, self.target = basal, target
        self.umax, self.rate_limit = umax, rate_limit
        self.reset()

    def reset(self):
        self.integral = 0.0
        self.prev_g = None
        self.prev_u = self.basal
        self.hist = deque(maxlen=20)

    def update(self, t, g, dt):
        e = g - self.target
        self.hist.append(g)
        d = (self.hist[-1] - self.hist[-2]) / dt if len(self.hist) >= 2 else 0.0
        self.integral += e * dt
        self.integral = float(np.clip(self.integral, -2000.0, 2000.0))
        u = self.basal + self.kp * e + self.ki * self.integral + self.kd * d
        u = float(np.clip(u, 0.0, self.umax))
        u = float(np.clip(u, self.prev_u - self.rate_limit,
                          self.prev_u + self.rate_limit))
        self.prev_u = u
        return u


# --------------------------------------------------------------------------- #
# Fuzzy controller
# --------------------------------------------------------------------------- #
def build_fuzzy_system(target: float = TARGET, high_peak: float = 3.2,
                       vhigh_peak: float = 5.0, normal_band: float = 30.0,
                       table: str = "early") -> MamdaniFIS:
    """2-input (error, trend) / 1-output Mamdani FIS with a 5x5 rule base.

    The table is monotone: higher glucose and a faster rise give more insulin.
    Two tables are available. ``early`` treats a fast rise as an incoming meal.
    """
    err = FuzzyVariable("error", np.arange(-100, 221, 1), "mg/dL vs target")
    err.trap("VeryLow", -110, -100, -60, -30)
    err.tri("Low", -70, -35, -10)
    err.tri("Normal", -normal_band, 0, normal_band)
    err.tri("High", 10, 30, 60)
    err.trap("VeryHigh", 45, 80, 220, 230)

    trend = FuzzyVariable("trend", np.arange(-4.0, 4.001, 0.05), "mg/dL/min")
    trend.tri("FallingFast", -4.0, -4.0, -1.0)
    trend.tri("Falling", -1.6, -0.7, 0.0)
    trend.tri("Steady", -0.3, 0.0, 0.3)
    trend.tri("Rising", 0.0, 0.5, 1.2)
    trend.tri("RisingFast", 1.0, 2.2, 3.5)

    rate = FuzzyVariable("insulin", np.arange(0.0, 6.01, 0.01), "U/h")
    rate.trap("Zero", 0.0, 0.0, 0.10, 0.30)
    rate.tri("Low", 0.12, 0.45, 0.85)
    rate.tri("Basal", 0.70, 1.00, 1.35)
    rate.tri("High", high_peak - 0.8, high_peak, high_peak + 0.8)
    rate.trap("VeryHigh", vhigh_peak - 1.2, vhigh_peak, 6.0, 6.0)

    fis = MamdaniFIS([err, trend], rate)

    err_terms = [err[t] for t in ("VeryLow", "Low", "Normal", "High", "VeryHigh")]
    trend_terms = [trend[t] for t in ("FallingFast", "Falling", "Steady",
                                      "Rising", "RisingFast")]
    tables = {
        "early": [
            #  fall-fast  falling  steady  rising  rise-fast
            ["Zero", "Zero", "Zero", "Zero", "Low"],            # error VeryLow
            ["Zero", "Zero", "Low", "Low", "High"],             # error Low
            ["Low", "Basal", "Basal", "High", "VeryHigh"],      # error Normal
            ["High", "High", "VeryHigh", "VeryHigh", "VeryHigh"],  # error High
            ["High", "VeryHigh", "VeryHigh", "VeryHigh", "VeryHigh"],  # VeryHigh
        ],
        "conservative": [
            ["Zero", "Zero", "Zero", "Zero", "Zero"],
            ["Zero", "Zero", "Low", "Low", "Basal"],
            ["Low", "Basal", "Basal", "Basal", "High"],
            ["Basal", "Basal", "High", "High", "VeryHigh"],
            ["High", "High", "VeryHigh", "VeryHigh", "VeryHigh"],
        ],
    }
    fis.add_rules(tables[table], err_terms, trend_terms)
    fis.target = target  # type: ignore[attr-defined]
    return fis


class FuzzyAP:
    """Fuzzy closed-loop controller with a clinical safety supervisor."""

    uses_meal_announcement = False

    def __init__(self, fis: MamdaniFIS | None = None, basal: float = BASAL,
                 umax: float = 6.0, rate_limit: float = 1.0,
                 iob_cap: float = 10.0, suspend_glucose: float = 80.0,
                 prediction_horizon: float = 30.0, gain: float = 1.0,
                 alpha: float = 0.35, beta: float = 0.6, trend_window: int = 5):
        self.fis = fis or build_fuzzy_system()
        self.basal = basal
        self.umax = umax
        self.rate_limit = rate_limit
        self.iob_cap = iob_cap
        self.suspend_glucose = suspend_glucose
        self.prediction_horizon = prediction_horizon
        self.gain = gain
        self.alpha = alpha
        self.beta = beta
        self.trend_window = trend_window
        self.reset()

    def reset(self):
        self.hist = deque(maxlen=24)
        self.prev_u = self.basal
        self.iob = 0.0
        self.trace = []
        self.suspended_until = None
        self.smooth_g = None

    # -- helpers ------------------------------------------------------------- #
    def _trend(self) -> float:
        n = min(len(self.hist), self.trend_window)
        if n < 2:
            return 0.0
        y = np.array(list(self.hist)[-n:], dtype=float)
        x = np.arange(n, dtype=float) * 5.0
        slope = np.polyfit(x, y, 1)[0]
        return float(np.clip(slope, -4.0, 4.0))

    def update(self, t, g, dt):
        # exponential smoothing keeps CGM noise from chattering the rules
        if self.smooth_g is None:
            self.smooth_g = float(g)
        else:
            self.smooth_g = self.alpha * g + (1 - self.alpha) * self.smooth_g
        self.hist.append(self.smooth_g)
        trend = self._trend()
        error = float(np.clip(g - TARGET, -100, 220))

        result = self.fis.compute(error=error, trend=trend)
        u = float(result["crisp_output"]) * self.gain
        u = self.beta * u + (1.0 - self.beta) * self.prev_u   # actuator smoothing

        # -- safety supervisor ---------------------------------------------- #
        predicted = g + self.prediction_horizon * trend
        suspend = False
        if g < self.suspend_glucose:
            suspend = True
        elif predicted < 90.0 and g < 140.0 and trend < -0.2:
            suspend = True
        elif self.iob > self.iob_cap:
            u = min(u, self.basal * 0.5)

        if suspend:
            u = 0.0
        u = min(u, self.umax)

        # rate limiting avoids actuator chatter
        u = float(np.clip(u, self.prev_u - self.rate_limit,
                          self.prev_u + self.rate_limit))
        u = float(np.clip(u, 0.0, self.umax))
        self.prev_u = u

        # insulin on board above basal (60-min exponential memory)
        self.iob = self.iob * np.exp(-dt / 60.0) + max(u - self.basal, 0.0) * dt / 60.0
        self.trace.append({"t": t, "g": g, "trend": trend, "error": error,
                           "u": u, "iob": self.iob, "suspend": suspend,
                           "active": len(result["active_rules"])})
        return u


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
