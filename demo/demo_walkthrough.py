"""FuzzyAP 演示脚本：按视频节奏分 5 段推进，每段结束按 Enter 继续。

用法
----
    python demo/demo_walkthrough.py            # 逐段暂停（录屏时用这个）
    python demo/demo_walkthrough.py --no-pause # 不停顿，检查输出

录制时：段标题和 SAY 行出现后开始说，说完按 Enter 进入下一段。
"""

from __future__ import annotations

import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
if not (ROOT / "fuzzyap" / "fis.py").is_file():
    print("找不到 fuzzyap 包，请保持目录结构：demo/demo_walkthrough.py + fuzzyap/ + ...")
    sys.exit(1)
sys.path.insert(0, str(ROOT))

NO_PAUSE = "--no-pause" in sys.argv

WIDTH = 78
T0 = time.time()


def banner(title: str, seconds: str) -> None:
    print()
    print("═" * WIDTH)
    print(f"  {title}    {seconds}")
    print("═" * WIDTH)


def say(text: str, zh: str = "") -> None:
    print()
    print("SAY  ▸ " + text)
    if zh:
        print("      （中文提示：" + zh + "）")
    print()


def beat(n: int, total: int, hint: str) -> None:
    if NO_PAUSE:
        print(f"\n[beats {n}/{total}] {hint}")
        return
    input(f"\n▶  说完这一段后按 Enter 进入下一段（{n}/{total}）：{hint}\n")


# ---------------------------------------------------------------- 依赖检查 --- #
missing = []
for module in ("numpy", "matplotlib"):
    try:
        __import__(module)
    except ImportError:
        missing.append(module)
if missing:
    print("缺少依赖：" + ", ".join(missing))
    print(f'请先运行："{sys.executable}" -m pip install ' + " ".join(missing))
    sys.exit(1)

import numpy as np

from fuzzyap.controllers import (BasalBolus, FixedBasal, FuzzyAP, PID,
                                 build_fuzzy_system)
from fuzzyap.study import COHORT, NOMINAL_SCENARIO, calibrated_basal
from fuzzyap.virtualpatient import PatientParams, metrics, simulate

OUT = ROOT / "demo" / "output"
OUT.mkdir(exist_ok=True)

# ============================================================== 第 1 段 === #
banner("BEAT 1 / 5   控制器与 25 条规则", "0:00 – 0:55")
say("Eight point four million people live with type 1 diabetes, and every day they "
    "make four to ten insulin decisions by hand. This project asks whether a 25-rule "
    "fuzzy controller can do that loop automatically.",
    "开场：问题 + 一句话项目定义")

fis = build_fuzzy_system()
print("输入（2 个）：", "、".join(v.name for v in fis.inputs))
print("输出：", fis.output.name, "  规则数：", len(fis.rules))

err_terms = ["VeryLow", "Low", "Normal", "High", "VeryHigh"]
trend_terms = ["FallingFast", "Falling", "Steady", "Rising", "RisingFast"]
grid = {(r.antecedent.pairs[0][1], r.antecedent.pairs[1][1]): r.consequent[1]
        for r in fis.rules}

print()
print(f"{'error \\ trend':<12}" + "".join(f"{t:>12}" for t in trend_terms))
for e in err_terms:
    print(f"{e:<12}" + "".join(f"{grid[(e, t)]:>12}" for t in trend_terms))

say("The controller sees two numbers, like a clinician reading a CGM: how far glucose "
    "is from target, and how fast it is moving. Five terms each, twenty-five rules. "
    "Every cell is readable.",
    "指着表格：左上角=低血糖且下降→停；右下角=极高且上升→加大")

beat(1, 5, "第 2 段：讲一次完整推理")

# ============================================================== 第 2 段 === #
banner("BEAT 2 / 5   一次完整推理", "0:55 – 1:40")
err, trend, rate = fis.inputs[0], fis.inputs[1], fis.output
G, GTREND = 130.0, 0.4
res = fis.compute(error=G - 110.0, trend=GTREND)

print(f"输入：血糖 {G:.0f} mg/dL（偏差 {G - 110.0:+.0f}），趋势 {GTREND:+.1f} mg/dL/min")
print("隶属度：")
for name, mu in res["memberships"]["error"].items():
    if mu > 0.01:
        print(f"   error  {name:<9} {mu:.2f}")
for name, mu in res["memberships"]["trend"].items():
    if mu > 0.01:
        print(f"   trend  {name:<9} {mu:.2f}")
print("被激活的规则：")
for rule, strength in zip(fis.rules, res["strengths"]):
    if strength > 0.01:
        print(f"   {rule.text:<58} α = {strength:.2f}")
print(f"去模糊化结果：{res['crisp_output']:.2f} U/h")
print("（安全层在模糊输出之后：限幅、限速、必要时暂停）")

say("Glucose is 130 and rising zero point four. Fuzzification gives 0.33 membership "
    "in Normal and 0.50 in High. Two rules fire — one asks for 3.2 units per hour, "
    "one asks for 5. The centroid lands at 4.46 units per hour. That is a compromise "
    "between two rules, not a lookup table.",
    "把 0.33 / 0.50 / 4.46 三个数字念清楚，这是技术分的关键证据")

beat(2, 5, "第 3 段：三天实验与指标")

