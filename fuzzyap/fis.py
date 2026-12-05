"""Mamdani fuzzy inference engine (numpy only).

Pipeline: fuzzify the inputs, evaluate the rules with min, aggregate the
clipped consequents with max, then defuzzify.

Membership functions are triangular or trapezoidal on a discrete universe.
Antecedents can be joined with AND (min) or OR (max). Defuzzification supports
centroid (default), bisector, mom, lom and som.
"""

from __future__ import annotations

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
