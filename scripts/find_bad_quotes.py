"""Report lines of make_script.py that contain an odd number of ASCII double quotes."""
import pathlib

path = pathlib.Path(__file__).resolve().parent / "make_script.py"
src = path.read_text(encoding="utf-8")
for i, line in enumerate(src.splitlines(), 1):
    if line.count('"') % 2 == 1:
        print(i, line.strip()[:130])
