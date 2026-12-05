"""Regenerate the charts with Chinese labels for the Chinese deck."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

CN = Path(__file__).resolve().parents[1] / "figures_cn"
CN.mkdir(exist_ok=True)

C = {"fuzzy": "#0E7C86", "pid": "#6D5BD0", "bb": "#D9822B", "fb": "#8A94A6",
     "ink": "#12303A", "grid": "#DCE4E8", "band": "#E3F2F1", "low": "#B23A48"}
plt.rcParams.update({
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

TERM_COLORS = ["#B23A48", "#D9822B", "#2E9E8F", "#2F80C9", "#1F4E8C"]


def style(ax, grid_axis="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=C["grid"], lw=0.8)
        ax.set_axisbelow(True)


from fuzzyap.controllers import BasalBolus, FixedBasal, FuzzyAP, PID, build_fuzzy_system
from fuzzyap.study import NOMINAL_SCENARIO
from fuzzyap.virtualpatient import Scenario, simulate

fis = build_fuzzy_system()
err, trend, rate = fis.inputs[0], fis.inputs[1], fis.output

# ------------------------------------------------------------- 成员函数 --- #
panels = [
    (err, "血糖偏差", "偏差 (mg/dL)", (-100, 220),
     ["极低", "偏低", "正常", "偏高", "极高"]),
    (trend, "血糖趋势", "趋势 (mg/dL/min)", (-4, 4),
     ["快速下降", "下降", "平稳", "上升", "快速上升"]),
    (rate, "胰岛素速率（输出）", "U/h", (0, 6),
     ["零", "低", "基础", "高", "极高"]),
]
fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.1))
for ax, (var, title, xlabel, xlim, terms) in zip(axes, panels):
    for name, color in zip(var.terms.keys(), TERM_COLORS):
        ax.plot(var.universe, var.terms[name](var.universe), color=color, lw=2.3)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylim(-0.04, 1.16)
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_xlim(*xlim)
    ax.set_xlabel(xlabel)
    style(ax)
    ax.legend(terms, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2,
              fontsize=8.5, columnspacing=1.1, handlelength=1.4)
fig.subplots_adjust(left=0.06, right=0.985, top=0.90, bottom=0.36, wspace=0.22)
fig.savefig(CN / "fig_membership.png", dpi=220)
plt.close(fig)

# --------------------------------------------------------------- 推理过程 --- #
G, GTREND = 130.0, 0.4
err_val = G - 110.0
res = fis.compute(error=err_val, trend=GTREND)
mu_err = res["memberships"]["error"]
mu_tr = res["memberships"]["trend"]
err_terms = ["VeryLow", "Low", "Normal", "High", "VeryHigh"]
trend_terms = ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]

fig = plt.figure(figsize=(12.6, 3.9))
gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 1.12], wspace=0.26)

ax = fig.add_subplot(gs[0, 0])
for name, color in zip(err_terms, TERM_COLORS):
    ax.plot(err.universe, err.terms[name](err.universe), color=color, lw=1.8, alpha=0.6)
ax.axvline(err_val, color=C["ink"], lw=1.5, ls="--")
ax.plot([err_val], [max(mu_err.values())], "o", ms=8, color=C["ink"], zorder=5)
ax.text(0.98, 0.06, f"偏差 = {err_val:+.0f} mg/dL\n"
                    f"μ(正常)={mu_err['Normal']:.2f}  μ(偏高)={mu_err['High']:.2f}",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=9.5,
        bbox=dict(facecolor="white", edgecolor="#D5E0E4", boxstyle="round,pad=0.35"))
ax.set_title("① 对偏差做模糊化", loc="left", fontweight="bold")
ax.set_xlim(-100, 220)
ax.set_ylim(-0.04, 1.12)
ax.set_xlabel("血糖偏差 (mg/dL)")
ax.set_ylabel("隶属度")
style(ax)

ax = fig.add_subplot(gs[0, 1])
for name, color in zip(trend_terms, TERM_COLORS):
    ax.plot(trend.universe, trend.terms[name](trend.universe), color=color, lw=1.8, alpha=0.6)
ax.axvline(GTREND, color=C["ink"], lw=1.5, ls="--")
ax.plot([GTREND], [mu_tr["Rising"]], "o", ms=8, color=C["ink"], zorder=5)
ax.text(0.98, 0.06, f"趋势 = {GTREND:+.1f} mg/dL/min\n"
                    f"μ(上升) = {mu_tr['Rising']:.2f}",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=9.5,
        bbox=dict(facecolor="white", edgecolor="#D5E0E4", boxstyle="round,pad=0.35"))
ax.set_title("② 对趋势做模糊化", loc="left", fontweight="bold")
ax.set_xlim(-4, 4)
ax.set_ylim(-0.04, 1.12)
ax.set_xlabel("趋势 (mg/dL/min)")
style(ax)

ax = fig.add_subplot(gs[0, 2])
ax.fill_between(rate.universe, res["curve"], color=C["fuzzy"], alpha=0.22, lw=0)
ax.plot(rate.universe, res["curve"], color=C["fuzzy"], lw=2.2)
ax.axvline(res["crisp_output"], color=C["low"], lw=1.6, ls="--")
ax.annotate(f"质心  {res['crisp_output']:.2f} U/h",
            (res["crisp_output"], 0.60), xytext=(-140, 35), textcoords="offset points",
            fontsize=10.5, color=C["low"], fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=C["low"], lw=1.0))
ax.set_title("③ 汇总规则并去模糊化", loc="left", fontweight="bold")
ax.set_xlim(0, 6)
ax.set_ylim(-0.04, 1.08)
ax.set_xlabel("胰岛素速率 (U/h)")
ax.set_ylabel("真值度")
style(ax)

fig.subplots_adjust(left=0.055, right=0.99, top=0.86, bottom=0.17)
fig.savefig(CN / "fig_inference.png", dpi=220)
plt.close(fig)

# --------------------------------------------------------------- 控制曲面 --- #
eg = np.linspace(-90, 190, 281)
tg = np.linspace(-3.2, 3.2, 201)
E, T = np.meshgrid(eg, tg)
Z = np.array([[fis.compute(error=e, trend=t)["crisp_output"] for e in eg] for t in tg])

fig, ax = plt.subplots(figsize=(8.0, 4.6))
levels = np.linspace(0, 6, 25)
cf = ax.contourf(E, T, Z, levels=levels, cmap="YlGnBu", extend="both")
cs = ax.contour(E, T, Z, levels=np.arange(0.5, 6.0, 0.5), colors="white",
                linewidths=0.6, alpha=0.8)
ax.clabel(cs, fmt="%.1f", fontsize=7, inline_spacing=2)
ax.set_xlabel("血糖偏差 (mg/dL)")
ax.set_ylabel("趋势 (mg/dL/min)")
cb = fig.colorbar(cf, ax=ax, pad=0.02)
cb.set_label("胰岛素 (U/h)")
ax.axhline(0, color="#5E7480", lw=0.8, ls=":")
ax.axvline(0, color="#5E7480", lw=0.8, ls=":")
fig.tight_layout()
fig.savefig(CN / "fig_surface.png", dpi=220)
plt.close(fig)

# ---------------------------------------------------------------- 单日曲线 --- #
scen1 = Scenario("nominal", [(450, 45), (780, 70), (1140, 75)], days=2, seed=11)
dayres = {}
last = None
for name, factory in [("固定基础率", FixedBasal), ("基础-餐时", BasalBolus),
                      ("PID", PID), ("FuzzyAP", FuzzyAP)]:
    r = simulate(factory(), scen1)
    m = r["t"] >= 1440
    dayres[name] = {"t": (r["t"][m] - 1440) / 60.0, "G": r["G"][m], "u": r["u"][m]}
    last = r["meals"]

fig, axs = plt.subplots(2, 1, figsize=(12.6, 5.4), sharex=True,
                        gridspec_kw={"height_ratios": [2.6, 1.0], "hspace": 0.06})
ax = axs[0]
ax.axhspan(70, 180, color=C["band"], zorder=0)
for y in (70, 180):
    ax.axhline(y, color=C["low"], lw=0.9, ls=":")
ax.text(24.25, 180, "180", ha="left", va="center", fontsize=8.5, color=C["low"])
ax.text(24.25, 70, "70", ha="left", va="center", fontsize=8.5, color=C["low"])
ax.text(0.3, 120, "目标区间", fontsize=9, color="#4C8B85", style="italic")

for name, color, lw in [("固定基础率", C["fb"], 1.9), ("基础-餐时", C["bb"], 1.9),
                        ("PID", C["pid"], 2.0), ("FuzzyAP", C["fuzzy"], 2.8)]:
    d = dayres[name]
    ax.plot(d["t"], d["G"], color=color, lw=lw, label=name)
for mt, carbs in last:
    h = mt / 60.0
    if 24.0 <= h < 48.0:
        ax.axvline(h - 24.0, color="#C3D2D8", lw=0.9, ls="--", zorder=0)
        ax.text(h - 24.0, 338, f"{carbs:.0f} g", ha="center", fontsize=8.5, color="#6A7B83")
ax.set_ylim(35, 355)
ax.set_ylabel("血糖 (mg/dL)")
ax.set_title("仿真第 2 天 —— 所有餐食均未告知控制器", loc="left", fontweight="bold")

ax = axs[1]
ax.axhline(1.0, color="#9FB0B8", lw=1.0, ls="--")
for name, color in [("PID", C["pid"]), ("FuzzyAP", C["fuzzy"])]:
    d = dayres[name]
    ax.plot(d["t"], d["u"], color=color, lw=1.7, label=name)
ax.set_ylabel("胰岛素 (U/h)")
ax.set_xlabel("一天中的时间 (h)")
ax.set_xlim(0, 24)
ax.set_xticks(range(0, 25, 3))
ax.set_ylim(-0.1, 6.4)
ax.text(0.3, 5.9, "程序设定基础率 1 U/h", fontsize=8.5, color="#6A7B83")
style(ax)
fig.align_ylabels(axs)
fig.legend(*axs[0].get_legend_handles_labels(), loc="upper left",
           bbox_to_anchor=(0.075, 0.995), ncol=4, fontsize=9.5,
           columnspacing=1.4, handlelength=1.6)
fig.subplots_adjust(left=0.075, right=0.955, top=0.86, bottom=0.10)
fig.savefig(CN / "fig_day.png", dpi=220)
plt.close(fig)

# ------------------------------------------------------------------ 指标条 --- #
import json
nom = json.loads((Path(__file__).resolve().parents[1] / "results" / "nominal.json").read_text())
arms = ["固定基础率", "基础-餐时", "PID", "FuzzyAP"]
keys = ["Fixed basal", "Basal-bolus", "PID", "FuzzyAP"]
colors = [C["fb"], C["bb"], C["pid"], C["fuzzy"]]

fig, ax = plt.subplots(figsize=(9.6, 3.5))
labels = []
for i, (arm, key, color) in enumerate(zip(arms, keys, colors)):
    tir = nom[key]["TIR_70_180"]
    tar = nom[key]["TAR_180"]
    tbr = nom[key]["TBR_70"]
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
ax.set_xlabel("% 时间（3 天名义场景）")
ax.grid(axis="x", color=C["grid"], lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
handles = [plt.Rectangle((0, 0), 1, 1, color="#2E9E8F"),
           plt.Rectangle((0, 0), 1, 1, color="#2E9E8F", alpha=0.28, hatch="///",
                         edgecolor="white"),
           plt.Rectangle((0, 0), 1, 1, color=C["low"])]
ax.legend(handles, ["达标 70-180", "高于 180", "低于 70"], loc="upper center",
          bbox_to_anchor=(0.5, -0.30), ncol=3, fontsize=9.5)
fig.subplots_adjust(left=0.17, right=0.98, top=0.93, bottom=0.30)
fig.savefig(CN / "fig_metrics.png", dpi=220)
plt.close(fig)

# ------------------------------------------------------------------ 队列图 --- #
coh = json.loads((Path(__file__).resolve().parents[1] / "results" / "cohort.json").read_text())
labels = ["P1\n0.6x", "P2\n0.8x", "P3\n1.0x", "P4\n1.3x", "P5\n1.6x"]
fig, axes = plt.subplots(1, 2, figsize=(12.4, 3.9), gridspec_kw={"wspace": 0.20})
for ax, metric, title, ylim in [
        (axes[0], "TIR_70_180", "达标时间（70-180 mg/dL）", (0, 95)),
        (axes[1], "TBR_70", "低血糖时间（低于 70 mg/dL）", (0, 50))]:
    width = 0.2
    for i, (arm, key, color) in enumerate(zip(arms, keys, colors)):
        vals = [r[metric] for r in coh[key]]
        bars = ax.bar(np.arange(len(vals)) + (i - 1.5) * width, vals, width,
                      color=color, label=arm)
        if metric == "TBR_70":
            for b, v in zip(bars, vals):
                if v >= 1:
                    ax.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.0f}",
                            ha="center", fontsize=8, color="#5B4A33")
    ax.set_xticks(np.arange(len(labels)), labels)
    ax.set_ylabel("% 时间")
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylim(*ylim)
    style(ax)
axes[0].legend(loc="upper center", bbox_to_anchor=(1.08, -0.22), ncol=4, fontsize=9)
fig.subplots_adjust(left=0.065, right=0.985, top=0.88, bottom=0.28)
fig.savefig(CN / "fig_cohort.png", dpi=220)
plt.close(fig)

print("Chinese figures written to", CN)
print("inference check:", round(res["crisp_output"], 2), "U/h")
