"""Render a code-walkthrough video: real source excerpts + terminal output + voice-over.

    python scripts/make_code_walkthrough_video.py
    -> FuzzyAP_CodeWalkthrough.mp4

The frames imitate a screen recording: an editor panel with the actual lines of
the repository, a terminal panel with the real demo output, English narration
(Windows SAPI) and burned-in subtitles.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(r"C:\Users\25193\Desktop\FuzzyAP_repo")
BUILD = ROOT / "build_video" / "walkthrough"
TTS_PS1 = ROOT / "scripts" / "tts_zh.ps1"
OUT = ROOT / "FuzzyAP_CodeWalkthrough.mp4"

W, H = 1280, 720
EDITOR_BG = (30, 33, 39)
EDITOR_BAR = (40, 44, 52)
TERM_BG = (12, 12, 12)
TERM_BAR = (45, 45, 48)
TEXT = (171, 178, 191)
LINENO = (75, 82, 99)
COMMENT = (92, 99, 112)
STRING = (152, 195, 121)
KEYWORD = (198, 120, 221)
NUMBER = (209, 154, 102)
FUNC = (97, 175, 239)
HILITE = (97, 175, 239, 45)
SUB_FONT = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 21)
CODE_FONT = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 15)
CODE_BOLD = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 15)
CODE_ITALIC = ImageFont.truetype(r"C:\Windows\Fonts\consolai.ttf", 15)
TERM_FONT = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 15)
APP_FONT = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
BIG_FONT = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 40)
MID_FONT = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 22)

LINE_H = 21
CODE_TOP = 60
MAX_LINES = 25

# (beat_index, narration)
BEATS = [
    "This video explains the code. The whole controller is one function of the glucose "
    "reading: it takes the CGM value, and returns an insulin rate between zero and six "
    "units per hour.",
    "The logic is the clinician's, written down. Two inputs, error and trend, five terms "
    "each. That gives twenty-five rules: rows are error, columns are trend. High and rising "
    "means more insulin, low and falling means stop. No physiological model is fitted.",
    "One decision is computed in three steps: fuzzify the inputs, clip and aggregate the "
    "rules with a maximum, then take the centroid. For glucose one thirty and a rising "
    "trend, two rules fire and the centroid is four point four six units per hour.",
    "The fuzzy block alone is not safe, so the logic has a second layer after it. Suspend "
    "below eighty. Suspend if the thirty-minute projection falls below ninety. Six units an "
    "hour ceiling, one unit per cycle rate limit, and a dose cap. This layer is deterministic, "
    "so a wrong rule can never become an unsafe command.",
    "To prove the logic works, the same simulator runs four controllers on identical "
    "information: no meal announcements. Open loop holds thirty-six percent of the day in "
    "range. Basal-bolus reaches seventy-eight, but eight percent of the day is below seventy, "
    "which is hypoglycaemia. PID is sixty-seven. FuzzyAP is seventy point four, with zero "
    "time below range.",
    "Two checks close the loop. My engine reproduces the tutorial fan example to three point "
    "three times ten to the minus five percent against scikit-fuzzy. And on five virtual "
    "patients with sensitivity from zero point six to one point six, settings tuned once and "
    "frozen, FuzzyAP holds seventy percent with zero time below range, while the fixed carb "
    "ratio falls to forty-five percent below range.",
]

# scene kinds: ("code", file, first_line, n_lines, highlight_a, highlight_b, title)
#              ("term", first_line, n_lines, title)
#              ("end", "", 0, 0, 0, 0, "")
SCENES = [
    # beat 0 - what the controller is
    (0.00, "code", "fuzzyap/controllers.py", 112, 18, 112, 113, "x"),
    (0.45, "code", "fuzzyap/controllers.py", 112, 22, 0, 0, "x"),
    # beat 1 - the rule design
    (1.00, "code", "fuzzyap/controllers.py", 118, 18, 118, 131, "x"),
    (1.40, "code", "fuzzyap/controllers.py", 132, 16, 132, 143, "x"),
    (1.75, "code", "fuzzyap/controllers.py", 145, 22, 147, 152, "x"),
    # beat 2 - one decision, then the printed result
    (2.00, "code", "fuzzyap/fis.py", 222, 15, 222, 228, "x"),
    (2.35, "code", "fuzzyap/fis.py", 191, 11, 196, 198, "x"),
    (2.65, "code", "fuzzyap/fis.py", 202, 12, 206, 207, "x"),
    (2.90, "term", "", 0, 0, 0, 0, "x"),
    # beat 3 - the safety layer
    (3.00, "code", "fuzzyap/controllers.py", 209, 20, 222, 231, "x"),
    (3.50, "code", "fuzzyap/controllers.py", 229, 18, 232, 243, "x"),
    # beat 4 - the fair comparison
    (4.00, "code", "fuzzyap/study.py", 64, 14, 65, 71, "x"),
    (4.35, "code", "fuzzyap/study.py", 77, 15, 79, 90, "x"),
    (4.75, "term", "", 0, 0, 0, 0, "x"),
    # beat 5 - how the logic was checked
    (5.00, "code", "scripts/validation.py", 36, 14, 39, 45, "x"),
    (5.45, "end", "", 0, 0, 0, 0, ""),
]

TERM_INFER = [
    "$ python demo/FuzzyAP_LiveDemo.py --quick",
    "",
    "--- one decision: 130 mg/dL, trend +0.4 mg/dL/min ---",
    "  mu(Normal) = 0.33    mu(High) = 0.50    mu(Rising) = 0.80",
    "  rule: Normal  AND Rising  -> High      alpha = 0.33",
    "  rule: High    AND Rising  -> VeryHigh  alpha = 0.50",
    "  centroid = 4.46 U/h",
]

TERM_METRICS = [
    "$ python demo/FuzzyAP_LiveDemo.py --quick",
    "",
    "--- 3 days, 3 unannounced meals, 4 controllers, 3 seeds ---",
    "controller      TIR  TBR<70    TAR   mean",
    "fixed basal    36.4     0.0   63.6  203.2",
    "basal-bolus    78.6     8.0   13.5  116.2",
    "PID            67.3     0.0   32.7  156.2",
    "FuzzyAP        70.4     0.0   29.6  147.4",
]


def ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"failed: {cmd[:6]}\n{proc.stderr[-900:]}")


def probe(path: Path) -> float:
    proc = subprocess.run([ffmpeg(), "-i", str(path)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError("duration unknown: " + str(path))


def stream_end(path: Path) -> float:
    """Last timestamp of the video stream, without decoding it."""
    proc = subprocess.run([ffmpeg(), "-i", str(path), "-map", "0:v", "-c", "copy",
                           "-f", "null", "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    stamps = re.findall(r"time=(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not stamps:
        return 0.0
    h, m, s = stamps[-1]
    return int(h) * 3600 + int(m) * 60 + float(s)


# ---------------------------------------------------------------- drawing --- #
TOKEN_RE = re.compile(
    r"(#.*$)|('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")|"
    r"\b(def|class|return|if|elif|else|for|while|in|not|and|or|lambda|None|True|False|"
    r"import|from|as|continue|break|raise|with|pass|is)\b|"
    r"\b(\d+\.?\d*)\b|(\b[A-Za-z_]\w*(?=\())"
)


def draw_code_line(d: ImageDraw.ImageDraw, y: int, text: str) -> None:
    x = 62
    if not text.strip():
        return
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            seg = text[pos:m.start()]
            d.text((x, y), seg, font=CODE_FONT, fill=TEXT)
            x += CODE_FONT.getlength(seg)
        seg = m.group(0)
        if m.group(1):
            d.text((x, y), seg, font=CODE_ITALIC, fill=COMMENT)
        elif m.group(2):
            d.text((x, y), seg, font=CODE_FONT, fill=STRING)
        elif m.group(3):
            d.text((x, y), seg, font=CODE_BOLD, fill=KEYWORD)
        elif m.group(4):
            d.text((x, y), seg, font=CODE_FONT, fill=NUMBER)
        else:
            d.text((x, y), seg, font=CODE_FONT, fill=FUNC)
        x += CODE_FONT.getlength(seg)
        pos = m.end()
    rest = text[pos:]
    if rest:
        d.text((x, y), rest, font=CODE_FONT, fill=TEXT)


def window(lines: list[str], first: int, n: int) -> list[tuple[int, str]]:
    start = max(1, min(first, max(1, len(lines) - n + 1)))
    return [(i + 1, lines[i]) for i in range(start - 1, min(len(lines), start - 1 + n))]


def draw_subtitle(img: Image.Image, d: ImageDraw.ImageDraw, text: str) -> None:
    if not text:
        return
    wrapped = textwrap.wrap(text, width=62)
    line_h = 27
    block = len(wrapped) * line_h + 16
    top = H - block - 10
    band = Image.new("RGBA", (W, block + 10), (0, 0, 0, 160))
    img.paste(Image.alpha_composite(
        img.crop((0, top, W, top + block + 10)).convert("RGBA"), band).convert("RGB"), (0, top))
    d = ImageDraw.Draw(img)
    for i, line in enumerate(wrapped):
        tw = d.textlength(line, font=SUB_FONT)
        x = (W - tw) / 2
        y = top + 8 + i * line_h
        d.text((x + 1, y + 1), line, font=SUB_FONT, fill=(0, 0, 0))
        d.text((x, y), line, font=SUB_FONT, fill=(255, 255, 255))


def draw_editor(scene, subtitle: str) -> Image.Image:
    _, _, rel, first, n, ha, hb, _ = scene
    lines = (REPO / rel).read_text(encoding="utf-8").splitlines()
    img = Image.new("RGB", (W, H), EDITOR_BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 34], fill=EDITOR_BAR)
    d.text((20, 9), rel + "   " + f"lines {first}-{first + n - 1}", font=APP_FONT,
           fill=(200, 205, 215))

    shown = window(lines, first, n)
    if ha and hb:
        y0 = CODE_TOP + (ha - shown[0][0]) * LINE_H - 3
        y1 = CODE_TOP + (hb - shown[0][0] + 1) * LINE_H + 1
        overlay = Image.new("RGBA", (W - 40, max(6, int(y1 - y0))), HILITE)
        img.paste(Image.alpha_composite(
            img.crop((20, int(y0), W - 20, int(y0) + overlay.height)).convert("RGBA"),
            overlay).convert("RGB"), (20, int(y0)))
        d = ImageDraw.Draw(img)

    y = CODE_TOP
    for num, text in shown:
        d.text((26, y), f"{num:>4}", font=CODE_FONT, fill=LINENO)
        draw_code_line(d, y, text.replace("\t", "    "))
        y += LINE_H
    draw_subtitle(img, d, subtitle)
    return img


def draw_terminal(scene, subtitle: str, lines: list[str]) -> Image.Image:
    img = Image.new("RGB", (W, H), TERM_BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 34], fill=TERM_BAR)
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([16 + i * 18, 12, 26 + i * 18, 22], fill=color)
    d.text((80, 9), "Command Prompt", font=APP_FONT, fill=(224, 224, 224))

    y = 58
    for line in lines:
        color = TEXT
        if line.startswith("---"):
            color = (120, 170, 120)
        elif "centroid" in line or line.startswith("FuzzyAP"):
            color = (86, 200, 255)
        elif line.startswith("$"):
            color = (200, 200, 200)
        d.text((24, y), line, font=TERM_FONT, fill=color)
        y += 24
    draw_subtitle(img, d, subtitle)
    return img


def draw_end(subtitle: str) -> Image.Image:
    img = Image.new("RGB", (W, H), (24, 26, 31))
    d = ImageDraw.Draw(img)
    d.text((80, 120), "FuzzyAP", font=BIG_FONT, fill=(186, 27, 77))
    d.text((80, 180), "25 rules · 2 inputs · one tuning session", font=MID_FONT,
           fill=(200, 205, 215))
    rows = [("open loop", "36.4 % in range"),
            ("basal-bolus", "78.6 %, but 8.0 % below 70"),
            ("PID", "67.3 % in range"),
            ("FuzzyAP", "70.4 % in range, 0.0 % below 70")]
    y = 232
    for name, value in rows:
        color = (86, 200, 255) if name == "FuzzyAP" else (170, 176, 188)
        d.text((80, y), f"{name:<12}", font=CODE_FONT, fill=color)
        d.text((300, y), value, font=CODE_FONT, fill=color)
        y += 30
    d.text((80, 392), "code + figures + checks:", font=MID_FONT, fill=(150, 156, 168))
    d.text((80, 422), "github.com/wqwdsg/fuzzyap", font=CODE_BOLD, fill=(97, 175, 239))
    d.text((80, 458), "engine checked against scikit-fuzzy: 3.3e-05 % max deviation",
           font=MID_FONT, fill=(120, 126, 138))
    draw_subtitle(img, d, subtitle)
    return img


# ------------------------------------------------------------------- main --- #
def main() -> None:
    if BUILD.exists():
        shutil.rmtree(BUILD)
    (BUILD / "frames").mkdir(parents=True)
    (BUILD / "text").mkdir()

    for i, text in enumerate(BEATS, 1):
        (BUILD / "text" / f"{i}.txt").write_text(text, encoding="utf-8")
    proc = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                           "-File", str(TTS_PS1), "-Dir", str(BUILD / "text"),
                           "-Voice", "Microsoft Zira Desktop"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(proc.stdout.strip() or proc.stderr[-500:])

    durs = [probe(BUILD / "text" / f"{i}.wav") for i in range(1, len(BEATS) + 1)]
    starts = []
    clock = 0.0
    for d in durs:
        starts.append(clock)
        clock += d + 1.0
    total = clock + 1.5
    print("beat starts:", [round(s, 1) for s in starts], "total", round(total, 1))

    # scenes -> (absolute time, kind, payload, beat)
    timeline = []
    for entry in SCENES:
        rel_t, kind = entry[0], entry[1]
        rest = list(entry[2:])
        beat = min(int(rel_t), len(BEATS) - 1)
        base = starts[beat]
        nxt = starts[beat + 1] if beat + 1 < len(BEATS) else total
        t = base + (rel_t - beat) * (nxt - base) * 0.55
        timeline.append((round(t, 2), kind, rest, beat))
    timeline.sort(key=lambda x: x[0])

    # terminal reveals: each line 0.28 s apart
    frames = []
    for i, (t, kind, rest, beat) in enumerate(timeline):
        nxt = timeline[i + 1][0] if i + 1 < len(timeline) else total
        if nxt <= t:
            nxt = t + 0.5
        subtitle = BEATS[beat]
        scene = (t, kind, *rest)
        if kind == "code":
            frames.append((draw_editor(scene, subtitle), nxt - t))
        elif kind == "term":
            source = TERM_INFER if beat == 2 else TERM_METRICS
            for k in range(1, len(source) + 1):
                sub_t = t + (k - 1) * 0.28
                if sub_t >= nxt:
                    break
                sub_end = min(nxt, t + k * 0.28) if k < len(source) else nxt
                frames.append((draw_terminal(scene, subtitle, source[:k]),
                               max(0.1, sub_end - sub_t)))
        else:
            frames.append((draw_end(subtitle), nxt - t))

    print(f"{len(frames)} frames")
    listing = []
    for i, (img, dur) in enumerate(frames):
        path = BUILD / "frames" / f"f{i:04d}.png"
        img.save(path)
        listing.append(f"file '{path.as_posix()}'\nduration {max(0.05, dur):.2f}")
    last = BUILD / "frames" / f"f{len(frames):04d}.png"
    frames[-1][0].save(last)
    listing.append(f"file '{last.as_posix()}'")
    (BUILD / "frames" / "list.txt").write_text("\n".join(listing), encoding="utf-8")

    inputs, filters = [], []
    for i in range(len(BEATS)):
        inputs += ["-i", str(BUILD / "text" / f"{i + 1}.wav")]
        filters.append(f"[{i + 1}:a]adelay={int(starts[i] * 1000)}:all=1[a{i + 1}]")
    mixed = "".join(f"[a{i + 1}]" for i in range(len(BEATS)))
    filters.append(f"{mixed}amix=inputs={len(BEATS)}:duration=longest:normalize=0,"
                   f"apad=whole_dur={total:.2f}[aout]")

    run([ffmpeg(), "-y", "-f", "concat", "-safe", "0",
         "-i", str(BUILD / "frames" / "list.txt")] + inputs + [
        "-filter_complex", ";".join(filters),
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-r", "25", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-t", f"{total:.2f}", "-movflags", "+faststart", str(OUT)])

    # the concat demuxer can end the final still early: hold it until the audio ends
    end = stream_end(OUT)
    if end < total - 0.5:
        pad = total - end + 0.2
        tmp = OUT.with_name(OUT.stem + "_padded.mp4")
        run([ffmpeg(), "-y", "-i", str(OUT),
             "-vf", f"tpad=stop_mode=clone:stop_duration={pad:.2f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "copy", "-t", f"{total:.2f}", "-movflags", "+faststart", str(tmp)])
        tmp.replace(OUT)
        print(f"padded final still by {pad:.1f} s (video ended at {end:.1f} s)")

    srt = []
    for i, (s, d) in enumerate(zip(starts, durs), 1):
        end = starts[i] if i < len(starts) else total

        def stamp(x: float) -> str:
            h = int(x // 3600)
            m = int(x % 3600 // 60)
            return f"{h:02d}:{m:02d}:{x % 60:06.3f}".replace(".", ",")

        srt += [str(i), f"{stamp(s)} --> {stamp(end)}", BEATS[i - 1], ""]
    (OUT.with_suffix(".srt")).write_text("\n".join(srt), encoding="utf-8-sig")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1048576:.1f} MB, {total:.1f} s)")


if __name__ == "__main__":
    main()
