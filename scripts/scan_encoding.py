"""Find mojibake / replacement characters in the project's Python files."""
import pathlib

root = pathlib.Path(__file__).resolve().parents[1]
bad = ["\ufffd", "鈥", "銆", "锛", "鐨", "涓"]
count = 0
for path in list(root.rglob("*.py")) + list(root.rglob("*.md")):
    if "build_" in path.name or "render" in str(path):
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print("NOT UTF-8:", path)
        continue
    for i, line in enumerate(text.splitlines(), 1):
        if any(b in line for b in bad):
            print(f"{path.relative_to(root)}:{i}: {line.strip()[:100]}")
            count += 1
print(f"hits: {count}")
