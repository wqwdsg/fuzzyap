"""Build the bilingual presentation script (Markdown + Word) for the 26-slide deck."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Cm

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

MAGENTA = RGBColor(0xBA, 0x1B, 0x4D)
GRAY = RGBColor(0x66, 0x66, 0x66)
AMBER = RGBColor(0x99, 0x66, 0x00)

SLIDES = [
    dict(n=1, t="Cover", tz="封面", time="0:00–0:45",
         en="Good morning everyone. My name is <your name>, student ID <your ID>. "
            "My project is called FuzzyAP — a fuzzy-logic closed-loop controller for "
            "automated insulin delivery in type 1 diabetes. I chose fuzzy logic from the "
            "five tutorials, and in the next fifteen minutes I will show you why it fits "
            "this problem, how the controller works, and what the simulation says.",
         zh="各位老师早上好。我是 <姓名>，学号 <学号>。我的项目叫 FuzzyAP——用模糊逻辑实现"
            "1 型糖尿病的闭环胰岛素自动输注。我从五个教程中选了模糊逻辑，接下来十五分钟，"
            "我会说明为什么它适合这个问题、控制器怎么工作、以及仿真结果。",
         cue="站在封面页，不要点鼠标；说完最后一句再翻页"),
    dict(n=2, t="Contents", tz="目录", time="0:45–1:15",
         en="The talk has six parts, matching the six sections of the brief: background and "
            "the problem, literature, the idea and system design, theory and method, results, "
            "and finally limitations, conclusion and links.",
         zh="报告分六部分，对应作业大纲的六项要求：研究背景与问题、文献综述、解决思路与系统设计、"
            "理论与方法、结果，最后是局限、结论与链接。",
         cue="手势指一下目录的六个序号，不要逐条念"),
    dict(n=3, t="Divider 01", tz="章节页 01", time="1:15–1:20",
         en="Let me start with the problem.",
         zh="先从问题开始。", cue="只说这一句，直接翻页"),
    dict(n=4, t="Background", tz="研究背景", time="1:20–2:10",
         en="Type 1 diabetes is a control problem that never sleeps. About eight point four "
            "million people lived with it in twenty twenty-one, and that number is projected "
            "to double by twenty forty. The international consensus asks for more than seventy "
            "percent of time in the seventy to one hundred eighty range. But the daily loop is "
            "manual: read the sensor, guess the carbs, take a dose, wait two hours, correct. "
            "Four to ten decisions a day — and the same dose behaves differently on a sick day, "
            "after sport, or after a late dinner.",
         zh="1 型糖尿病是一个昼夜不停的控制问题。2021 年约有 840 万患者，到 2040 年预计翻一倍。"
            "国际共识要求血糖在 70 到 180 之间的时间超过 70%。但日常过程全靠手工：读传感器、"
            "估碳水、给剂量、等两小时、再补打。每天四到十次决策——而且同一个剂量，在生病、"
            "运动或晚餐延迟时表现完全不同。",
         cue="8.4 M / 17.4 M / >70 % 三个数字各停半秒"),
    dict(n=5, t="Problem statement", tz="问题陈述", time="2:10–3:10",
         en="Existing automation has three gaps. First, open loop is blind: a fixed basal rate "
            "cannot see the glucose it produces. Second, model-based controllers are brittle: "
            "PID and MPC depend on hand-tuned gains, and a sixty percent change in insulin "
            "sensitivity breaks them. Third, meal announcements are a burden: unannounced meals "
            "are the main source of post-meal hyperglycaemia. So the research question is: can "
            "twenty-five transparent rules, reading only glucose level and trend, hold more "
            "time in range than PID, never cause hypoglycaemia, and keep working when "
            "sensitivity changes — with the settings tuned only once?",
         zh="现有自动化有三个缺口。第一，开环是“瞎子”：固定基础率看不到自己造成的血糖变化。"
            "第二，基于模型的控制很脆弱：PID 和 MPC 依赖手工整定的增益，敏感性变化 60% 就失效。"
            "第三，必须告知餐食是负担：未告知的餐食正是餐后高血糖的主因。所以研究问题是："
            "25 条透明规则只读血糖和趋势，能否比 PID 带来更多达标时间、全程不低血糖、"
            "并且在敏感性变化时仅用一次整定的参数继续工作？",
         cue="三个缺口各用一句话，最后把研究问题完整念完"),
    dict(n=6, t="Divider 02", tz="章节页 02", time="3:10–3:15",
         en="What does the field already know?", zh="这个领域已经知道什么？", cue="一句过渡"),
    dict(n=7, t="Literature", tz="文献综述", time="3:15–4:00",
         en="This table is the short version of the literature. Fuzzy sets came from Zadeh in "
            "nineteen sixty-five; Mamdani built the first linguistic controller in nineteen "
            "seventy-five; Grant proposed fuzzy logic for an artificial pancreas in two thousand "
            "seven. The clinical benchmark is the Control-IQ trial, which moved time in range "
            "from sixty-one to seventy-one percent. What none of them give us is a compact rule "
            "base tested against patient-to-patient variability with frozen settings — and that "
            "is the gap this project fills.",
         zh="这张表是文献的浓缩版。模糊集合来自 Zadeh（1965）；Mamdani 在 1975 年做出第一个"
            "语言型控制器；Grant 在 2007 年提出用模糊逻辑做人工胰腺。临床基准是 Control-IQ 试验，"
            "把达标时间从 61% 提升到 71%。但它们都没有提供“参数冻结、面向患者间差异”的紧凑规则库"
            "——这正是本项目填补的空白。",
         cue="不要逐行念；只点 Zadeh、Mamdani、Brown 三行"),
    dict(n=8, t="Divider 03", tz="章节页 03", time="4:00–4:05",
         en="So here is the idea, and the system I built.", zh="下面是我的思路，以及我搭的系统。",
         cue="一句过渡"),
    dict(n=9, t="Idea", tz="解决思路", time="4:05–5:00",
         en="The idea is to encode the clinician, not the physiology. Three sentences a nurse "
            "would say out loud: glucose high and rising, give more insulin; high but falling "
            "fast, ease off; low and still falling, stop. Those become twenty-five rules that "
            "run every five minutes. There are two inputs — error and trend — both of which a "
            "clinician already reads on a CGM screen. And there is a safety supervisor outside "
            "the fuzzy block, so a wrong rule can never become an unsafe command. That is the "
            "core design choice: the intelligence is fuzzy, the guarantee is deterministic.",
         zh="思路是把医生的判断写成规则，而不是写生理模型。三句护士会说的话：血糖高还在升，加胰岛素；"
            "高但快速下降，收手；低还在降，停。它们变成 25 条规则，每五分钟执行一次。输入只有两个"
            "——偏差和趋势——都是医生在 CGM 屏幕上已经会看的。而安全监督层在模糊模块之外，"
            "所以错误规则永远不可能变成不安全指令。核心设计就是：智能部分是模糊的，保证部分是确定的。",
         cue="三句“口头规则”说慢一点，这是全场最好记的地方"),
    dict(n=10, t="Architecture", tz="系统架构", time="5:00–5:45",
         en="Here is the architecture. The sensor samples every five minutes; signal "
            "conditioning smooths the reading and fits a trend; the fuzzy controller produces a "
            "rate; the safety supervisor clamps, rate-limits or suspends it; and the pump "
            "delivers it. The virtual patient then closes the loop. Two things matter: the "
            "supervisor sits after the fuzzy block and cannot be overruled, and the loop runs at "
            "the CGM period.",
         zh="这是架构。传感器每五分钟采样；预处理做平滑并拟合趋势；模糊控制器给出速率；"
            "安全监督层限幅、限速或暂停；泵执行。虚拟患者再把这个环闭起来。两点很关键："
            "安全层在模糊模块之后，不能被覆盖；循环周期与 CGM 采样周期一致。",
         cue="用鼠标沿流程走一遍，停在“安全监督层”上强调"),
    dict(n=11, t="Control cycle & safety", tz="控制循环与安全层", time="5:45–6:20",
         en="One cycle looks like this: sense, estimate, fuzzify, infer, supervise. The "
            "supervisor has five hard rules — suspend below eighty; suspend if the thirty-minute "
            "projection falls below ninety; a ceiling of six units per hour; a rate limit of one "
            "unit per hour per cycle; and a dose cap. These are the rules that keep the patient "
            "above seventy, and you will see that in the results.",
         zh="一个循环是这样：采样、估计、模糊化、推理、安全监督。安全层有五条硬规则——低于 80 暂停；"
            "30 分钟预测低于 90 也暂停；上限 6 U/h；每个周期变化不超过 1 U/h；以及剂量封顶。"
            "正是这几条规则把患者守在 70 以上，后面结果会看到。",
         cue="五条规则不要逐条解释，念名称即可"),
    dict(n=12, t="Divider 04", tz="章节页 04", time="6:20–6:25",
         en="Now the theory and the method.", zh="接下来是理论与方法。", cue="一句过渡"),
    dict(n=13, t="Membership functions", tz="隶属函数", time="6:25–7:00",
         en="Each input is described by five linguistic terms. The error universe is "
            "asymmetric on purpose: the controller must react faster to very high than to low. "
            "The trend goes from fast fall to fast rise. The output is bounded between zero and "
            "six units per hour — which is where the hard ceiling comes from.",
         zh="每个输入用五个语言值描述。偏差的论域刻意做成非对称：控制器对“极高”的反应要快于“偏低”。"
            "趋势从快速下降到快速上升。输出限制在 0 到 6 U/h 之间——安全上限就是这么来的。",
         cue="指左图“非对称”，再指右图“0–6”"),
    dict(n=14, t="Rule base", tz="规则库", time="7:00–7:50",
         en="This is the rule base: twenty-five rules. Rows are glucose error, columns are "
            "trend, and each cell is the insulin-rate term the rule fires. One example: glucose "
            "one thirty, rising zero point four. Fuzzification gives zero point three three in "
            "Normal and zero point five in High. Two rules fire: Normal-and-rising asks for "
            "High, High-and-rising asks for VeryHigh. The centroid gives four point four six "
            "units per hour.",
         zh="这是规则库：25 条。行是血糖偏差，列是趋势，格子是规则输出的速率语言值。举例："
            "血糖 130、上升 0.4。模糊化得到“正常”0.33、“偏高”0.50。两条规则被激活："
            "正常且上升→高；偏高且上升→极高。质心算出 4.46 U/h。",
         cue="关键页：0.33 / 0.50 / 4.46 三个数字必须念清楚"),
    dict(n=15, t="Inference", tz="推理过程", time="7:50–8:30",
         en="This slide opens that decision up. On the left, the error mapped onto membership; "
            "in the middle, the trend; on the right, both rules clipped at their strength, "
            "aggregated with maximum, then defuzzified. The dip in the middle is the system "
            "compromising between two rules — not a lookup table.",
         zh="这一页把刚才那步拆开。左边：偏差映射成隶属度；中间：趋势；右边：两条规则按强度截断、"
            "取大汇总、再算质心。中间那个凹陷，就是系统在两条规则之间做折中——不是查表。",
         cue="指右图中间的凹陷，说“折中”时停一下"),
    dict(n=16, t="Control surface & validation", tz="控制曲面与校验", time="8:30–9:15",
         en="The control surface is monotone in both inputs and saturates at six units per "
            "hour. The table compares five defuzzification methods on the same set — centroid, "
            "bisector, MOM, SOM, LOM — they all land between four point four and six. And as a "
            "sanity check, my own implementation reproduces the tutorial fan example to three "
            "point three times ten to the minus five percent against scikit-fuzzy.",
         zh="控制曲面对两个输入都单调，并在 6 U/h 处饱和。右边的表对比五种去模糊化方法——质心、"
            "平分、MOM、SOM、LOM——结果都落在 4.4 到 6 之间。另外做一个校验：我自己的实现"
            "复现教程风扇算例，与 scikit-fuzzy 的偏差是 3.3×10⁻⁵ %。",
         cue="3.3×10⁻⁵ 这个数说慢一点，它是技术可信度"),
    dict(n=17, t="Testing plan", tz="验证方案", time="9:15–10:00",
         en="To test it, I built a virtual patient: a Bergman-style model with two "
            "subcutaneous insulin sites, a two-compartment gut, and a CGM with lag and noise. "
            "Three-day nominal scenario, three seeds, meals of forty-five, seventy and "
            "seventy-five grams, never announced. Five subjects spanning zero point six to one "
            "point six times sensitivity. Four controllers, each tuned once on the nominal "
            "subject — the settings are then frozen.",
         zh="为了测试，我搭了一个虚拟患者：Bergman 风格模型，两个皮下胰岛素吸收位点、双室肠道吸收、"
            "带滞后和噪声的 CGM。名义场景三天、三个随机种子，餐食 45/70/75 克，全部不告知。"
            "五个患者覆盖 0.6 到 1.6 倍敏感性。四组控制器，每组只在名义患者上整定一次，之后冻结。",
         cue="强调“tuned once … then frozen”，这是实验公平性的关键"),
    dict(n=18, t="Divider 05", tz="章节页 05", time="10:00–10:05",
         en="These are the results.", zh="下面看结果。", cue="一句过渡"),
    dict(n=19, t="One day", tz="单日曲线", time="10:05–11:00",
         en="One day tells the story. The grey line is fixed basal: it never recovers, "
            "sixty-four percent of the day above one eighty. Orange is a perfectly "
            "carb-counted basal-bolus: the peaks are controlled, but it spends eight percent of "
            "the day below seventy — that is hypoglycaemia. Purple is PID. Turquoise is "
            "FuzzyAP: seventy percent of the day in range, and never below seventy.",
         zh="一天的曲线就能说明问题。灰线是固定基础率：始终回不来，64% 的时间高于 180。"
            "橙色是完美计碳的基础-餐时：峰值压住了，但有 8% 的时间低于 70，也就是低血糖。"
            "紫色是 PID。青色是 FuzzyAP：70% 时间达标，而且从没低于 70。",
         cue="依次指四条线；“never below seventy”要说重一点"),
    dict(n=20, t="Metrics", tz="指标表", time="11:00–11:55",
         en="Over three days and three seeds: open loop thirty-six percent, basal-bolus "
            "seventy-eight but eight percent low, PID sixty-seven, FuzzyAP seventy point four "
            "with zero hypoglycaemia and mean glucose one forty-seven. I should be honest about "
            "the trade-off: a perfectly carb-counted basal-bolus still wins on time in range. "
            "But it requires the user to count every meal; FuzzyAP uses no input from the user — "
            "and it does use more insulin, sixty-nine versus fifty-five units a day.",
         zh="三天三种子：开环 36%，基础-餐时 78% 但有 8% 低血糖，PID 67%，FuzzyAP 70.4% 且零低血糖，"
            "平均血糖 147。这里要诚实讲取舍：完美计碳的基础-餐时在达标率上仍更高。但它要求用户"
            "每餐准确计算碳水；FuzzyAP 完全不依赖用户输入——代价是胰岛素用得更多，69 对 55 U/天。",
         cue="主动说出 trade-off，老师就不会追着问"),
    dict(n=21, t="Cohort", tz="患者队列", time="11:55–12:40",
         en="The real test is not one patient. These five subjects differ by two point six "
            "fold in insulin sensitivity, and nobody re-tunes anything. PID stays safe but "
            "drops to sixty-six percent. Basal-bolus collapses to eighteen percent time below "
            "range on average — forty-six percent on the most sensitive subject. FuzzyAP holds "
            "seventy percent, with zero time below range in every subject.",
         zh="真正的考验不是单个患者。这五位患者敏感性相差 2.6 倍，而且没有任何人重新整定。"
            "PID 仍然安全，但掉到 66%。基础-餐时平均 18% 的时间处于低血糖——在最敏感的患者身上"
            "高达 46%。FuzzyAP 保持 70%，而且每位患者都是零低血糖。",
         cue="只读 P1 和 P5 两行；“nobody re-tunes”重读"),
    dict(n=22, t="Divider 06", tz="章节页 06", time="12:40–12:45",
         en="Finally, limitations and conclusions.", zh="最后是局限与结论。", cue="一句过渡"),
    dict(n=23, t="Limitations", tz="局限", time="12:45–13:25",
         en="Before conclusions, the limitations. This is in-silico: one virtual subject per "
            "sensitivity class, so the spread is modelled, not measured. The main table has no "
            "exercise, illness or sensor-fault scenarios. Insulin use is high — sixty-nine units "
            "a day for a seventy-kilogram subject. And there is no pump-fault test: the "
            "supervisor assumes the pump obeys. I would rather say these now than have you ask "
            "them later.",
         zh="在结论之前先说局限。这是纯仿真：每个敏感性档位只有一个虚拟患者，所以差异是模型生成的，"
            "不是实测的。主结果里没有运动、生病或传感器故障场景。胰岛素用量偏高——70 公斤受试者"
            "每天 69 单位。也没有泵故障测试：安全层默认泵会执行指令。我宁愿现在说，而不是等您问。",
         cue="这页最重要；放缓语速，一条一条说"),
    dict(n=24, t="Conclusion", tz="结论", time="13:25–14:10",
         en="Four conclusions. A twenty-five-rule fuzzy controller beat PID by three points and "
            "open loop by thirty-four, on unannounced meals. It caused no hypoglycaemia across "
            "three days and five virtual patients. It stayed safe when sensitivity changed by "
            "two point six fold, with settings tuned once. And it is auditable: every output "
            "traces back to a rule a clinician can read. The impact is clinical, safety and "
            "access — it runs on a microcontroller.",
         zh="四条结论。25 条规则的模糊控制器在未告知餐食条件下，比 PID 高 3 个百分点、比开环高 34 个。"
            "三天仿真、五个虚拟患者全程没有低血糖。敏感性变化 2.6 倍、参数只整定一次仍然安全。"
            "而且可审计：每个输出都能回溯到临床看得懂的规则。影响有三：临床、安全、可及性——"
            "它能跑在单片机上。",
         cue="四条结论各一句；最后一句可以看老师一眼"),
    dict(n=25, t="Links", tz="链接页", time="14:10–14:30",
         en="The demo video and the code repository are linked here. Everything is "
            "reproducible: fixed seeds regenerate every number in this deck in about thirty "
            "seconds.",
         zh="演示视频和代码仓库的链接在这一页。所有内容都可复现：固定随机种子，三十秒左右就能"
            "重新生成这份报告里的每个数字。",
         cue="鼠标依次划过两个链接，不要急着翻页"),
    dict(n=26, t="Thank you", tz="致谢", time="14:30–14:40",
         en="Thank you. I am happy to take questions.",
         zh="谢谢大家，欢迎提问。", cue="停住，看着老师，等提问"),
]

QA = [
    ("Why fuzzy logic and not a neural network?",
     "Data for physiological control is scarce and safety-critical. Fuzzy rules are auditable "
     "and need no training data; the other four tutorials are optimisers or data-hungry.",
     "因为生理控制的数据稀缺且关乎安全；模糊规则可审计、不需要训练数据，"
     "另外四个教程都是优化器或需要大量数据。"),
    ("Why does FuzzyAP use more insulin than PID?",
     "It trades insulin for time in range: it reacts earlier to a rise, so more samples land "
     "inside 70–180. That trade-off is stated on the results slide.",
     "它用胰岛素换达标时间：对上升反应更早，所以更多采样落在 70–180 之间。这个取舍在结果页已写明。"),
    ("Is the virtual patient real?",
     "No. It is a Bergman-style minimal model calibrated to a 110 mg/dL basal and a 60 g meal "
     "peak near 240 mg/dL, with CGM lag and noise. Stated on the methodology and limitations "
     "slides.",
     "不是。它是 Bergman 风格的最小模型，以基础 110 mg/dL、60 克餐峰值约 240 mg/dL 为锚点，"
     "带 CGM 滞后与噪声。方法页与局限页都已说明。"),
    ("What about meals, exercise or sensor faults?",
     "Meals are already unannounced — that is the hard case. Exercise and sensor faults are "
     "next steps: the code already supports an exercise flag, and the fault bench is listed in "
     "future work.",
     "餐食本来就是不告知的——这是最难的情况。运动和传感器故障是后续工作：代码已支持运动开关，"
     "故障测试台写在了未来工作里。"),
    ("Why twenty-five rules and not more?",
     "Twenty-five is a five by five grid — the smallest base that still covers all "
     "combinations of error and trend. Adding rules raises audit cost without changing the "
     "control surface much.",
     "25 是 5×5 网格，是仍能覆盖偏差与趋势所有组合的最小规则库；加规则会提高审计成本，"
     "但控制曲面变化不大。"),
    ("What would you do next?",
     "Exercise and sensor-fault scenarios, a validated cohort model such as UVA/Padova, a "
     "fault-injection bench, and a model-predictive baseline.",
     "加入运动与传感器故障场景、换成经过验证的队列模型（UVA/Padova）、搭故障注入测试台、"
     "以及与 MPC 做对照。"),
]

PRONOUNCE = [
    ("hypoglycaemia", "hai-po-gli-SEE-mee-a", "低血糖"),
    ("hyperglycaemia", "hai-per-gli-SEE-mee-a", "高血糖"),
    ("defuzzification", "dee-fuzz-i-fi-KAY-shun", "去模糊化"),
    ("centroid", "SEN-troid", "质心"),
    ("Mamdani", "mam-DAH-nee", "曼达尼（模糊推理）"),
    ("Sugeno", "soo-GAY-no", "菅野（模糊推理）"),
    ("Bergman", "BERG-man", "伯格曼（最小模型）"),
    ("subcutaneous", "sub-cue-TAY-nee-us", "皮下的"),
    ("glycaemic", "gli-SEE-mik", "血糖的"),
    ("reproducible", "ree-pro-DOO-si-bol", "可复现的"),
]


def fmt(seconds: float) -> str:
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def compute_timings(wpm: float = 125.0, pause: float = 4.0) -> float:
    """Derive a consistent clock from the word count of every slide."""
    clock = 0.0
    for s in SLIDES:
        words = len(s["en"].split())
        dur = max(pause, words / wpm * 60.0 + pause)
        s["start"] = fmt(clock)
        clock += dur
        s["end"] = fmt(clock)
        s["time"] = f"{s['start']}–{s['end']}"
    return clock


TOTAL_SECONDS = compute_timings()


def build_markdown() -> Path:
    lines = [
        "# 演讲稿（双语）— FuzzyAP 26 页报告",
        "",
        "> 英文是**上台要说的原文**，中文是给你理解的对照，`提示` 是动作和语气。",
        f"> 按每分钟 125 个英文单词（含每页 4 秒停顿）计算，全程约 **{fmt(TOTAL_SECONDS)}**；"
        "讲慢一点（每分钟 110 词）约 14 分钟，仍有提问时间。",
        "",
        "## 一、时间分配",
        "",
        "| 页 | 内容 | 时间 | 结束 |",
        "|---|---|---|---|",
    ]
    for s in SLIDES:
        lines.append(f"| {s['n']} | {s['tz']} | {s['time']} | {s['end']} |")
    lines += ["", "## 二、逐页演讲稿", ""]
    for s in SLIDES:
        lines.append(f"### 第 {s['n']} 页 · {s['tz']}（{s['t']}）　`{s['time']}`")
        lines.append("")
        lines.append("**EN**")
        lines.append("")
        lines.append(s["en"])
        lines.append("")
        lines.append("**中文**")
        lines.append("")
        lines.append(s["zh"])
        lines.append("")
        lines.append(f"*提示：{s['cue']}*")
        lines.append("")
    lines += ["## 三、数字速记卡", "",
              "| 数字 | 含义 |", "|---|---|",
              "| 8.4 M / 17.4 M | 2021 年患者数 / 2040 年预测 |",
              "| > 70 % | 国际共识的达标时间目标 |",
              "| 25 | 规则条数（5 × 5） |",
              "| 4.46 U/h | 算例的质心输出 |",
              "| 36.4 → 70.4 % | 开环 → FuzzyAP 的达标时间 |",
              "| 0 % | FuzzyAP 的低血糖时间 |",
              "| 67.3 % / 78.6 % | PID 达标 / 基础-餐时达标（但 8 % 低血糖） |",
              "| 69 vs 55 U/天 | FuzzyAP 与 PID 的每日胰岛素用量 |",
              "| 2.6 倍 | 队列中敏感性跨度（0.6–1.6） |",
              "| 70.0 ± 8.5 % | 队列平均达标（PID 66.1，基础-餐时 67.5） |",
              "| 46 % | 基础-餐时在最敏感患者身上的低血糖时间 |",
              "| 3.3 × 10⁻⁵ % | 与 scikit-fuzzy 的引擎偏差 |",
              ""]
    lines += ["## 四、可能的提问与回答", ""]
    for i, (q, en, zh) in enumerate(QA, 1):
        lines += [f"**Q{i}. {q}**", "", f"- EN: {en}", f"- 中文: {zh}", ""]
    lines += ["## 五、发音提示", "",
              "| 词 | 读音 | 中文 |", "|---|---|---|"]
    for w, p, c in PRONOUNCE:
        lines.append(f"| {w} | {p} | {c} |")
    lines.append("")
    path = DOCS / "演讲稿_双语.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def build_docx() -> Path:
    doc = Document()
    section = doc.sections[0]
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    style.paragraph_format.space_after = Pt(4)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("FuzzyAP — Presentation Script")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = MAGENTA

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = sub.add_run(f"26 slides · about {fmt(TOTAL_SECONDS)} · English on stage, 中文对照")
    r.font.size = Pt(10)
    r.font.color.rgb = GRAY

    doc.add_paragraph()
    h = doc.add_paragraph()
    rh = h.add_run("Timing")
    rh.bold = True
    rh.font.size = Pt(12)
    rh.font.color.rgb = MAGENTA
    table = doc.add_table(rows=1, cols=4)
    table.style = "Light Grid Accent 1"
    widths = [Cm(1.2), Cm(8.2), Cm(3.4), Cm(2.2)]
    for i, w in enumerate(widths):
        table.columns[i].width = w
    head = table.rows[0].cells
    for i, text in enumerate(["#", "内容", "时间", "结束"]):
        head[i].text = text
        head[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    for s in SLIDES:
        row = table.add_row().cells
        row[0].text = str(s["n"])
        row[1].text = f"{s['tz']} / {s['t']}"
        row[2].text = s["time"]
        row[3].text = s["end"]
        for cell, w in zip(row, widths):
            cell.width = w
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT

    for s in SLIDES:
        doc.add_page_break()
        p = doc.add_paragraph()
        rp = p.add_run(f"Slide {s['n']} · {s['tz']}")
        rp.bold = True
        rp.font.size = Pt(14)
        rp.font.color.rgb = MAGENTA
        meta = doc.add_paragraph()
        rm = meta.add_run(f"{s['t']}    {s['time']}")
        rm.font.size = Pt(9)
        rm.font.color.rgb = GRAY

        p_en = doc.add_paragraph()
        p_en.add_run("EN  ").bold = True
        r_en = p_en.add_run(s["en"])
        r_en.font.size = Pt(12)

        p_zh = doc.add_paragraph()
        p_zh.add_run("中文  ").bold = True
        r_zh = p_zh.add_run(s["zh"])
        r_zh.font.size = Pt(10.5)
        r_zh.font.color.rgb = GRAY

        p_cue = doc.add_paragraph()
        rc = p_cue.add_run("提示：" + s["cue"])
        rc.italic = True
        rc.font.size = Pt(9)
        rc.font.color.rgb = AMBER

    doc.add_page_break()
    p = doc.add_paragraph()
    rp = p.add_run("Numbers to remember")
    rp.bold = True
    rp.font.size = Pt(14)
    rp.font.color.rgb = MAGENTA
    numbers = [
        ("8.4 M → 17.4 M", "patients in 2021, projected 2040"),
        ("> 70 %", "time-in-range target of the 2019 consensus"),
        ("25", "rules, a 5 × 5 grid"),
        ("4.46 U/h", "centroid of the worked example"),
        ("36.4 → 70.4 %", "time in range, open loop → FuzzyAP"),
        ("0 %", "time below 70 mg/dL for FuzzyAP"),
        ("67.3 % / 78.6 %", "PID / basal-bolus (the latter with 8 % low)"),
        ("69 vs 55 U/day", "insulin use, FuzzyAP vs PID"),
        ("2.6×", "sensitivity span across the cohort"),
        ("70.0 ± 8.5 %", "cohort mean TIR (PID 66.1, basal-bolus 67.5)"),
        ("46 %", "basal-bolus time below range on the most sensitive subject"),
        ("3.3 × 10⁻⁵ %", "engine deviation vs scikit-fuzzy"),
    ]
    t2 = doc.add_table(rows=0, cols=2)
    t2.style = "Light Grid Accent 1"
    for a, b in numbers:
        row = t2.add_row().cells
        row[0].text = a
        row[1].text = b

    doc.add_page_break()
    p = doc.add_paragraph()
    rp = p.add_run("Likely questions")
    rp.bold = True
    rp.font.size = Pt(14)
    rp.font.color.rgb = MAGENTA
    for i, (q, en, zh) in enumerate(QA, 1):
        pq = doc.add_paragraph()
        pq.add_run(f"Q{i}. {q}").bold = True
        doc.add_paragraph("EN: " + en)
        pz = doc.add_paragraph("中文: " + zh)
        pz.runs[0].font.color.rgb = GRAY

    path = DOCS / "演讲稿_双语.docx"
    doc.save(path)
    return path


if __name__ == "__main__":
    md = build_markdown()
    dx = build_docx()
    words = sum(len(s["en"].split()) for s in SLIDES)
    print(f"markdown: {md}")
    print(f"docx    : {dx}")
    print(f"english words: {words}  (~{words / 130:.1f} min at 130 wpm)")
