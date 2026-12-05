"""Insulin controllers compared in the study.

Every controller sees the CGM signal only (5-min sampling, no meal
announcement). BasalBolus is the exception: it is told the carbohydrate amount
at meal time, because the whole point of that arm is carbohydrate counting.

    FixedBasal  constant programmed basal rate
    BasalBolus  basal plus a carbohydrate-counted bolus
    PID         feedback on the glucose error
    FuzzyAP     Mamdani controller plus a safety supervisor
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np

from .fis import Antecedent, FuzzyVariable, MamdaniFIS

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
