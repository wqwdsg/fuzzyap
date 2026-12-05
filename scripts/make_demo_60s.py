"""Build the one-minute code-demo narration (docx-free markdown) and its SRT."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DEMO = ROOT / "demo"

# (start, end, screen, english, chinese, action)
BEATS = [
    (0, 8, "终端已打开，运行：python demo\\FuzzyAP_LiveDemo.py --quick",
     "This is FuzzyAP in one minute: the rule base, one decision, and the result.",
     "这是一分钟版的 FuzzyAP：规则库、一次决策、以及结果。",
     "说完再按 Enter"),
    (8, 25, "第 1 段：25 条规则网格 + 右下/左上解读",
     "Twenty-five rules. Rows are glucose error, columns are trend. Bottom right: high and "
     "rising fast, give a lot. Top left: low and falling fast, stop.",
     "25 条规则。行是血糖偏差，列是趋势。右下角：高且上升，给很多。左上角：低且下降，停。",
     "鼠标在表格上划一下，说完按 Enter"),
    (25, 38, "第 2 段：0.33 / 0.50 / 两条规则 / centroid = 4.46 U/h",
     "Glucose one thirty, rising zero point four: two rules fire, centroid four point four "
     "six units per hour.",
     "血糖 130、上升 0.4：两条规则被激活，质心 4.46 U/h。",
     "三个数字念清楚，说完按 Enter"),
    (38, 55, "第 3 段：四行指标表（TIR / TBR / TAR / mean）",
     "Three days, meals never announced, four controllers. Open loop thirty-six percent in "
     "range. Basal-bolus reaches seventy-eight, but eight percent of the day is below "
     "seventy, that is hypoglycaemia. PID is sixty-seven.",
     "三天、餐食不告知、四组控制器。开环 36% 达标；基础-餐时 78%，但 8% 的时间低于 70，"
     "也就是低血糖；PID 是 67%。",
     "只念 TIR 与 TBR 两列，说完按 Enter"),
    (55, 61, "takeaway 三行：36.4 → 70.4，0 % 低血糖",
     "FuzzyAP: seventy point four, zero below seventy. Links in the repository.",
     "FuzzyAP：70.4%，而且零时间低于 70。链接在仓库里。",
     "说完停两秒再停止录屏"),
]

CUE_CARD = """FuzzyAP  1-minute cue card
0:00  intro      rules, one decision, the result
0:08  rules      25 rules · bottom right give · top left stop
0:25  inference  130 / +0.4 → 0.33 & 0.50 → 4.46 U/h
0:38  results    36 open loop · 78 but 8% low · 67 PID
0:55  close      70.4 and 0% below 70 · links
"""


def srt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int(seconds % 3600 // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def build_srt() -> Path:
    lines = []
    for i, (start, end, _s, en, _z, _a) in enumerate(BEATS, 1):
        lines += [str(i), f"{srt_time(start)} --> {srt_time(end)}", en, ""]
    path = DEMO / "FuzzyAP_LiveDemo_60s.srt"
    path.write_text("\n".join(lines), encoding="utf-8-sig")
    return path


def build_md() -> Path:
    total = BEATS[-1][1]
    out = [
        "# 代码演示（1 分钟版）：分镜 + 台词 + 字幕",
        "",
        "> 录屏跑 `demo/FuzzyAP_LiveDemo.py --quick`，只讲三段：规则库、一次推理、四组对比。",
        f"> 总长约 **{total} 秒**；字幕文件：`demo/FuzzyAP_LiveDemo_60s.srt`。",
        "",
        "## 录制命令",
        "",
        "```bat",
        "cd /d G:\\cityu\\FuzzyAP_Project",
        "python demo\\FuzzyAP_LiveDemo.py --quick              :: 正式录：4 次 Enter（每段前一次）",
        "python demo\\FuzzyAP_LiveDemo.py --quick --no-pause   :: 彩排：不停顿",
        "```",
        "",
        "> 如果老师要求“代码演示”的完整版（5 段、约 3 分半），用不带 `--quick` 的命令，"
        "台词见 `docs/代码演示台词.md`。",
        "",
        "## 分镜表",
        "",
        "| 时间 | 屏幕上 | 动作 |",
        "|---|---|---|",
    ]
    for start, end, screen, _en, _zh, action in BEATS:
        out.append(f"| {start // 60}:{start % 60:02d}–{end // 60}:{end % 60:02d} | {screen} | {action} |")
    out += ["", "## 逐段台词", ""]
    for i, (start, end, screen, en, zh, action) in enumerate(BEATS, 1):
        out += [
            f"### {i}. {start // 60}:{start % 60:02d} – {end // 60}:{end % 60:02d}（{len(en.split())} words）",
            "",
            f"**EN**：{en}",
            "",
            f"**中文**：{zh}",
            "",
            f"*动作：{action}*",
            "",
        ]
    out += [
        "## 一页提词卡（打印）",
        "",
        "```",
        CUE_CARD.rstrip(),
        "```",
        "",
        "## 字幕用法",
        "",
        "- **校对**：录像后在 VLC 里挂 `demo/FuzzyAP_LiveDemo_60s.srt`，检查对齐；",
        "- **烧录**：拖进剪映 / Clipchamp 作为字幕轨；",
        "- **不烧**：YouTube 上传字幕文件即可，评分一样。",
        "",
        "## 三个数字别念错",
        "",
        "| 数字 | 说法 |",
        "|---|---|",
        "| 4.46 U/h | \"four point four six units per hour\" |",
        "| 70.4 % | \"seventy point four percent\" |",
        "| 8 % 低血糖 | \"eight percent below seventy — hypoglycaemia\" |",
        "",
    ]
    path = DOCS / "代码演示_1分钟.md"
    path.write_text("\n".join(out), encoding="utf-8")
    return path


if __name__ == "__main__":
    print(build_srt())
    print(build_md())
    words = sum(len(b[3].split()) for b in BEATS)
    print(f"english words: {words}  (~{words / 130:.1f} min at 130 wpm)")
