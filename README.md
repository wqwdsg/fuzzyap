# FuzzyAP - fuzzy-logic closed-loop insulin delivery

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wqwdsg/fuzzyap/blob/main/demo/FuzzyAP_Demo.ipynb) — fuzzy-logic closed-loop insulin delivery

Course project: a 25-rule Mamdani controller for automated insulin delivery in
type 1 diabetes, compared against fixed basal, carbohydrate-counted basal-bolus
and a PID controller on a simulated patient cohort.

## Results (3 days, 3 seeds, all meals unannounced)

| controller | TIR 70-180 % | TBR <70 % | TAR >180 % | mean glucose | insulin U/day |
|---|---|---|---|---|---|
| fixed basal | 36.4 | 0.0 | 63.6 | 203.2 | 24.0 |
| basal-bolus | 78.6 | 8.0 | 13.5 | 116.2 | 44.8 |
| PID | 67.3 | 0.0 | 32.7 | 156.2 | 55.4 |
| **FuzzyAP** | **70.4** | **0.0** | 29.6 | 147.4 | 69.0 |

Cohort of five virtual subjects (insulin sensitivity 0.6x to 1.6x, settings
tuned once and then frozen): FuzzyAP 70.0 +- 8.5 % TIR with 0 % time below range;
basal-bolus reaches 45.6 % time below range on the most sensitive subject.

## Layout

```
fuzzyap/fis.py             Mamdani inference engine (numpy only)
fuzzyap/virtualpatient.py  Bergman-style patient model, CGM lag and noise
fuzzyap/controllers.py     fixed basal, basal-bolus, PID, FuzzyAP + supervisor
fuzzyap/study.py           nominal and cohort study definitions
demo/FuzzyAP_LiveDemo.py   single-file demo used in the video (--quick = 1 min)
demo/FuzzyAP_Demo.py       prints every result and saves the figures
scripts/run_study.py       reproduces results/*.json
scripts/make_figures.py    reproduces figures/*.png
```

## Run

```bash
python -m pip install numpy matplotlib scikit-fuzzy

python scripts/run_study.py        # numbers in results/
python scripts/make_figures.py     # figures in figures/
python demo/FuzzyAP_LiveDemo.py    # the demo shown in the video
```

Numbers are seed-controlled, so a fresh run gives exactly the tables above.

## Notes

- The fuzzy engine is checked against scikit-fuzzy on the tutorial fan example
  (maximum deviation 3.3e-05 %).
- A deterministic safety supervisor sits after the fuzzy block: suspend below
  80 mg/dL, predictive suspend, 6 U/h ceiling, 1 U/h per cycle rate limit.
