"""Build a 60-second sample video of the code demo.

The frames imitate a screen recording of the terminal: the real output of
`python demo/FuzzyAP_LiveDemo.py --quick` is revealed line by line, with an
English voice-over (Windows SAPI) and burned-in subtitles.

    python scripts/make_demo_video_sample.py
    -> FuzzyAP_Demo_Sample_60s.mp4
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
BUILD = ROOT / "build_video" / "sample"
TTS_PS1 = ROOT / "scripts" / "tts_zh.ps1"
OUT = ROOT / "FuzzyAP_Demo_Sample_60s.mp4"

W, H = 1280, 720
FPS = 30
TERM_BG = (12, 12, 12)
TITLE_BG = (45, 45, 48)
TEXT = (204, 204, 204)
DIM = (140, 140, 140)
ACCENT = (86, 200, 255)
SUB_BG = (0, 0, 0)

FONT_TERM = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 16)
FONT_TERM_B = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 16)
FONT_SUB = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22)
FONT_TITLE = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)

# (start_seconds, narration, subtitle_text) -- subtitle == narration here
BEATS = [
    (0, "This is FuzzyAP in one minute: the rule base, one decision, and the result."),
    (8, "Twenty-five rules. Rows are glucose error, columns are trend. "
        "Bottom right: high and rising fast, give a lot. Top left: low and falling fast, stop."),
    (25, "Glucose one thirty, rising zero point four: two rules fire, "
         "centroid four point four six units per hour."),
    (38, "Three days, meals never announced, four controllers. Open loop thirty-six percent "
         "in range. Basal-bolus reaches seventy-eight, but eight percent of the day is below "
         "seventy, that is hypoglycaemia. PID is sixty-seven."),
    (55, "FuzzyAP: seventy point four, zero below seventy. Links in the repository."),
]


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"failed: {cmd}\n{proc.stderr[-900:]}")


def ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def probe(path: Path) -> float:
    proc = subprocess.run([ffmpeg(), "-i", str(path)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            stamp = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = stamp.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError("duration unknown: " + str(path))


# ---------------------------------------------------------------- output --- #
def demo_output() -> list[str]:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "demo" / "FuzzyAP_LiveDemo.py"), "--quick",
         "--no-pause", "--no-show"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr[-900:])
    return proc.stdout.splitlines()


def split_sections(lines: list[str]) -> dict[str, list[str]]:
    """Group the captured output into the four visual blocks."""
    blocks: dict[str, list[str]] = {"intro": [], "rules": [], "infer": [], "run": [],
                                    "take": []}
    current = "intro"
    for line in lines:
        s = line.strip()
        if s.startswith("--- the rule base"):
            current = "rules"
        elif s.startswith("--- one decision"):
            current = "infer"
        elif s.startswith("--- 3 days"):
            current = "run"
        elif s.startswith("--- takeaway"):
            current = "take"
        blocks[current].append(line)
    return blocks


def schedule(blocks: dict[str, list[str]], starts: list[float],
             durs: list[float], total: float) -> list[tuple[float, list[str], int]]:
    """Return (time, visible_lines, active_beat) steps."""
    steps: list[tuple[float, list[str], int]] = []
    shown: list[str] = []
    t = 0.0

    def push(at: float, line: str, beat: int) -> None:
        shown.append(line)
        steps.append((round(at, 2), list(shown), beat))

    # beat 0: prompt + command, then the two title lines
    shown.append(r"PS G:\cityu\FuzzyAP_Project> python demo\FuzzyAP_LiveDemo.py --quick")
    steps.append((0.0, list(shown), 0))
    for i, line in enumerate(blocks["intro"]):
        push(2.2 + i * 0.9, line, 0)

    # beat 1: rule base, revealed quickly
    for i, line in enumerate(blocks["rules"]):
        push(starts[1] + 0.4 + i * 0.18, line, 1)

    # beat 2: one inference
    for i, line in enumerate(blocks["infer"]):
        push(starts[2] + 0.4 + i * 0.3, line, 2)

    # beat 3: the run, with the progress dots animated
    run_lines = blocks["run"]
    for i, line in enumerate(run_lines):
        if line.startswith("  running"):
            base = line.rstrip(". ")
            for k in range(1, 4):
                push(starts[3] + 0.5 + i * 1.9 + k * 0.45, base + "." * k, 3)
        else:
            push(starts[3] + 0.5 + i * 1.9, line, 3)

    # beat 4: takeaway
    for i, line in enumerate(blocks["take"]):
        push(starts[4] + 0.4 + i * 0.8, line, 4)

    steps.sort(key=lambda s: s[0])
    # clip the tail
    steps = [s for s in steps if s[0] < total]
    steps.append((round(total, 2), steps[-1][1], steps[-1][2]))
    return steps


# ----------------------------------------------------------------- frame --- #
def draw_frame(lines: list[str], beat: int, subtitle: str) -> Image.Image:
    img = Image.new("RGB", (W, H), TERM_BG)
    d = ImageDraw.Draw(img)

    # window title bar
    d.rectangle([0, 0, W, 34], fill=TITLE_BG)
    d.ellipse([16, 12, 26, 22], fill=(255, 95, 86))
    d.ellipse([34, 12, 44, 22], fill=(255, 189, 46))
    d.ellipse([52, 12, 62, 22], fill=(39, 201, 63))
    title = "Command Prompt - python demo\\FuzzyAP_LiveDemo.py --quick"
    d.text((80, 9), title, font=FONT_TITLE, fill=(224, 224, 224))

    # terminal text (last 24 lines to fit)
    y = 52
    shown = lines[-24:]
    for line in shown:
        color = TEXT
        if line.startswith("===") or line.startswith("---"):
            color = (120, 170, 120)
        elif line.startswith("  running"):
            color = DIM
        elif "centroid" in line or "FuzzyAP " in line or line.startswith("FuzzyAP"):
            color = ACCENT
        if line.startswith("PS "):
            d.text((24, y), "PS G:\\cityu\\FuzzyAP_Project>", font=FONT_TERM, fill=DIM)
            d.text((24, y + 20), line[3:], font=FONT_TERM_B, fill=(240, 240, 240))
            y += 44
            continue
        d.text((24, y), line, font=FONT_TERM, fill=color)
        y += 21

    # cursor
    if shown:
        last = shown[-1]
        if last.startswith("PS "):
            cx = 24 + FONT_TERM.getlength(last[3:])
        else:
            cx = 24 + FONT_TERM.getlength(last)
        cy = y - 21 if not last.startswith("PS ") else y - 24
        d.rectangle([cx + 2, cy + 1, cx + 10, cy + 17], fill=(220, 220, 220))

    # subtitle band
    if subtitle:
        wrapped = textwrap.wrap(subtitle, width=64)
        line_h = 28
        block_h = len(wrapped) * line_h + 18
        top = H - block_h - 14
        band = Image.new("RGBA", (W, block_h + 14), (0, 0, 0, 150))
        img.paste(Image.alpha_composite(img.crop((0, top, W, top + block_h + 14)).convert("RGBA"),
                                        band).convert("RGB"), (0, top))
        d = ImageDraw.Draw(img)
        for i, text in enumerate(wrapped):
            tw = d.textlength(text, font=FONT_SUB)
            x = (W - tw) / 2
            y2 = top + 9 + i * line_h
            d.text((x + 1, y2 + 1), text, font=FONT_SUB, fill=(0, 0, 0))
            d.text((x, y2), text, font=FONT_SUB, fill=(255, 255, 255))
    return img


# ------------------------------------------------------------------- main --- #
def main() -> None:
    if BUILD.exists():
        shutil.rmtree(BUILD)
    (BUILD / "frames").mkdir(parents=True)
    (BUILD / "text").mkdir()

    for i, (_, text) in enumerate(BEATS, 1):
        (BUILD / "text" / f"{i}.txt").write_text(text, encoding="utf-8")
    proc = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                           "-File", str(TTS_PS1), "-Dir", str(BUILD / "text"),
                           "-Voice", "Microsoft Zira Desktop"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(proc.stdout.strip() or proc.stderr[-600:])

    durs = [probe(BUILD / "text" / f"{i}.wav") for i in range(1, len(BEATS) + 1)]
    starts = [b[0] for b in BEATS]
    for i, (s, d) in enumerate(zip(starts, durs)):
        print(f"beat {i + 1}: start {s:5.1f}s  speech {d:5.1f}s  room {s and (starts + [999])[i + 1] - s:5.1f}s")
    total = max(61.0, starts[-1] + durs[-1] + 1.2)
    print(f"total {total:.1f}s")

    lines = demo_output()
    blocks = split_sections(lines)
    steps = schedule(blocks, starts, durs, total)

    # frames
    font = FONT_TERM
    idx = 0
    listing = []
    for i, (t, visible, beat) in enumerate(steps[:-1]):
        nxt = steps[i + 1][0]
        dur = max(0.02, nxt - t)
        img = draw_frame(visible, beat, BEATS[beat][1])
        path = BUILD / "frames" / f"f{idx:04d}.png"
        img.save(path)
        listing.append(f"file '{path.as_posix()}'\nduration {dur:.2f}")
        idx += 1
    last = draw_frame(steps[-1][1], steps[-1][2], BEATS[steps[-1][2]][1])
    last_path = BUILD / "frames" / f"f{idx:04d}.png"
    last.save(last_path)
    listing.append(f"file '{last_path.as_posix()}'")
    (BUILD / "frames" / "list.txt").write_text("\n".join(listing), encoding="utf-8")

    # audio mix
    inputs = []
    filters = []
    for i in range(len(BEATS)):
        inputs += ["-i", str(BUILD / "text" / f"{i + 1}.wav")]
        delay = int(starts[i] * 1000)
        filters.append(f"[{i + 1}:a]adelay={delay}:all=1[a{i + 1}]")
    mixed = "".join(f"[a{i + 1}]" for i in range(len(BEATS)))
    filters.append(f"{mixed}amix=inputs={len(BEATS)}:duration=longest:normalize=0,"
                   f"apad=whole_dur={total:.2f}[aout]")

    cmd = [ffmpeg(), "-y", "-f", "concat", "-safe", "0",
           "-i", str(BUILD / "frames" / "list.txt")] + inputs + [
        "-filter_complex", ";".join(filters),
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-t", f"{total:.2f}", "-movflags", "+faststart", str(OUT)]
    run(cmd)

    srt = BUILD / "sample.srt"
    srt_lines = []
    for i, (s, text) in enumerate(BEATS, 1):
        end = starts[i] if i < len(starts) else total
        srt_lines += [str(i), f"00:00:{s:02d},000 --> 00:00:{end:02d},000", text, ""]
    srt.write_text("\n".join(srt_lines), encoding="utf-8-sig")

    print(f"\nwrote {OUT} ({OUT.stat().st_size / 1048576:.1f} MB, {total:.1f} s)")


if __name__ == "__main__":
    main()
