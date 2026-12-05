"""Build the logic-oriented code narration (teacher's requirement) + SRT.

Teacher: the demo video explains the code, shows the logic of how it was built,
and how the algorithm turns the problem into a better result.

    python scripts/make_code_logic_script.py
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DEMO = ROOT / "demo"

# (start, end, screen/file:line, english, chinese, action)
BEATS = [
    (0, 14,
     "编辑器打开 fuzzyap/controllers.py，光标停在 build_fuzzy_system（第 112 行）",
     "This video explains the code. The whole controller is one function of the glucose "
     "reading: it takes the CGM value, and returns an insulin rate between zero and six "
     "units per hour.",
     "这个视频讲解代码。整个控制器就是一个函数：输入血糖读数，输出 0 到 6 单位每小时的胰岛素速率。",
     "不要念文件名，直接说\"一个函数\""),
    (14, 40,
     "同文件第 112–160 行：两个输入、五个语言值、5×5 规则表",
     "The logic is the clinician's, written down. Two inputs, error and trend, five terms "
     "each. That gives twenty-five rules: rows are error, columns are trend. High and rising "
     "means more insulin, low and falling means stop. No physiological model is fitted.",
     "逻辑来自医生的判断。两个输入——偏差和趋势——各五个语言值，于是有 25 条规则：行是偏差，"
     "列是趋势。高且上升给更多，低且下降就停。没有拟合任何生理模型。",
     "指一下 rules 的字典（tables），说明\"规则就是数据\""),
    (40, 75,
     "fuzzyap/fis.py：compute 第 222 行，aggregate 第 191 行，defuzzify 第 202 行；然后跑 demo",
     "One decision is computed in three lines of intent: fuzzify the inputs, clip and "
     "aggregate the rules with a maximum, then take the centroid. For glucose one thirty and "
     "a rising trend, two rules fire, and the centroid is four point four six units per hour.",
     "一次决策的计算分三步：模糊化输入、用最大值聚合被截断的规则、再取质心。"
     "血糖 130 且趋势上升时，两条规则被激活，质心是 4.46 U/h。",
     "这时切到终端跑 --quick，让 4.46 出现在屏幕上"),
    (75, 110,
     "fuzzyap/controllers.py 第 209–245 行：FuzzyAP.update 里的安全监督块",
     "The fuzzy block alone is not safe, so the logic has a second layer after it. Suspend "
     "below eighty. Suspend if the thirty-minute projection falls below ninety. Six units an "
     "hour ceiling, one unit per cycle rate limit, and a dose cap. This layer is deterministic, "
     "so a wrong rule can never become an unsafe command.",
     "只有模糊模块并不安全，所以逻辑里还有第二层。低于 80 暂停；30 分钟预测低于 90 也暂停；"
     "6 U/h 上限、每周期 1 U/h 限速、剂量封顶。这一层是确定性的，所以错误的规则永远不会变成"
     "不安全的指令。",
     "高亮 if g < self.suspend_glucose 那一行"),
    (110, 140,
     "fuzzyap/study.py 第 65/77 行：arm_factories 与 run_nominal；终端显示四行指标",
     "To prove the logic works, the same simulator runs four controllers on identical "
     "information: no meal announcements. Open loop holds thirty-six percent of the day in "
     "range. Basal-bolus reaches seventy-eight, but eight percent of the day is below seventy, "
     "which is hypoglycaemia. PID is sixty-seven. FuzzyAP is seventy point four, with zero "
     "time below range.",
     "为了证明这套逻辑有效，同一个仿真器跑四组控制器，信息完全相同：餐食都不告知。"
     "开环只有 36% 的时间达标。基础-餐时到 78%，但 8% 的时间低于 70，就是低血糖。PID 是 67%。"
     "FuzzyAP 是 70.4%，零低血糖。",
     "只念 TIR 和 TBR 两列"),
    (140, 160,
     "scripts/validation.py 与 results/cohort.json；或切到 PPT 第 25 页",
     "Two checks close the loop. My engine reproduces the tutorial fan example to three point "
     "three times ten to the minus five percent against scikit-fuzzy. And on five virtual "
     "patients with sensitivity from zero point six to one point six, with settings tuned once "
     "and frozen, FuzzyAP holds seventy percent with zero time below range, while the fixed "
     "carb ratio falls to forty-five percent below range. That is the logic, and that is why "
     "the result is better.",
     "最后两个校验。我的引擎复现教程风扇算例，与 scikit-fuzzy 的偏差是 3.3×10⁻⁵ %。"
     "在五个敏感性 0.6 到 1.6 倍的虚拟患者上、参数只整定一次就冻结，FuzzyAP 保持 70% 达标、"
     "零低血糖，而固定碳水比例方案有 45% 的时间处于低血糖。这就是逻辑，也是结果更好的原因。",
     "最后一句放慢，然后停两秒"),
]

# one-minute compression of the same argument
SHORT = [
    (0, 10, "controllers.py:112",
     "The controller is one function: glucose reading in, insulin rate out, written as "
     "twenty-five clinician rules over error and trend.",
     "控制器就是一个函数：输入血糖，输出胰岛素速率，写成 25 条基于偏差与趋势的医生规则。"),
    (10, 25, "fis.py:222 / 191 / 202",
     "Each decision is fuzzify, aggregate with max, then centroid: two rules fire at 130 and "
     "+0.4, and the centroid is four point four six units per hour.",
     "每次决策是模糊化、取最大聚合、再算质心：130 和 +0.4 激活两条规则，质心 4.46 U/h。"),
    (25, 40, "controllers.py:209",
     "A deterministic supervisor sits after it, so no rule can produce an unsafe command.",
     "之后还有一层确定性安全监督，任何规则都不会产生不安全指令。"),
    (40, 55, "终端跑 --quick",
     "On three days of unannounced meals FuzzyAP holds seventy point four percent in range "
     "with zero hypoglycaemia, against thirty-six open loop and sixty-seven for PID.",
     "三天不告知餐食：FuzzyAP 达标 70.4%、零低血糖，开环 36%，PID 67%。"),
    (55, 62, "README / 仓库链接",
     "The code, the checks and the figures are in the repository.",
     "代码、校验和图表都在仓库里。"),
]


def srt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int(seconds % 3600 // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def sync_timings_from_video() -> None:
    """If the walkthrough video exists, use its real subtitle timings."""
    global BEATS
    candidates = [ROOT / "FuzzyAP_CodeWalkthrough.srt", DEMO / "FuzzyAP_CodeWalkthrough.srt"]
    srt = next((p for p in candidates if p.exists()), None)
    if srt is None:
        return
    text = srt.read_text(encoding="utf-8-sig")
    pairs = re.findall(r"(\d\d):(\d\d):(\d\d)[,.](\d\d\d) --> (\d\d):(\d\d):(\d\d)[,.](\d\d\d)",
                       text)
    if len(pairs) != len(BEATS):
        return
    times = []
    for p in pairs:
        start = int(p[0]) * 3600 + int(p[1]) * 60 + int(p[2]) + int(p[3]) / 1000
        end = int(p[4]) * 3600 + int(p[5]) * 60 + int(p[6]) + int(p[7]) / 1000
        times.append((int(start), int(end)))
    BEATS = [(s, e, screen, en, zh, cue) for (s, e), (_, _, screen, en, zh, cue)
             in zip(times, BEATS)]


def build_srt() -> Path:
    lines = []
    for i, (start, end, _s, en, _z, _a) in enumerate(BEATS, 1):
        lines += [str(i), f"{srt_time(start)} --> {srt_time(end)}", en, ""]
    path = DEMO / "FuzzyAP_CodeLogic.srt"
    path.write_text("\n".join(lines), encoding="utf-8-sig")
    return path


def build_md() -> Path:
    sync_timings_from_video()
    total = BEATS[-1][1]
    short_total = SHORT[-1][1]
    out = [
        "# 代码讲解（按老师要求：讲逻辑、讲怎么做的、讲为什么结果更好）",
        "",
        "> 老师的原话：*the demo video is to explain about the code … show me the logic, "
        "how you [did it] … how the algorithm solves the problem and gets a better result.*",
        "> 所以这个视频不是念指标，而是按一条因果链走：**问题 → 规则的设计逻辑 → 代码怎么算 → "
        "安全层 → 怎么证明更好 → 怎么校验**。",
        "",
        "两个时长，选一个录：",
        "",
        f"| 版本 | 时长 | 字幕文件 | 适合 |",
        "|---|---|---|---|",
        f"| **完整逻辑版**（推荐） | {total // 60} 分 {total % 60:02d} 秒 | "
        "`demo/FuzzyAP_CodeLogic.srt` | 老师要看\"逻辑\"，这一版讲清楚每一步为什么 |",
        f"| 精简版 | {short_total} 秒 | 无（照下面第 5 节念） | 时间被压到 1 分钟内时 |",
        "",
        "## 二、录制前准备（2 分钟）",
        "",
        "1. 编辑器打开 `C:\\Users\\25193\\Desktop\\FuzzyAP_Project`，把字号调到 16–18 pt；",
        "2. 终端和编辑器并排：终端左 2/3，编辑器右 1/3；",
        "3. 编辑器里提前定位到 `fuzzyap/controllers.py` 第 112 行（`build_fuzzy_system`）；",
        "4. 彩排命令：`python demo\\FuzzyAP_LiveDemo.py --quick --no-pause`。",
        "",
        "## 三、完整逻辑版分镜（照着走，每段都指到具体行号）",
        "",
        "| 时间 | 屏幕上展示 | 动作 |",
        "|---|---|---|",
    ]
    for start, end, screen, _en, _zh, action in BEATS:
        out.append(f"| {start // 60}:{start % 60:02d}–{end // 60}:{end % 60:02d} | {screen} | {action} |")
    out += ["", "## 四、完整逻辑版台词", ""]
    for i, (start, end, screen, en, zh, action) in enumerate(BEATS, 1):
        out += [
            f"### {i}. {start // 60}:{start % 60:02d} – {end // 60}:{end % 60:02d}"
            f"　（{len(en.split())} words）",
            "",
            f"**屏幕**：{screen}",
            "",
            f"**EN**：{en}",
            "",
            f"**中文**：{zh}",
            "",
            f"*动作：{action}*",
            "",
        ]
    out += [
        "## 五、精简版台词（约 1 分钟，100 words）",
        "",
        "| 时间 | 指哪行代码 | 英文台词 |",
        "|---|---|---|",
    ]
    for start, end, ref, en, _zh in SHORT:
        out.append(f"| {start // 60}:{start % 60:02d}–{end // 60}:{end % 60:02d} | `{ref}` | {en} |")
    out += ["", "## 六、老师会追问的三个点，提前准备好", "",
            "| 追问 | 回答（一句） |", "|---|---|",
            "| 为什么不用 MPC / PID？ | PID 的增益要手工整定，敏感性一变就失效；规则库是参数化、"
            "可审计的，而且不需要模型辨识。 |",
            "| 25 条规则够吗？ | 5×5 覆盖了偏差与趋势的全部组合，再加规则只提高审计成本，"
            "控制曲面几乎不变。 |",
            "| 结果可信吗？ | 固定随机种子可复现；引擎与 scikit-fuzzy 对齐到 3.3×10⁻⁵ %；"
            "队列实验里参数只整定一次。 |",
            "",
            "## 七、字幕",
            "",
            "`demo/FuzzyAP_CodeLogic.srt` 是完整逻辑版的英文字幕，时间轴与第 4 节一致。",
            "用法：VLC 挂载校对 → 或拖进剪映/Clipchamp 烧录 → 或 YouTube 上传字幕文件。",
            "",
            ]
    path = DOCS / "代码讲解_逻辑版.md"
    path.write_text("\n".join(out), encoding="utf-8")
    return path


if __name__ == "__main__":
    print(build_srt())
    print(build_md())
    words = sum(len(b[3].split()) for b in BEATS)
    print(f"full version: {words} words (~{words / 130:.1f} min at 130 wpm), "
          f"timeline {BEATS[-1][1]} s")
