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

from __future__ import annotations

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