# ============================================================== 第 3 段 === #
banner("BEAT 3 / 5   三天、未告知餐食", "1:40 – 2:35")
print("场景：餐食 45 / 70 / 75 g，均不告知；3 天；3 个随机种子；四组控制器信息完全相同。")
print()
print(f"{'控制器':<12}{'TIR':>7}{'TBR<70':>8}{'TAR>180':>9}{'均值':>8}{'CV':>6}{'TDI':>7}")
results = {}
for name, factory in [("fixed basal", FixedBasal), ("basal-bolus", BasalBolus),
                      ("PID", PID), ("FuzzyAP", FuzzyAP)]:
    res_i = simulate(factory(), NOMINAL_SCENARIO)
    results[name] = res_i
    m = metrics(res_i)
    print(f"{name:<12}{m['TIR_70_180']:7.1f}{m['TBR_70']:8.1f}{m['TAR_180']:9.1f}"
          f"{m['mean_G']:8.1f}{m['CV']:6.1f}{m['TDI_U']:7.1f}")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

colors = {"fixed basal": "#8A94A6", "basal-bolus": "#D9822B",
          "PID": "#6D5BD0", "FuzzyAP": "#0E7C86"}
fig, ax = plt.subplots(figsize=(11, 4))
ax.axhspan(70, 180, color="#E3F2F1", zorder=0)
for name, r in results.items():
    t = r["t"] / 60.0
    m = (t >= 24) & (t < 48)
    ax.plot(t[m] - 24, r["G"][m], color=colors[name],
            lw=2.6 if name == "FuzzyAP" else 1.7, label=name)
for mt, carbs in results["FuzzyAP"]["meals"]:
    h = mt / 60.0
    if 24 <= h < 48:
        ax.axvline(h - 24, color="#C3D2D8", ls="--", lw=0.8)
ax.set_xlim(0, 24)
ax.set_ylim(40, 350)
ax.set_xlabel("time of day (h)")
ax.set_ylabel("glucose (mg/dL)")
ax.set_title("day 2 — all meals unannounced", loc="left", fontweight="bold")
ax.legend(frameon=False, ncol=4, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
png = OUT / "video_day2.png"
fig.savefig(png, dpi=140)
plt.close(fig)
print(f"\n曲线已保存：{png}")

say("Three days, meals of 45, 70 and 75 grams, never announced, and four controllers "
    "with identical information. Fixed basal holds 36 percent of the day in range. "
    "A perfectly carb-counted basal-bolus reaches 78 percent — but spends 8 percent of "
    "the day below 70, in hypoglycaemia. PID reaches 67. FuzzyAP reaches 70 with zero "
    "hypoglycaemia.",
    "数字顺序：36 / 78但8%低血糖 / 67 / 70且0%")

beat(3, 5, "第 4 段：五个患者的鲁棒性")

# ============================================================== 第 4 段 === #
banner("BEAT 4 / 5   参数冻结的五个患者", "2:35 – 3:20")
print("敏感性 0.6–1.6 倍（相差 2.6 倍）；每组参数只在名义患者上整定一次，之后不再调整。")
print()
print(f"{'患者':<20}{'敏感性':>8}{'达标 FuzzyAP':>14}{'达标 PID':>10}{'低血糖 基础-餐时':>18}")
for label, scale, basal in COHORT:
    params = PatientParams(sensitivity_scale=scale,
                           basal_rate=basal or calibrated_basal(scale))
    vals = {}
    for name, ctrl in [("fuzzy", FuzzyAP(basal=params.basal_rate)),
                       ("pid", PID(basal=params.basal_rate)),
                       ("bb", BasalBolus(basal=params.basal_rate))]:
        m = metrics(simulate(ctrl, NOMINAL_SCENARIO, params))
        vals[name] = (m["TIR_70_180"], m["TBR_70"])
    print(f"{label:<20}{scale:>8.1f}{vals['fuzzy'][0]:>14.1f}{vals['pid'][0]:>10.1f}"
          f"{vals['bb'][1]:>18.1f}")

say("The real test is not one patient. These five virtual subjects differ by two point "
    "six fold in insulin sensitivity, and nobody re-tunes anything. PID stays safe but "
    "drops to 66 percent. Basal-bolus collapses to 18 percent time below range, because "
    "a fixed carb ratio is a model assumption. FuzzyAP holds 70 percent and never goes "
    "below 70.",
    "只读 P1 与 P5 两行，说明“参数冻结”才是重点")

beat(4, 5, "第 5 段：局限与收尾")

# ============================================================== 第 5 段 === #
banner("BEAT 5 / 5   局限与结论", "3:20 – 3:50")
say("What this does not prove: it is in-silico, with one virtual subject per sensitivity "
    "class, and no exercise or sensor-fault scenarios. What it does show: a compact, "
    "auditable rule base can supervise a delayed, uncertain physiological loop — and the "
    "safety envelope, not the fuzzy block, is what guarantees the low bound.",
    "先说局限再说结论，这是评分表里的“逻辑性”")

print("可复现：python scripts/run_study.py → results/*.json → figures/*.png")
print("代码与 Notebook：见报告第 25 页链接")
print(f"\n演示结束，总用时约 {(time.time() - T0) / 60:.1f} 分钟（含停顿）。")

if not NO_PAUSE:
    print("\n如果画面要停在最后一张表上，现在停止录制。")
