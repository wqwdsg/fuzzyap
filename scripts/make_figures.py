"""Generate all figures for the report deck (v2, publication style)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fuzzyap.controllers import build_fuzzy_system

FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
RES = ROOT / "results"

C = {
    "fuzzy": "#0E7C86",
    "pid": "#6D5BD0",
    "bb": "#D9822B",
    "fb": "#8A94A6",
    "ink": "#12303A",
    "grid": "#DCE4E8",
    "band": "#E3F2F1",
    "low": "#B23A48",
}
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": "#A9B8BF",
    "axes.labelcolor": C["ink"],
    "text.color": C["ink"],
    "xtick.color": "#4A6068",
    "ytick.color": "#4A6068",
    "axes.titlesize": 12.5,
    "legend.frameon": False,
    "savefig.facecolor": "white",
})


def style(ax, grid_axis="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=C["grid"], lw=0.8)
        ax.set_axisbelow(True)


TERM_COLORS = ["#B23A48", "#D9822B", "#2E9E8F", "#2F80C9", "#1F4E8C"]

fis = build_fuzzy_system()
err, trend, rate = fis.inputs[0], fis.inputs[1], fis.output

# ------------------------------------------------------------------ 1 MFs --- #
panels = [
    (err, "Glucose error", "error (mg/dL)", (-100, 220),
     ["VeryLow", "Low", "Normal", "High", "VeryHigh"]),
    (trend, "Glucose trend", "trend (mg/dL/min)", (-4, 4),
     ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]),
    (rate, "Insulin rate (output)", "U/h", (0, 6),
     ["Zero", "Low", "Basal", "High", "VeryHigh"]),
]
fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.1))
for ax, (var, title, xlabel, xlim, terms) in zip(axes, panels):
    for name, color in zip(terms, TERM_COLORS):
        ax.plot(var.universe, var.terms[name](var.universe), color=color, lw=2.3)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylim(-0.04, 1.16)
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_xlim(*xlim)
    ax.set_xlabel(xlabel)
    style(ax)
    ax.legend(terms, loc="upper center", bbox_to_anchor=(0.5, -0.24),
              ncol=2, fontsize=8.5, columnspacing=1.1, handlelength=1.4)
fig.subplots_adjust(left=0.06, right=0.985, top=0.90, bottom=0.36, wspace=0.22)
fig.savefig(FIG / "fig_membership.png", dpi=220)
plt.close(fig)

# ------------------------------------------------------------ 2 inference --- #
G, GTREND = 130.0, 0.4
err_val = G - 110.0
res = fis.compute(error=err_val, trend=GTREND)
mu_err, mu_tr = res["memberships"]["error"], res["memberships"]["trend"]

fig = plt.figure(figsize=(12.6, 3.9))
gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 1.12], wspace=0.26)

ax = fig.add_subplot(gs[0, 0])
for name, color in zip(panels[0][4], TERM_COLORS):
    ax.plot(err.universe, err.terms[name](err.universe), color=color, lw=1.8, alpha=0.6)
ax.axvline(err_val, color=C["ink"], lw=1.5, ls="--")
ax.plot([err_val], [max(mu_err.values())], "o", ms=8, color=C["ink"], zorder=5)
ax.text(0.98, 0.06, f"error = {err_val:+.0f} mg/dL\n"
                    f"$\\mu$(Normal)={mu_err['Normal']:.2f}   "
                    f"$\\mu$(High)={mu_err['High']:.2f}",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=9.5,
        bbox=dict(facecolor="white", edgecolor="#D5E0E4", boxstyle="round,pad=0.35"))
ax.set_title("1  Fuzzify the error", loc="left", fontweight="bold")
ax.set_xlim(-100, 220); ax.set_ylim(-0.04, 1.12)
ax.set_xlabel("glucose error (mg/dL)"); ax.set_ylabel("degree of truth")
style(ax)

ax = fig.add_subplot(gs[0, 1])
for name, color in zip(panels[1][4], TERM_COLORS):
    ax.plot(trend.universe, trend.terms[name](trend.universe), color=color, lw=1.8, alpha=0.6)
ax.axvline(GTREND, color=C["ink"], lw=1.5, ls="--")
ax.plot([GTREND], [mu_tr["Rising"]], "o", ms=8, color=C["ink"], zorder=5)
ax.text(0.98, 0.06, f"trend = {GTREND:+.1f} mg/dL/min\n"
                    f"$\\mu$(Rising) = {mu_tr['Rising']:.2f}",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=9.5,
        bbox=dict(facecolor="white", edgecolor="#D5E0E4", boxstyle="round,pad=0.35"))
ax.set_title("2  Fuzzify the trend", loc="left", fontweight="bold")
ax.set_xlim(-4, 4); ax.set_ylim(-0.04, 1.12)
ax.set_xlabel("trend (mg/dL/min)")
style(ax)

ax = fig.add_subplot(gs[0, 2])
ax.fill_between(rate.universe, res["curve"], color=C["fuzzy"], alpha=0.22, lw=0)
ax.plot(rate.universe, res["curve"], color=C["fuzzy"], lw=2.2)
ax.axvline(res["crisp_output"], color=C["low"], lw=1.6, ls="--")
ax.annotate(f"centroid  {res['crisp_output']:.2f} U/h",
            (res["crisp_output"], 0.60), xytext=(-150, 30), textcoords="offset points",
            fontsize=10.5, color=C["low"], fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=C["low"], lw=1.0))
ax.set_title("3  Aggregate rules, then defuzzify", loc="left", fontweight="bold")
ax.set_xlim(0, 6); ax.set_ylim(-0.04, 1.08)
ax.set_xlabel("insulin rate (U/h)"); ax.set_ylabel("degree of truth")
style(ax)

fig.subplots_adjust(left=0.055, right=0.99, top=0.86, bottom=0.17)
fig.savefig(FIG / "fig_inference.png", dpi=220)
plt.close(fig)

# ------------------------------------------------- 3 control surface (2D) --- #
eg = np.linspace(-90, 190, 281)
tg = np.linspace(-3.2, 3.2, 201)
E, T = np.meshgrid(eg, tg)
Z = np.array([[fis.compute(error=e, trend=t)["crisp_output"] for e in eg] for t in tg])

fig, ax = plt.subplots(figsize=(8.0, 4.6))
levels = np.linspace(0, 6, 25)
cf = ax.contourf(E, T, Z, levels=levels, cmap="YlGnBu", extend="both")
cs = ax.contour(E, T, Z, levels=np.arange(0.5, 6.0, 0.5), colors="white", linewidths=0.6, alpha=0.8)
ax.clabel(cs, fmt="%.1f", fontsize=7, inline_spacing=2)
ax.set_xlabel("glucose error  (mg/dL)")
ax.set_ylabel("trend  (mg/dL/min)")

cb = fig.colorbar(cf, ax=ax, pad=0.02)
cb.set_label("insulin (U/h)")
ax.axhline(0, color="#5E7480", lw=0.8, ls=":")
ax.axvline(0, color="#5E7480", lw=0.8, ls=":")
fig.tight_layout()
fig.savefig(FIG / "fig_surface.png", dpi=220)
plt.close(fig)

# ----------------------------------------------------------- 4 day trace --- #
traces = json.loads((RES / "traces.json").read_text())
meals = traces.pop("meals")
day = 24.0

# resample traces at 15 min from the 1-min arrays is not available here; the
# stored trace already subsamples to 60 min, so re-run one day at 5 min.
from fuzzyap.controllers import BasalBolus, FixedBasal, FuzzyAP, PID
from fuzzyap.virtualpatient import Scenario, simulate

scen1 = Scenario("nominal", [(450, 45), (780, 70), (1140, 75)], days=2, seed=11)
dayres = {}
for name, factory in [("Fixed basal", FixedBasal), ("Basal-bolus", BasalBolus),
                      ("PID", PID), ("FuzzyAP", FuzzyAP)]:
    r = simulate(factory(), scen1)
    m = r["t"] >= 1440
    dayres[name] = {"t": (r["t"][m] - 1440) / 60.0, "G": r["G"][m], "u": r["u"][m]}
meals = [m for m in r["meals"]]

fig, axs = plt.subplots(2, 1, figsize=(12.6, 5.4), sharex=True,
                        gridspec_kw={"height_ratios": [2.6, 1.0], "hspace": 0.06})
ax = axs[0]
ax.axhspan(70, 180, color=C["band"], zorder=0)
for y, lbl in [(70, "70"), (180, "180")]:
    ax.axhline(y, color=C["low"], lw=0.9, ls=":")
ax.text(24.25, 180, "180", ha="left", va="center", fontsize=8.5, color=C["low"])
ax.text(24.25, 70, "70", ha="left", va="center", fontsize=8.5, color=C["low"])
ax.text(0.3, 120, "target range", fontsize=9, color="#4C8B85", style="italic")

for name, key, color, lw in [("Fixed basal", "Fixed basal", C["fb"], 1.9),
                             ("Basal-bolus", "Basal-bolus", C["bb"], 1.9),
                             ("PID", "PID", C["pid"], 2.0),
                             ("FuzzyAP", "FuzzyAP", C["fuzzy"], 2.8)]:
    d = dayres[key]
    ax.plot(d["t"], d["G"], color=color, lw=lw, label=name)
for mt, carbs in meals:
    h = mt / 60.0
    if 24.0 <= h < 48.0:
        ax.axvline(h - 24.0, color="#C3D2D8", lw=0.9, ls="--", zorder=0)
        ax.text(h - 24.0, 338, f"{carbs:.0f} g", ha="center", fontsize=8.5, color="#6A7B83")
ax.set_ylim(35, 355)
ax.set_ylabel("glucose (mg/dL)")
ax.set_title("Day 2 of the closed-loop simulation  —  all meals unannounced",
             loc="left", fontweight="bold")
fig.legend(*axs[0].get_legend_handles_labels(), loc="upper left",
           bbox_to_anchor=(0.075, 0.995), ncol=4, fontsize=9.5,
           columnspacing=1.4, handlelength=1.6)
style(ax)

ax = axs[1]
ax.axhline(1.0, color="#9FB0B8", lw=1.0, ls="--")
for name, key, color in [("PID", "PID", C["pid"]), ("FuzzyAP", "FuzzyAP", C["fuzzy"])]:
    d = dayres[key]
    ax.plot(d["t"], d["u"], color=color, lw=1.7, label=name)
ax.set_ylabel("insulin (U/h)")
ax.set_xlabel("time of day (h)")
ax.set_xlim(0, 24)
ax.set_xticks(range(0, 25, 3))
ax.set_ylim(-0.1, 6.4)
ax.text(0.3, 5.9, "programmed basal  1 U/h", fontsize=8.5, color="#6A7B83")
style(ax)
fig.align_ylabels(axs)
fig.subplots_adjust(left=0.075, right=0.955, top=0.86, bottom=0.10)
fig.savefig(FIG / "fig_day.png", dpi=220)
plt.close(fig)

# ------------------------------------------------------------- 5 metrics --- #
nom = json.loads((RES / "nominal.json").read_text())
arms = ["Fixed basal", "Basal-bolus", "PID", "FuzzyAP"]
colors = [C["fb"], C["bb"], C["pid"], C["fuzzy"]]

fig, ax = plt.subplots(figsize=(9.6, 3.5))
labels = []
for i, (arm, color) in enumerate(zip(arms, colors)):
    tir = nom[arm]["TIR_70_180"]
    tar = nom[arm]["TAR_180"]
    tbr = nom[arm]["TBR_70"]
    y = len(arms) - 1 - i
    ax.barh(y, tir, color=color, height=0.55)
    ax.barh(y, tar, left=tir, color=color, alpha=0.28, height=0.55, hatch="///",
            edgecolor="white")
    ax.barh(y, tbr, left=tir + tar, color=C["low"], height=0.55)
    ax.text(tir / 2, y, f"{tir:.0f}%", va="center", ha="center", color="white",
            fontsize=11, fontweight="bold")
    if tar > 6:
        ax.text(tir + tar / 2, y, f"{tar:.0f}%", va="center", ha="center",
                color="#5B4A33", fontsize=9.5)
    if tbr > 2:
        ax.text(tir + tar + tbr / 2, y, f"{tbr:.0f}%", va="center", ha="center",
                color="white", fontsize=9, fontweight="bold")
    labels.append(arm)
ax.set_yticks(range(len(arms)), labels[::-1])
ax.set_xlim(0, 100)
ax.set_xlabel("% of time (3-day nominal scenario)")

ax.grid(axis="x", color=C["grid"], lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
handles = [plt.Rectangle((0, 0), 1, 1, color="#2E9E8F"),
           plt.Rectangle((0, 0), 1, 1, color="#2E9E8F", alpha=0.28, hatch="///",
                         edgecolor="white"),
           plt.Rectangle((0, 0), 1, 1, color=C["low"])]
ax.legend(handles, ["in range 70-180", "above 180", "below 70"], loc="upper center",
          bbox_to_anchor=(0.5, -0.30), ncol=3, fontsize=9.5)
fig.subplots_adjust(left=0.17, right=0.98, top=0.84, bottom=0.30)
fig.savefig(FIG / "fig_metrics.png", dpi=220)
plt.close(fig)

# -------------------------------------------------------------- 6 cohort --- #
coh = json.loads((RES / "cohort.json").read_text())
labels = ["P1\n0.6x", "P2\n0.8x", "P3\n1.0x", "P4\n1.3x", "P5\n1.6x"]
fig, axes = plt.subplots(1, 2, figsize=(12.4, 3.9), gridspec_kw={"wspace": 0.20})
for ax, metric, title, ylim, show_legend in [
        (axes[0], "TIR_70_180", "Time in range", (0, 95), True),
        (axes[1], "TBR_70", "Time below 70 mg/dL", (0, 50), False)]:
    width = 0.2
    for i, (arm, color) in enumerate(zip(arms, colors)):
        vals = [r[metric] for r in coh[arm]]
        bars = ax.bar(np.arange(len(vals)) + (i - 1.5) * width, vals, width,
                      color=color, label=arm)
        if metric == "TBR_70":
            for b, v in zip(bars, vals):
                if v >= 1:
                    ax.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.0f}",
                            ha="center", fontsize=8, color="#5B4A33")
    ax.set_xticks(np.arange(len(labels)), labels)
    ax.set_ylabel("% of time")
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylim(*ylim)
    style(ax)
axes[0].legend(loc="upper center", bbox_to_anchor=(1.08, -0.22), ncol=4, fontsize=9)
fig.subplots_adjust(left=0.065, right=0.985, top=0.88, bottom=0.28)
fig.savefig(FIG / "fig_cohort.png", dpi=220)
plt.close(fig)

print("figures written to", FIG)
