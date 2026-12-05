"""Build a narrated explainer video from the rendered slides (Chinese or English).

    python scripts/make_explainer_video.py            # 中文版
    python scripts/make_explainer_video.py --lang en  # English version

Output:
    zh -> <project>/FuzzyAP_讲解视频.mp4   (+ .srt, docs/讲解视频时间轴.md)
    en -> <project>/FuzzyAP_Explainer_EN.mp4 (+ .srt, docs/Explainer_Timeline_EN.md)

Needs: imageio-ffmpeg (bundled ffmpeg) and a Windows SAPI voice.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build_video"
TTS_PS1 = ROOT / "scripts" / "tts_zh.ps1"

LANG = "en" if "--lang" in sys.argv and "en" in sys.argv else "zh"

CONFIG = {
    "zh": {
        "slides": ROOT / "render_cityu_cn",
        "pattern": "幻灯片{n}.PNG",
        "voice": "Microsoft Huihui Desktop",
        "out": ROOT / "FuzzyAP_讲解视频.mp4",
        "timeline": ROOT / "docs" / "讲解视频时间轴.md",
        "title": "讲解视频时间轴",
        "headers": ("时间", "对应页面", "旁白"),
    },
    "en": {
        "slides": ROOT / "render_cityu",
        "pattern": "幻灯片{n}.PNG",
        "voice": "Microsoft Zira Desktop",
        "out": ROOT / "FuzzyAP_Explainer_EN.mp4",
        "timeline": ROOT / "docs" / "Explainer_Timeline_EN.md",
        "title": "Explainer video timeline",
        "headers": ("Time", "Slide", "Narration"),
    },
}[LANG]

SCRIPT_ZH = [
    (1, "这是 FuzzyAP 项目的讲解视频。题目是：用模糊逻辑做一个闭环胰岛素自动输注系统，"
        "让算法代替患者，自动决定每一刻该打多少胰岛素。"),
    (4, "先看问题有多大。二零二一年全球约有八百四十万 1 型糖尿病患者，到二零四零年预计翻一倍。"
        "而国际共识要求：血糖在 70 到 180 之间的时间要超过百分之七十。"
        "但患者的日常是每天四到十次手动决策：估碳水、给剂量、等两小时、再补打。"),
    (5, "现有自动化有三个缺口。第一，开环看不见血糖，固定基础率在生病或运动时就错。"
        "第二，PID 依赖模型和手工整定的增益，敏感性一变就失效。"
        "第三，商用闭环要求提前告知餐食，而没告知的餐食正是餐后高血糖的主因。"
        "所以研究问题是：只读血糖偏差和趋势的二十五条模糊规则，能否比 PID 更好，而且不引发低血糖。"),
    (9, "解决思路是把医生的判断写成规则，而不是写生理模型。"
        "三句话：血糖高还在升就加；高但快速下降就收手；低还在降就停。"
        "三句话变成二十五条规则，每五分钟执行一次。"
        "为什么选模糊逻辑？因为另外四个教程都是优化器或需要大量数据，只有它能实时、可解释地做控制。"),
    (10, "系统架构从左到右：传感器每五分钟采样，预处理做平滑和趋势，进入模糊控制器，"
         "再进入安全监督层，最后是胰岛素泵。两个关键点：安全层在模糊推理之后，不能被覆盖；"
         "整个循环和采样周期同步。"),
    (14, "这是核心：二十五条规则组成的表格。行是血糖偏差，从极低到极高；列是趋势；"
         "格子是输出的胰岛素速率。举例：血糖一百三，趋势上升零点四，"
         "偏差属于正常零点三三、偏高零点五，两条规则被激活，质心算出来是四点四六单位每小时。"),
    (15, "这张图把刚才那一步拆开看。左：偏差映射成隶属度；中：趋势映射成隶属度；"
         "右：两条规则各自截断，取大汇总，再算质心。中间那个凹陷就是两条规则在折中，不是查表。"),
    (19, "结果先看一天。三餐四十二、七十二、七十五克碳水，都没有提前告知。"
         "灰线是固定基础率，一路冲到三百以上；橙线是完美计碳的基础餐时，峰值压下来了，"
         "但有百分之八的时间低于七十，也就是低血糖；青线是我的模糊控制器，"
         "达标百分之七十，而且从来没有低于七十。"),
    (20, "三天统计：开环百分之三十六，基础餐时百分之七十八但百分之八低血糖，"
         "PID 百分之六十七，模糊控制器百分之七十点四，且零低血糖。"
         "这里要诚实：完美计碳的方案达标率仍更高，但它要求用户每次准确算碳水，而我不依赖用户输入。"),
    (21, "真正的考验是五个患者：敏感性相差两点六倍，参数只在第一个患者上整定过一次。"
         "结果 PID 掉到百分之六十六；基础餐时在第五位患者身上有百分之四十五的时间处于低血糖；"
         "而模糊控制器保持百分之七十达标，全程零低血糖。"),
    (23, "必须说清楚局限：这是仿真，每个敏感性档位只有一个虚拟患者；主结果没有运动、生病、"
         "传感器故障；胰岛素用量偏高；也没有泵故障测试。"),
    (24, "结论：二十五条规则的模糊控制器在未告知餐食的条件下超过 PID 和开环，全程没有低血糖，"
         "在两点六倍敏感性变化下仍然安全，每个输出都能回溯到规则。"
         "影响有三点：减少碳水计算的负担、安全边界可测试、能跑在单片机上。"),
    (25, "演示视频、代码、Notebook 和幻灯片的链接都在这一页。谢谢观看。"),
]

SCRIPT_EN = [
    (1, "This is FuzzyAP — a fuzzy-logic closed-loop controller for automated insulin "
        "delivery in type one diabetes. The idea: let the algorithm decide, every five "
        "minutes, how much insulin to deliver."),
    (4, "Start with the scale of the problem. About eight point four million people lived "
        "with type one diabetes in twenty twenty-one, and that number is projected to double "
        "by twenty forty. The international consensus asks for more than seventy percent of "
        "time in the seventy to one hundred eighty range. But the daily routine is four to "
        "ten manual decisions: estimate carbs, dose, wait two hours, correct."),
    (5, "Existing automation has three gaps. Open loop is blind — a fixed basal rate cannot "
        "see the glucose it produces. Model-based controllers are brittle — PID depends on "
        "hand-tuned gains, and a sixty percent change in sensitivity breaks them. And meal "
        "announcements are a burden — unannounced meals are the main source of post-meal "
        "hyperglycaemia. So: can twenty-five transparent rules, reading only glucose error "
        "and trend, beat PID without ever causing a low?"),
    (9, "The idea is to encode the clinician, not the physiology. Three sentences a nurse "
        "would say out loud: high and rising, give more; high but falling fast, ease off; "
        "low and still falling, stop. Those become twenty-five rules, running every five "
        "minutes. Why fuzzy logic and not the other four tutorials? The others are optimisers "
        "or data-hungry. Fuzzy logic is the one that can control a real-time loop and stay "
        "auditable."),
    (10, "The architecture runs left to right. The CGM samples every five minutes, signal "
         "conditioning smooths it and fits a trend, the fuzzy controller computes a rate, the "
         "safety supervisor clamps it, and the pump delivers it. Two design decisions matter: "
         "the supervisor sits after the fuzzy block and can never be overruled, and the loop "
         "is synchronous with the sensor."),
    (14, "Here is the core — a twenty-five rule table. Rows are glucose error, columns are "
         "trend, cells are the insulin rate. Walk one example: glucose one thirty, rising "
         "zero point four. Fuzzification gives zero point three three in Normal and zero "
         "point five in High. Two rules fire: one asks for three point two units per hour, "
         "one asks for five. The centroid gives four point four six."),
    (15, "This slide opens that decision up. Left: the error mapped onto membership. Middle: "
         "the trend. Right: both rules clipped, aggregated with maximum, then defuzzified. "
         "The dip in the middle is the system compromising between two rules — not a lookup "
         "table."),
    (19, "Now the results. One day, three meals of forty-two, seventy-two and seventy-five "
         "grams, none announced. Grey is open loop, running above three hundred. Orange is a "
         "perfectly carb-counted basal-bolus: it controls the peaks, but spends eight percent "
         "of the day below seventy, in hypoglycaemia. Turquoise is FuzzyAP — seventy percent "
         "in range, and never below seventy."),
    (20, "Three days of statistics: open loop thirty-six percent; basal-bolus seventy-eight, "
         "but eight percent low; PID sixty-seven; FuzzyAP seventy point four, with zero "
         "hypoglycaemia. And I should be honest: perfect carb counting still wins on time in "
         "range. But it requires the user to count every meal, and FuzzyAP asks nothing from "
         "the user."),
    (21, "The real test is not one patient. These five subjects differ by two point six fold "
         "in insulin sensitivity, and the settings are frozen after a single tuning session. "
         "PID falls to sixty-six. Basal-bolus collapses to forty-five percent time below range "
         "on the most sensitive subject. FuzzyAP holds seventy percent with no lows."),
    (23, "What this does not prove: it is in-silico; one virtual subject per sensitivity class; "
         "no exercise, illness or sensor-fault scenarios in the main table; insulin use is high; "
         "and there is no pump-fault test."),
    (24, "So: twenty-five rules beat PID and open loop on unannounced meals, never caused a "
         "low, stayed safe across a two point six fold sensitivity change, and every output "
         "traces back to a rule a clinician can read. The impact is clinical, safety and "
         "access — it runs on a microcontroller."),
    (25, "The demo video and the code are linked on this page. Thank you."),
]

SCRIPT = SCRIPT_ZH if LANG == "zh" else SCRIPT_EN


def ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"command failed: {cmd}\n{proc.stderr[-800:]}")
    return proc.stdout


def probe_duration(path: Path) -> float:
    ff = ffmpeg().replace("ffmpeg", "ffprobe")
    if Path(ff).exists():
        out = run([ff, "-v", "error", "-show_entries", "format=duration",
                   "-of", "csv=p=0", str(path)])
        return float(out.strip())
    proc = subprocess.run([ffmpeg(), "-i", str(path)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            stamp = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = stamp.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError("cannot determine duration of " + str(path))


def main() -> None:
    slides_dir = CONFIG["slides"]
    pattern = CONFIG["pattern"]
    out = CONFIG["out"]
    missing = [n for n, _ in SCRIPT if not (slides_dir / pattern.format(n=n)).exists()]
    if missing:
        print("missing rendered slides:", missing)
        print(f"run scripts/render_slides.ps1 to export {slides_dir.name}/ first")
        sys.exit(1)

    if BUILD.exists():
        shutil.rmtree(BUILD)
    (BUILD / "text").mkdir(parents=True)
    (BUILD / "seg").mkdir()

    for i, (slide, text) in enumerate(SCRIPT, start=1):
        (BUILD / "text" / f"{i:02d}.txt").write_text(text, encoding="utf-8")

    print(f"synthesising narration ({LANG}, {CONFIG['voice']}) …")
    ps = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                         "-File", str(TTS_PS1), "-Dir", str(BUILD / "text"),
                         "-Voice", CONFIG["voice"]],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(ps.stdout.strip() or ps.stderr[-600:])
    if ps.returncode != 0:
        raise RuntimeError(ps.stderr[-800:])

    print("encoding segments …")
    segments = []
    timeline = []
    clock = 0.0
    lead, tail = 0.35, 0.65
    for i, (slide, text) in enumerate(SCRIPT, start=1):
        wav = BUILD / "text" / f"{i:02d}.wav"
        if not wav.exists():
            raise RuntimeError(f"missing audio for segment {i}")
        dur = probe_duration(wav)
        seg = BUILD / "seg" / f"{i:02d}.mp4"
        run([ffmpeg(), "-y", "-loop", "1", "-framerate", "30",
             "-i", str(slides_dir / pattern.format(n=slide)),
             "-i", str(wav),
             "-af", f"adelay={int(lead * 1000)}:all=1",
             "-t", f"{dur + lead + tail:.2f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
             "-movflags", "+faststart", str(seg)])
        segments.append(seg)
        total = dur + lead + tail
        timeline.append({"index": i, "slide": slide, "text": text,
                         "start": clock, "end": clock + total})
        clock += total
        print(f"   slide {slide:2d}  {dur:5.1f} s  ->  {seg.name}")

    print("concatenating …")
    listing = BUILD / "seg" / "list.txt"
    listing.write_text("\n".join(f"file '{s.as_posix()}'" for s in segments),
                       encoding="utf-8")
    run([ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c", "copy", "-movflags", "+faststart", str(out)])

    def stamp(t: float, comma: bool = True) -> str:
        h, rem = divmod(t, 3600)
        m, s = divmod(rem, 60)
        text = f"{int(h):02d}:{int(m):02d}:{s:06.3f}"
        return text.replace(".", ",") if comma else text

    srt = []
    for item in timeline:
        srt.append(str(item["index"]))
        srt.append(f"{stamp(item['start'])} --> {stamp(item['end'])}")
        srt.append(item["text"])
        srt.append("")
    srt_path = out.with_suffix(".srt")
    srt_path.write_text("\n".join(srt), encoding="utf-8-sig")

    h0, h1, h2 = CONFIG["headers"]
    md = [f"# {CONFIG['title']}", "", f"| {h0} | {h1} | {h2} |", "|---|---|---|"]
    for item in timeline:
        t0 = f"{int(item['start'] // 60)}:{int(item['start'] % 60):02d}"
        t1 = f"{int(item['end'] // 60)}:{int(item['end'] % 60):02d}"
        page = f"第 {item['slide']} 页" if LANG == "zh" else f"slide {item['slide']}"
        md.append(f"| {t0}–{t1} | {page} | {item['text']} |")
    CONFIG["timeline"].write_text("\n".join(md), encoding="utf-8")

    size_mb = out.stat().st_size / 1024 / 1024
    print(f"\ndone: {out}  ({size_mb:.1f} MB, {clock / 60:.1f} min)")
    print(f"subtitles: {srt_path}")
    (BUILD / "meta.json").write_text(json.dumps(
        {"lang": LANG, "segments": timeline, "duration_s": clock},
        ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
