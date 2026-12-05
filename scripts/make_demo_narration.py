"""Build the code-demo narration (bilingual markdown) and the English SRT."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DEMO = ROOT / "demo"

# (start_seconds, end_seconds, screen, english, chinese, cue)
BEATS = [
    (0, 18, "终端：程序标题三行（FuzzyAP / live demo / pause on）",
     "Hi, this is the code demo of FuzzyAP. I will run one file, in five parts: "
     "the rule base, one inference step, a simulated day, a patient cohort, and the takeaway.",
     "这是 FuzzyAP 的代码演示。我运行一个文件，分五部分：规则库、一次推理、一天的仿真、"
     "患者队列、最后是结论。",
     "打开终端，先不要按 Enter；说完再按"),
    (18, 38, "终端：1. 两个输入、五个语言值、25 条规则网格",
     "Part one: the fuzzy sets. Two inputs — glucose error and trend — five terms each. "
     "The output is an insulin rate between zero and six units per hour. Those sets generate "
     "twenty-five rules: rows are error, columns are trend.",
     "第一部分：模糊集合。两个输入——血糖偏差和趋势——各五个语言值。输出是 0 到 6 U/h 的"
     "胰岛素速率。这些集合生成 25 条规则：行是偏差，列是趋势。",
     "鼠标从上往下划一下规则表"),
    (38, 55, "终端：规则表 + 两行解读（右下角 / 左上角）",
     "Look at two corners. Bottom-right: very high and rising fast — give a lot. "
     "Top-left: very low and falling — stop. Everything in between is a blend of the rules.",
     "看两个角。右下角：极高且快速上升——给很多。左上角：极低且下降——停。中间的格子都是"
     "几条规则的混合。",
     "“blend”这个词可以重读"),
    (55, 75, "终端：2. 130 mg/dL、+0.4；隶属度 0.33 / 0.50；两条规则",
     "Part two: one decision. Glucose is one thirty, trend plus zero point four. "
     "Fuzzification gives zero point three three in Normal and zero point five in High. "
     "Two rules fire, and the centroid is four point four six units per hour.",
     "第二部分：一次决策。血糖 130、趋势 +0.4。模糊化得到“正常”0.33、“偏高”0.50。"
     "两条规则被激活，质心是 4.46 U/h。",
     "三个数字必须念清楚：0.33、0.50、4.46"),
    (75, 90, "终端：五种去模糊化方法对比表",
     "The other defuzzification methods give similar numbers, from four point four to six — "
     "the choice of method is not what makes the controller work.",
     "其他去模糊化方法给出相近结果，从 4.4 到 6——方法的选择不是控制器能工作的关键。",
     "这句话体现你理解方法的边界"),
    (90, 140, "终端：3. 四行指标表（TIR / TBR / TAR / mean / CV / TDI）",
     "Part three: a simulated day, four controllers, meals never announced, averaged over "
     "three seeds. Fixed basal holds thirty-six percent in range. Basal-bolus reaches "
     "seventy-eight, but eight percent of the day is below seventy — that is hypoglycaemia. "
     "PID is sixty-seven. FuzzyAP is seventy point four, with zero time below range.",
     "第三部分：一天的仿真，四组控制器，餐食都不告知，三种子平均。固定基础率只把 36% 的时间"
     "保持在范围内。基础-餐时达到 78%，但 8% 的时间低于 70——那就是低血糖。PID 是 67%。"
     "FuzzyAP 是 70.4%，而且零低血糖。",
     "只念 TIR 与 TBR 两列，别念整张表"),
    (140, 185, "终端：4. 五行患者表（敏感性 0.6–1.6 倍）",
     "Part four: five virtual patients, sensitivity from zero point six to one point six times, "
     "and the settings are frozen after one tuning session. PID falls to sixty-six. "
     "The fixed carb-ratio regimen spends forty-five percent of the day below range on the "
     "most sensitive subject. FuzzyAP holds seventy percent and never goes low.",
     "第四部分：五个虚拟患者，敏感性 0.6 到 1.6 倍，参数只整定一次就冻结。PID 掉到 66%。"
     "固定碳水比例方案在最敏感的患者身上有 45% 的时间处于低血糖。FuzzyAP 保持 70%，从不低血糖。",
     "只读 P1 与 P5 两行；“frozen”要重读"),
    (185, 204, "终端：5. 五条总结",
     "Part five: twenty-five rules, two inputs, one tuning session — plus thirty-four points "
     "of time in range over open loop, no hypoglycaemia, and every output traceable to a rule.",
     "第五部分：25 条规则、两个输入、一次整定——加上比开环多 34 个百分点的达标时间、零低血糖、"
     "以及每个输出都能回溯到一条规则。",
     "这五句是收尾，放慢"),
    (204, 220, "终端：最后两行 + 仓库链接（或切到 PPT 第 25 页）",
     "The code and the report are in the repository. Thanks for watching.",
     "代码和报告都在仓库里。谢谢观看。",
     "说完停两秒再停止录屏"),
]


def srt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int(seconds % 3600 // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def build_srt() -> Path:
    lines = []
    for i, (start, end, _screen, en, _zh, _cue) in enumerate(BEATS, 1):
        lines += [str(i), f"{srt_time(start)} --> {srt_time(end)}", en, ""]
    path = DEMO / "FuzzyAP_LiveDemo.srt"
    path.write_text("\n".join(lines), encoding="utf-8-sig")
    return path


def build_md() -> Path:
    total = BEATS[-1][1]
    out = [
        "# 代码演示视频：分镜 + 台词 + 字幕",
        "",
        "> 这是**录屏跑代码**的版本（不是讲 PPT）。视频里出现的每个数字都由 `demo/FuzzyAP_LiveDemo.py`"
        "现场打印，和报告的表格完全一致。",
        f"> 总时长目标 **{total // 60} 分 {total % 60} 秒**；英文口述（评分表 English speaking 2.5 %）。",
        "",
        "## 一、录之前",
        "",
        "1. 打开这个文件夹：`G:\\cityu\\FuzzyAP_Project`",
        "2. 用编辑器打开 `demo\\FuzzyAP_LiveDemo.py`（VS Code / PyCharm 都行），把字号调到 16–18 pt",
        "3. 开一个终端，先彩排一遍（不停顿、不出图）：",
        "",
        "```bat",
        "cd /d G:\\cityu\\FuzzyAP_Project",
        "python demo\\FuzzyAP_LiveDemo.py --no-pause --no-show",
        "```",
        "",
        "4. 正式录时用下面这条（**每部分会等你按 Enter**，还会弹出对应的图）：",
        "",
        "```bat",
        "python demo\\FuzzyAP_LiveDemo.py",
        "```",
        "",
        "5. 窗口布局：终端占左边 2/3，编辑器占右边 1/3；图窗弹出后拖到编辑器那一侧，不要挡住终端。",
        "",
        "## 二、分镜表（照着走）",
        "",
        "| 时间 | 屏幕上 | 你要做的动作 |",
        "|---|---|---|",
    ]
    for start, end, screen, _en, _zh, cue in BEATS:
        out.append(f"| {start // 60}:{start % 60:02d}–{end // 60}:{end % 60:02d} | {screen} | {cue} |")
    out += ["", "## 三、逐段台词（英文原文 + 中文对照）", ""]
    for i, (start, end, screen, en, zh, cue) in enumerate(BEATS, 1):
        out += [
            f"### {i}. {start // 60}:{start % 60:02d} – {end // 60}:{end % 60:02d}　（{len(en.split())} words）",
            "",
            f"**屏幕**：{screen}",
            "",
            f"**EN**：{en}",
            "",
            f"**中文**：{zh}",
            "",
            f"*动作：{cue}*",
            "",
        ]
    out += [
        "## 四、字幕怎么用",
        "",
        "同目录的 `demo/FuzzyAP_LiveDemo.srt` 是**英文字幕**，时间轴与上面的分镜一致。三种用法：",
        "",
        "- **校对**：用 VLC 播放录好的视频，`字幕 → 添加字幕文件`，检查口型和字幕是否对齐；",
        "- **烧进视频**：放进剪映/Clipchamp 作为字幕轨，导出时勾选“烧录字幕”；",
        "- **不烧也行**：YouTube 支持上传 `.srt`（视频设置 → 字幕 → 上传文件），分数一样。",
        "",
        "如果想让字幕也显示中文，把本文件的“中文”行按同样时间点做成第二份 SRT 即可（我可以代做）。",
        "",
        "## 五、常见问题",
        "",
        "| 情况 | 处理 |",
        "|---|---|",
        "| 跑起来没停顿 | 用了 `--no-pause`；正式录去掉这个参数 |",
        "| 图窗没弹出 | 用了 `--no-show`；去掉即可（需要 matplotlib 有图形后端） |",
        "| 图窗挡住终端 | 提前把图窗拖到右边，记住位置，后续会开在同一位置 |",
        "| 数字念错 | 只背 5 个：36.4 / 78.6 但 8 % / 67.3 / **70.4 且 0 %** / 45 % |",
        "| 超时 | 第三、四部分只念 TIR 和 TBR 两列，其余让屏幕自己说 |",
        "",
    ]
    path = DOCS / "代码演示台词.md"
    path.write_text("\n".join(out), encoding="utf-8")
    return path


if __name__ == "__main__":
    print(build_srt())
    print(build_md())
    words = sum(len(b[3].split()) for b in BEATS)
    print(f"english words: {words}  (~{words / 130:.1f} min at 130 wpm)")
