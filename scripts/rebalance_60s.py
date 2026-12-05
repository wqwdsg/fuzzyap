"""Rebalance the 1-minute beats so the speech fits inside 60 seconds."""
import pathlib

p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "make_demo_60s.py"
s = p.read_text(encoding="utf-8")

s = s.replace("(25, 39,", "(25, 38,").replace("(39, 54,", "(38, 55,").replace("(54, 60,", "(55, 61,")
s = s.replace(
    '"FuzzyAP: seventy point four, and zero time below seventy. Links are in the repository.",',
    '"FuzzyAP: seventy point four, zero below seventy. Links in the repository.",',
)
s = s.replace("0:39  results", "0:38  results").replace("0:54  close", "0:55  close")
p.write_text(s, encoding="utf-8")
print("rebalanced", p.name)
