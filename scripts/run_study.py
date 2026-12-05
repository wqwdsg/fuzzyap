"""Execute the in-silico study and save results + representative traces."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np

from fuzzyap import study
from fuzzyap.controllers import BasalBolus, FixedBasal, FuzzyAP, PID
from fuzzyap.virtualpatient import metrics, simulate

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

print("running nominal study ...")
nominal = study.run_nominal()
study.save(nominal, OUT / "nominal.json")
for name, m in nominal.items():
    print(f"  {name:<14} TIR {m['TIR_70_180']:5.1f}  TBR {m['TBR_70']:4.1f}  "
          f"TAR {m['TAR_180']:5.1f}  mean {m['mean_G']:5.1f}  TDI {m['TDI_U']:5.1f}")

print("running cohort study ...")
cohort = study.run_cohort()
study.save(cohort, OUT / "cohort.json")
for name, rows in cohort.items():
    tir = np.array([r["TIR_70_180"] for r in rows])
    tbr = np.array([r["TBR_70"] for r in rows])
    print(f"  {name:<14} TIR {tir.mean():5.1f} +- {tir.std():4.1f}   "
          f"TBR {tbr.mean():5.1f}   worst TIR {tir.min():5.1f}   max TBR {tbr.max():5.1f}")

# representative day traces for plotting (day 2 of the nominal scenario)
print("collecting traces ...")
traces = {}
for name, factory in study.arm_factories().items():
    res = simulate(factory(), study.NOMINAL_SCENARIO)
    dt = 60
    traces[name] = {
        "t_h": (res["t"][::dt] / 60.0).tolist(),
        "G": res["G"][::dt].tolist(),
        "u": res["u"][::dt].tolist(),
    }
traces["meals"] = [[float(m[0]), float(m[1])] for m in res["meals"]]
(OUT / "traces.json").write_text(json.dumps(traces), encoding="utf-8")

print("done")
