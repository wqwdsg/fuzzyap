"""中文版幻灯片（基于 CityU 模板）。"""
from cityu_base import *  # noqa: F401,F403
import cityu_base as B

FIG_EN = B.FIG
B.FIG = B.ROOT / "figures_cn"

SECTIONS[:] = [
    ("研究背景与问题", "4-5"),
    ("文献综述", "7"),
    ("解决思路与系统设计", "9-11"),
    ("理论与方法", "13-17"),
    ("结果与性能", "19-21"),
    ("结论、影响与演示链接", "23-25"),
]
TAB_LABELS[:] = ["研究背景", "文献综述", "方案与设计", "理论与方法", "结果", "结论"]


# ----------------------------------------------------------------- 结构 ---- #
def content_slide(section: int, title: str, note: str = ""):
    dest = dup(DONORS[3])
    for sh in list(dest.shapes):
        top = sh.top / 914400
        w = sh.width / 914400
        st = sh.shape_type
        keep = (
            (abs(top) < 0.01 and w > 13.0)
            or (st == MSO_SHAPE_TYPE.PICTURE and top < 0.2 and w < 2)
            or (st == MSO_SHAPE_TYPE.LINE and 1.4 < top < 1.7)
            or (0.9 < top < 1.3 and sh.has_text_frame)
            or (top > 6.8)
        )
        if not keep:
            sh._element.getparent().remove(sh._element)

    title_sh = [s0 for s0 in dest.shapes
                if s0.has_text_frame and 0.9 < s0.top / 914400 < 1.3][0]
    set_lines(title_sh.text_frame, [title], size=23, bold=True)
    set_bullet_size(title_sh, 1400)

    x0, tw = 2.30, (13.33 - 2.30) / 6.0
    rect(dest, x0 + section * tw, 0, tw, 0.73, fill=ORANGE)
    for i, label in enumerate(TAB_LABELS):
        text(dest, x0 + i * tw + 0.04, 0.2, tw - 0.08, 0.4, label, size=11.5,
             bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    if note:
        notes(dest, note)
    return dest


def divider(n: int, title: str):
    dest = dup(DONORS[2])
    for sh in dest.shapes:
        if not sh.has_text_frame:
            continue
        t = shape_text(sh)
        if t == "01":
            set_lines(sh.text_frame, [f"{n:02d}"], size=36, bold=True)
        elif len(t) > 8:
            set_lines(sh.text_frame, [title], size=34, bold=True)
    return dest


# =============================================================== 1. 封面 === #
s = dup(DONORS[0])
for sh in s.shapes:
    t = shape_text(sh)
    if t.startswith("Click to input"):
        set_lines(sh.text_frame, ["FuzzyAP：基于模糊逻辑的",
                                  "闭环胰岛素自动输注系统"],
                  size=34, bold=True, color=WHITE, space_after=6)
    elif t.startswith("Respondent"):
        set_lines(sh.text_frame, ["汇报人：<姓名>"], size=14, bold=True)
    elif t.startswith("Instructor"):
        set_lines(sh.text_frame, ["课程：<课程代码> / 第 <n> 组"], size=14, bold=True)
    elif t.startswith("Major"):
        set_lines(sh.text_frame, ["专业：生物医学工程"], size=14, bold=True)
    elif t.startswith("Research"):
        set_lines(sh.text_frame, ["算法：模糊逻辑"], size=14, bold=True)
notes(s, "封面。先说明算法选择：从五个教程中选定模糊逻辑。提交前请填写姓名、课程代码和组号。")

# =============================================================== 2. 目录 === #
s = dup(DONORS[1])
items = [sh for sh in s.shapes if sh.has_text_frame
         and shape_text(sh)[:2] in ("1.", "2.", "3.", "4.")]
template = items[0]
for extra in items[1:]:
    extra._element.getparent().remove(extra._element)
for sh in s.shapes:
    if shape_text(sh) == "CONTENTS":
        set_lines(sh.text_frame, ["目  录"], size=32, bold=True)
y0 = 2.24
for i, (name, pages) in enumerate(SECTIONS):
    if i == 0:
        sh = template
    else:
        el = copy.deepcopy(template._element)
        s.shapes._spTree.append(el)
        sh = s.shapes[len(s.shapes) - 1]
    sh.left, sh.top = Inches(1.99), Inches(y0 + i * 0.78)
    sh.width, sh.height = Inches(9.3), Inches(0.57)
    set_lines(sh.text_frame, [f"{i + 1}. {name}"], size=24, bold=True)
    text(s, 11.4, y0 + i * 0.78 + 0.12, 1.2, 0.3, pages, size=11, color=GRAY,
         align=PP_ALIGN.RIGHT)
notes(s, "目录：六个部分严格对应作业大纲的六项要求。第 3、4 部分承载技术分。")

# ============================================================ 3. 章节 01 === #
s = divider(1, "研究背景与问题")
notes(s, "第一部分：为什么胰岛素自动输注至今仍是一个没有解决的控制问题。")

# ================================================================ 4. 背景 === #
s = content_slide(0, "1 型糖尿病是一个昼夜不停的控制问题",
                  "把医学问题改写成工程问题：对象有延迟、噪声和扰动，而且只有一条硬约束——不能低血糖。")
kpis = [("8.4 M", "2021 年全球 1 型糖尿病患者", MAGENTA),
        ("17.4 M", "2040 年预测（约翻一倍）", ORANGE),
        (">70 %", "2019 年共识设定的达标时间目标", MAGENTA)]
for i, (value, label, color) in enumerate(kpis):
    x = 0.7 + i * 4.02
    card(s, x, 1.82, 3.82, 1.05)
    text(s, x + 0.22, 1.92, 3.3, 0.45, value, size=24, bold=True, color=color)
    text(s, x + 0.22, 2.38, 3.4, 0.4, label, size=10, color=GRAY)

text(s, 0.72, 3.08, 6.1, 0.3, "患者每天实际在做什么", size=11, bold=True, color=MAGENTA)
bullets(s, 0.75, 3.42, 6.1, 2.5, [
    ("自身不分泌胰岛素。", "生存完全依赖外源性胰岛素，每天 24 小时。"),
    ("每天 4-10 次手动决策。", "估算碳水、给剂量、等两小时、再补打。"),
    ("同样的剂量，结果不同。", "进食、运动、压力、睡眠和生病都会改变胰岛素敏感性。"),
    ("每天的代价是恐惧。", "为避免低血糖而过度保守，血糖反而长期偏高。"),
], size=11.5, gap=10)

card(s, 7.0, 3.02, 5.65, 3.2, fill=LIGHT, line=BORDER)
text(s, 7.28, 3.15, 5.1, 0.3, "人工闭环过程", size=11, bold=True, color=ORANGE)
steps = [("读取 CGM", "每 5 min"), ("估算碳水", "±30 % 误差"), ("给餐时大剂量", "固定比例"),
         ("等待 2 小时", "没有反馈"), ("补打", "然后重复")]
for i, (a, b) in enumerate(steps):
    y = 3.55 + i * 0.5
    text(s, 7.28, y, 1.9, 0.3, a, size=11.5, bold=True, color=INK)
    text(s, 9.15, y, 1.6, 0.3, b, size=10, color=GRAY)
text(s, 10.9, 3.55, 1.6, 2.4, "没有模型\n不能自适应\n夜间没有保护",
     size=10, color=ORANGE, line_spacing=1.3)
text(s, 0.72, 6.32, 6.2, 0.34,
     "机会：让控制器像医生一样读取 CGM，并且完全不要求患者计算碳水。",
     size=10, color=GRAY, italic=True)

# ================================================================ 5. 问题 === #
s = content_slide(0, "现有自动化手段的三个缺口",
                  "把缺口当成设计需求，再逐字读出研究问题——它是后面全部工作的契约。")
gaps = [
    ("G1", "开环控制看不见血糖", "固定基础率和固定碳水系数看不到自己造成的血糖变化。同一个患者在生病、"
     "运动或晚餐延迟时需要的胰岛素完全不同。", ORANGE, "生病时程序往往给多。"),
    ("G2", "基于模型的控制很脆弱", "PID 与 MPC 依赖对象模型和人工整定的增益。胰岛素敏感性变化 ±60 % 时，"
     "固定增益要么纠正不足，要么把患者推向低血糖。", MAGENTA, "重新整定靠人工，既慢又少做。"),
    ("G3", "必须告知餐食是负担", "商用混合闭环要求用户计数碳水并提前告知。而未告知的餐食正是餐后高血糖的"
     "主要来源。", GRAY, "血糖峰已经到了，胰岛素还没起效。"),
]
for i, (tag, title, body, color, cons) in enumerate(gaps):
    x = 0.7 + i * 4.02
    card(s, x, 1.82, 3.82, 2.5, accent=color)
    text(s, x + 0.22, 1.98, 0.6, 0.3, tag, size=12, bold=True, color=color)
    text(s, x + 0.22, 2.3, 3.45, 0.6, title, size=13, bold=True, color=INK)
    text(s, x + 0.22, 2.92, 3.45, 1.0, body, size=10, color=GRAY, line_spacing=1.12)
    text(s, x + 0.22, 3.9, 3.45, 0.3, cons, size=9.5, color=color, italic=True)

card(s, 0.7, 4.5, 11.93, 1.3, fill=LIGHT, line=BORDER, accent=MAGENTA)
text(s, 1.0, 4.62, 2.4, 0.3, "研究问题", size=11, bold=True, color=MAGENTA)
text(s, 1.0, 4.92, 11.3, 0.8,
     "一个结构简单、完全透明的 Mamdani 模糊控制器——只读取 CGM 的偏差与趋势——能否比 PID 和开环方案"
                                     "带来更多达标时间、全程不引发低血糖，并且在胰岛素敏感性变化时，仅用一次整定的参数继续安全工作？",
     size=12.5, color=INK, line_spacing=1.2)

for i, (label, color) in enumerate([("达标时间 ≥ 70 %", MAGENTA),
                                    ("低血糖时间 < 4 %", ORANGE),
                                    ("无需按患者重新整定", GRAY)]):
    x = 0.85 + i * 4.0
    rect(s, x, 6.2, 0.12, 0.12, fill=color, radius=0.5)
    text(s, x + 0.2, 6.1, 3.5, 0.3, label, size=11, bold=True, color=INK)

# ============================================================ 6. 章节 02 === #
s = divider(2, "文献综述")
notes(s, "第二部分：领域已经知道什么，以及本项目填补的具体空白。")

# ================================================================ 7. 文献 === #
s = content_slide(1, "领域已知什么，仍然缺什么",
                  "不要逐行念表格。只讲三行：Mamdani（方法）、Brown（临床基准）、2025 年模糊人工胰腺（"
                  "最接近的竞品），然后一句话点出空白。")
rows = [
    ["研究", "贡献", "未解决的问题", "定位"],
    ["Zadeh, 1965", "提出模糊集合：元素可以以 0-1 的隶属度属于集合。", "没有控制应用，也没有闭环概念。", "理论基础"],
    ["Mamdani & Assilian, 1975", "第一个语言型模糊控制器，蒸汽机热回路。", "机械对象，不涉及生理与安全边界。", "方法基础"],
    ["Grant, 2007", "提出用模糊逻辑加胰岛素泵构成人工胰腺。", "概念性论文，没有定量在环仿真对比。", "生物医学"],
    ["Battelino 等, 2019", "CGM 指标国际共识，确立 TIR > 70 % 目标。", "只定义评价标准，不给出控制器。", "评价指标"],
    ["Brown 等, 2019", "Control-IQ 随机对照试验：达标时间 61 % 提升到 71 %。", "专有 MPC，需要告知餐食并设置个体参数。", "临床基准"],
    ["模糊人工胰腺, 2025", "在高餐食变异度下的模糊人工胰腺系统。", "系统庞大，未单独考察个体敏感性。", "最新工作"],
    ["**本项目", "**25 条规则的 Mamdani 推理 + 确定性安全层，完全可复现。", "**在 3 天名义场景与 5 人队列上验证。", "**本工作"],
]
table(s, rows, 0.7, 1.82, 11.93, 4.2, [2.25, 4.5, 3.95, 1.23], font=9.5,
      header_font=10, row_h=(0.34, 0.44))
card(s, 0.7, 6.12, 11.93, 0.55, fill=LIGHT, line=BORDER)
text(s, 0.95, 6.24, 11.4, 0.35,
     "空白：模糊控制器通常只在单一血糖轨迹上评估，很少在“参数冻结”的条件下考察患者间敏感性差异。",
     size=10.5, color=INK)

# ============================================================ 8. 章节 03 === #
s = divider(3, "解决思路与系统设计")
notes(s, "第三部分：概念、架构与安全边界。")

# ================================================================ 9. 思路 === #
s = content_slide(2, "把医生的判断写成规则，而不是写成生理模型",
                  "把三条“护士会说出口”的话大声读出来，让 25 条规则显得自然；再指出四条创新点。")
card(s, 0.7, 1.82, 7.3, 1.3, fill=LIGHT, line=BORDER, accent=MAGENTA)
text(s, 1.0, 1.95, 6.8, 1.1,
     "“血糖高还在升，就加胰岛素；血糖高但正在快速下降，就收手；血糖低还在降，就停。”"
     "三句话变成 25 条规则，微控制器每 5 分钟执行一次。",
     size=11.5, color=INK, line_spacing=1.25, italic=True)

pillars = [
    ("两个输入，医生本来就在看", "血糖偏差与变化速率——CGM 屏幕上的两个数。不需要对象模型，也不需要患者参数。",
     MAGENTA),
    ("25 条透明规则", "5 × 5 的 Mamdani 规则库；每个输出都能回溯到产生它的规则，临床可直接审查。", ORANGE),
    ("安全层在模糊推理之外", "暂停、速率限制与剂量上限位于模糊模块之外：任何错误规则都不可能变成不安全指令。", GRAY),
]
for i, (title, body, color) in enumerate(pillars):
    y = 3.22 + i * 0.88
    text(s, 0.72, y, 0.4, 0.3, f"{i + 1}", size=14, bold=True, color=color)
    text(s, 1.12, y - 0.02, 2.95, 0.3, title, size=11.5, bold=True, color=INK)
    text(s, 4.15, y - 0.02, 3.8, 0.8, body, size=9.8, color=GRAY, line_spacing=1.12)

card(s, 8.3, 1.82, 4.33, 3.55, fill=WHITE, line=BORDER)
text(s, 8.55, 1.95, 3.8, 0.3, "本项目的与众不同", size=11, bold=True, color=MAGENTA)
bullets(s, 8.55, 2.3, 3.85, 2.9, [
    ("推理引擎自己写。", "只用 numpy，并与 scikit-fuzzy 逐点校验。"),
    ("冻结参数测试。", "只整定一次，再放到五个虚拟患者上。"),
    ("显式安全边界。", "安全行为是设计出来的，而不是副作用。"),
    ("可复现。", "Notebook 与固定随机种子可重建每个数字。"),
], size=10, gap=8)

text(s, 0.72, 5.62, 11.9, 0.3, "为什么选模糊逻辑而不是另外四个教程", size=10, bold=True, color=GRAY)
algos = [("神经网络", "需要大量数据"), ("模拟退火", "优化器"),
         ("遗传算法", "优化器"), ("群体智能", "优化器"),
         ("模糊逻辑（选中）", "实时、可审计")]
for i, (name, why) in enumerate(algos):
    x = 0.7 + i * 2.42
    chosen = i == 4
    card(s, x, 5.9, 2.3, 0.72, fill=(LIGHT if chosen else WHITE),
         line=(MAGENTA if chosen else BORDER))
    text(s, x + 0.14, 5.96, 2.05, 0.28, name, size=10, bold=True,
         color=(MAGENTA if chosen else INK))
    text(s, x + 0.14, 6.22, 2.05, 0.28, why, size=9, color=GRAY)

# ================================================================ 10. 架构 === #
s = content_slide(2, "系统架构：从一次血糖读数到一条胰岛素指令",
                  "从左往右讲。两个关键设计：安全层位于模糊模块之后；控制周期与 CGM 采样周期一致。")
boxes = [
    ("CGM 传感器", "5 分钟采样\n含噪声", MAGENTA),
    ("信号预处理", "指数平滑\n25 分钟趋势", MAGENTA),
    ("模糊控制器", "2 个输入\n25 条规则", ORANGE),
    ("安全监督层", "暂停 / 上限\n速率限制", ORANGE),
    ("胰岛素泵", "0 - 6 U/h\n皮下输注", MAGENTA),
]
bw, gap = 2.1, 0.33
for i, (title, sub, color) in enumerate(boxes):
    x = 0.7 + i * (bw + gap)
    card(s, x, 2.05, bw, 1.1, accent=color)
    text(s, x + 0.2, 2.16, bw - 0.3, 0.3, title, size=10.5, bold=True, color=INK)
    text(s, x + 0.2, 2.5, bw - 0.3, 0.55, sub, size=9, color=GRAY, line_spacing=1.05)
    if i < 4:
        shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + bw + 0.04),
                                 Inches(2.52), Inches(0.24), Inches(0.16))
        shp.fill.solid(); shp.fill.fore_color.rgb = GRAY
        shp.line.fill.background(); shp.shadow.inherit = False

card(s, 4.4, 3.78, 8.12, 0.9, fill=LIGHT, line=BORDER, accent=ORANGE)
text(s, 4.62, 3.9, 7.6, 0.3, "虚拟患者", size=10, bold=True, color=ORANGE)
text(s, 4.62, 4.17, 7.5, 0.4, "Bergman 最小模型 + 双室餐食吸收", size=10, color=INK)
shp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(11.3), Inches(3.22),
                         Inches(0.18), Inches(0.48))
shp.fill.solid(); shp.fill.fore_color.rgb = MAGENTA
shp.line.fill.background(); shp.shadow.inherit = False

arrow = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(1.86), Inches(4.14),
                           Inches(2.54), Inches(0.14))
arrow.fill.solid(); arrow.fill.fore_color.rgb = PINK
arrow.line.fill.background(); arrow.shadow.inherit = False
up = s.shapes.add_shape(MSO_SHAPE.UP_ARROW, Inches(1.72), Inches(3.22),
                        Inches(0.14), Inches(1.0))
up.fill.solid(); up.fill.fore_color.rgb = PINK
up.line.fill.background(); up.shadow.inherit = False
text(s, 2.1, 3.86, 2.6, 0.25, "血糖，每 5 分钟采样一次", size=9, color=GRAY)

card(s, 0.7, 5.3, 11.93, 0.95, fill=WHITE, line=BORDER)
items = [("控制周期", "5 分钟——CGM 采样周期，每个采样点做一次决策", MAGENTA),
         ("决策路径", "模糊化 → 25 条规则 → 取大汇总 → 质心去模糊 → 安全层", ORANGE),
         ("执行", "指令经速率限制，泵不会突变", GRAY)]
for i, (title, body, color) in enumerate(items):
    x = 0.95 + i * 3.95
    text(s, x, 5.42, 3.6, 0.28, title, size=10, bold=True, color=color)
    text(s, x, 5.7, 3.7, 0.5, body, size=9.3, color=GRAY, line_spacing=1.1)

# ============================================================ 11. 安全层 === #
s = content_slide(2, "5 分钟控制循环，以及守住安全底线的规则",
                  "两条信息：这个循环能在单片机上跑；安全是模糊模块无法越过的边界。")
steps = [("采样", "每 5 分钟读取 CGM；剔除过期读数。"),
         ("估计", "指数平滑（α = 0.35），拟合 25 分钟斜率。"),
         ("模糊化", "把偏差与趋势各自映射为五个语言值。"),
         ("推理", "25 条规则取小，取大汇总，质心去模糊。"),
         ("安全监督", "限幅、限速、暂停，再下发给泵。")]
for i, (title, body) in enumerate(steps):
    y = 1.95 + i * 0.92
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.72), Inches(y), Inches(0.38),
                              Inches(0.38))
    circ.fill.solid(); circ.fill.fore_color.rgb = MAGENTA if i < 4 else ORANGE
    circ.line.fill.background(); circ.shadow.inherit = False
    tf = circ.text_frame
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(i + 1)
    r.font.name = CJK_FONT; r.font.size = Pt(10); r.font.bold = True
    r.font.color.rgb = WHITE
    text(s, 1.25, y - 0.02, 1.5, 0.3, title, size=11.5, bold=True, color=INK)
    text(s, 2.72, y + 0.02, 3.3, 0.7, body, size=9.8, color=GRAY, line_spacing=1.1)

card(s, 6.4, 1.82, 6.2, 4.55, fill=LIGHT, line=BORDER)
text(s, 6.68, 1.95, 5.7, 0.3, "安全监督层——确定性逻辑，位于模糊推理之外", size=10,
     bold=True, color=ORANGE)
safety = [("低血糖暂停", "血糖 < 80 mg/dL → 0 U/h"),
          ("预测性暂停", "预测 30 分钟后 < 90 mg/dL → 0 U/h"),
          ("硬上限", "6 U/h，是程序基础率的 6 倍"),
          ("速率限制", "每个 5 分钟周期变化不超过 1 U/h"),
          ("剂量封顶", "体内高于基础量的胰岛素 < 10 U")]
for i, (name, rule) in enumerate(safety):
    y = 2.4 + i * 0.64
    rect(s, 6.72, y + 0.1, 0.1, 0.1, fill=ORANGE, radius=0.5)
    text(s, 6.92, y, 2.4, 0.3, name, size=10.5, bold=True, color=INK)
    text(s, 9.35, y, 3.1, 0.3, rule, size=9.5, color=GRAY)
text(s, 6.68, 5.62, 5.7, 0.5,
     "每一条都是硬性限制：它可以把速率置零，而模糊输出永远无法越过它。",
     size=9.5, color=ORANGE, italic=True, line_spacing=1.15)

# ============================================================ 12. 章节 04 === #
s = divider(4, "理论与方法")
notes(s, "第四部分：模糊集合、规则库、一次完整推理，以及如何验证。")

# ============================================================ 13. 隶属度 === #
s = content_slide(3, "语言变量与隶属度函数",
                  "偏差刻意做成非对称：控制器对“极高”的反应必须比对“偏低”更快。输出论域限制在 0-6 U/h。")
picture(s, "fig_membership.png", 1.05, 1.72, w=11.2)
for i, (title, body, color) in enumerate([
        ("刻意非对称", "对“极高”的反应快于对“偏低”", MAGENTA),
        ("刻意重叠", "两条规则共同决策，而不是硬切换", ORANGE),
        ("输出有界", "0-6 U/h，模糊模块无法越过安全上限", GRAY)]):
    x = 0.7 + i * 4.02
    card(s, x, 5.92, 3.82, 0.78, fill=WHITE, line=BORDER, accent=color)
    text(s, x + 0.2, 5.99, 3.5, 0.3, title, size=10, bold=True, color=INK)
    text(s, x + 0.2, 6.24, 3.55, 0.4, body, size=9, color=GRAY, line_spacing=1.05)

# ============================================================ 14. 规则库 === #
s = content_slide(3, "规则库就是控制器——25 条规则，没有黑箱",
                  "拿一个单元格讲解：偏高一行的“快速上升”列指向“极高”。再走算例：两条规则、两个 α、一个质心。")
err_terms = ["极低", "偏低", "正常", "偏高", "极高"]
trend_terms = ["快速下降", "下降", "平稳", "上升", "快速上升"]
data = [["零", "零", "零", "零", "低"],
        ["零", "零", "低", "低", "高"],
        ["低", "基础", "基础", "高", "极高"],
        ["高", "高", "极高", "极高", "极高"],
        ["高", "极高", "极高", "极高", "极高"]]
shades = {"零": RGBColor(0xF9, 0xDC, 0xE4), "低": RGBColor(0xFC, 0xE7, 0xD9),
          "基础": RGBColor(0xF6, 0xF1, 0xEA), "高": RGBColor(0xF7, 0xD3, 0xDE),
          "极高": PINK}
shape = s.shapes.add_table(6, 6, Inches(0.7), Inches(2.02), Inches(6.6), Inches(3.5))
tbl = shape.table
tblPr = tbl._tbl.find(qn("a:tblPr"))
for child in list(tblPr):
    if child.tag == qn("a:tableStyleId"):
        tblPr.remove(child)
tbl.columns[0].width = Inches(1.3)
for j in range(1, 6):
    tbl.columns[j].width = Inches(1.06)
set_cell(tbl.cell(0, 0), "偏差 \\ 趋势", size=8.5, bold=True, color=WHITE, fill=MAGENTA,
         align=PP_ALIGN.CENTER)
for j, t in enumerate(trend_terms, start=1):
    set_cell(tbl.cell(0, j), t, size=9, bold=True, color=WHITE, fill=MAGENTA,
             align=PP_ALIGN.CENTER)
for i, e in enumerate(err_terms, start=1):
    set_cell(tbl.cell(i, 0), e, size=9, bold=True, color=WHITE, fill=MAGENTA,
             align=PP_ALIGN.CENTER)
    for j, v in enumerate(data[i - 1], start=1):
        set_cell(tbl.cell(i, j), v, size=9, bold=(v == "极高"), fill=shades[v],
                 align=PP_ALIGN.CENTER)
    tbl.rows[i].height = Inches(0.55)
tbl.rows[0].height = Inches(0.38)

text(s, 0.7, 5.66, 6.6, 0.8,
     "行：偏差的语言值；列：趋势的语言值；单元格：该规则输出的胰岛素速率语言值。"
     "一条规则读作：若偏差为“偏高”且趋势为“快速上升”，则速率为“极高”。",
     size=9.5, color=GRAY, line_spacing=1.2)

card(s, 7.55, 2.02, 5.08, 3.15, fill=LIGHT, line=BORDER)
text(s, 7.78, 2.14, 4.6, 0.3, "算例：130 mg/dL，趋势 +0.4 mg/dL/min", size=9.5,
     bold=True, color=MAGENTA)
rich(s, 7.78, 2.46, 4.7, 2.6, [
    [("①  模糊化", {"bold": True, "size": 10, "color": ORANGE})],
    [("偏差 +20 → μ(正常)=0.33，μ(偏高)=0.50", {"size": 9.5, "color": INK})],
    [("趋势 +0.4 → μ(上升)=0.80", {"size": 9.5, "color": INK})],
    [("②  两条规则被激活", {"bold": True, "size": 10, "color": ORANGE})],
    [("正常 且 上升 → 高，  α = 0.33", {"size": 9.5, "color": INK})],
    [("偏高 且 上升 → 极高，α = 0.50", {"size": 9.5, "color": INK})],
    [("③  汇总后取质心 → 4.46 U/h", {"bold": True, "size": 10, "color": MAGENTA})],
], line_spacing=1.38, space_after=2)
text(s, 7.78, 5.38, 4.7, 0.8,
     "α = 两个前提隶属度的较小者；蕴含取 min(α, 输出集合)；汇总取各规则较大者；"
     "去模糊化用质心法。", size=9, color=GRAY, line_spacing=1.12)

# ============================================================ 15. 推理 === #
s = content_slide(3, "推理分步演示：模糊化、规则评估、汇总",
                  "指出第三张图的凹陷：两个输出集合取大汇总，质心落在两者之间——这正是模糊推理在“权衡”。")
picture(s, "fig_inference.png", 0.85, 1.7, w=11.6)
for i, (title, body) in enumerate([
        ("模糊化", "一个精确值 → 两个隶属度"),
        ("规则评估", "α 取前提的较小者，输出集合按 α 截断"),
        ("汇总", "各规则取大，质心 = 4.46 U/h")]):
    x = 0.7 + i * 4.02
    card(s, x, 5.85, 3.82, 0.8, fill=WHITE, line=BORDER,
         accent=MAGENTA if i == 0 else ORANGE)
    text(s, x + 0.2, 5.92, 3.5, 0.28, title, size=10, bold=True,
         color=MAGENTA if i == 0 else ORANGE)
    text(s, x + 0.2, 6.19, 3.55, 0.35, body, size=9, color=GRAY)

# ============================================================ 16. 曲面 === #
s = content_slide(3, "控制曲面，以及与 scikit-fuzzy 的交叉校验",
                  "曲面说明规则库在两个方向上单调。交叉校验这个数字是可信度关键：我们的引擎与参考库相差 1e-5。")
picture(s, "fig_surface.png", 0.7, 1.75, w=6.75)
card(s, 7.75, 1.82, 4.88, 2.5, fill=LIGHT, line=BORDER)
text(s, 7.98, 1.94, 4.4, 0.3, "去模糊化方法对比", size=10, bold=True, color=MAGENTA)
text(s, 7.98, 2.24, 1.9, 0.28, "方法", size=9, bold=True, color=GRAY)
text(s, 10.2, 2.24, 2.3, 0.28, "输出 (U/h)", size=9, bold=True, color=GRAY,
     align=PP_ALIGN.RIGHT)
for i, (m, v) in enumerate([("质心 centroid", "4.46"), ("平分 bisector", "4.61"),
                            ("平均最大 MOM", "5.20"), ("最小最大 SOM", "4.40"),
                            ("最大最大 LOM", "6.00")]):
    y = 2.55 + i * 0.29
    text(s, 7.98, y, 2.0, 0.26, m, size=9.5, color=INK, bold=(i == 0))
    text(s, 10.2, y, 2.3, 0.26, v, size=9.5, color=MAGENTA if i == 0 else GRAY,
         bold=(i == 0), align=PP_ALIGN.RIGHT)
text(s, 7.98, 4.02, 4.4, 0.28, "同一汇总集合；质心是折中的选择", size=8.5,
     color=GRAY, italic=True)

card(s, 7.75, 4.45, 4.88, 1.1, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 7.98, 4.56, 4.4, 0.28, "引擎交叉校验", size=10, bold=True, color=ORANGE)
text(s, 7.98, 4.84, 4.5, 0.6,
     "复现教程风扇算例，与 scikit-fuzzy 偏差 3.3 × 10⁻⁵ %（8 °C 时为 9.2857 %）。",
     size=9.2, color=INK, line_spacing=1.1)
text(s, 0.72, 5.95, 6.8, 0.8,
     "对两个输入都单调，并在 6 U/h 处饱和——这是设计特性而非缺陷：安全层是唯一能越过"
     "模糊包络的环节。", size=9.3, color=GRAY, line_spacing=1.2)

# ============================================================ 17. 实验 === #
s = content_slide(3, "验证方案：虚拟患者、名义一天、患者队列",
                  "强调“不告知餐食”让对比更诚实，“参数冻结”让队列实验变成鲁棒性测试。")
card(s, 0.7, 1.82, 3.82, 2.35, fill=WHITE, line=BORDER, accent=MAGENTA)
text(s, 0.95, 1.93, 3.4, 0.3, "虚拟患者", size=10, bold=True, color=MAGENTA)
rich(s, 0.95, 2.26, 3.45, 1.3, [
    [("dG/dt = EGP(I) − X·G − 肾排泄 + Ra(t)", {"size": 8.8, "color": INK})],
    [("dX/dt = p₂·(X_ss(I) − X)", {"size": 8.8, "color": INK})],
    [("胰岛素：两个皮下吸收位点", {"size": 8.8, "color": INK})],
    [("餐食：双室肠道吸收", {"size": 8.8, "color": INK})],
], line_spacing=1.55, space_after=1)
text(s, 0.95, 3.66, 3.45, 0.4, "70 kg；葡萄糖分布容积 0.16 L/kg；CGM 滞后 8 min；噪声 1.5 mg/dL",
     size=8.5, color=GRAY, line_spacing=1.05)

card(s, 4.72, 1.82, 3.82, 2.35, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 4.97, 1.93, 3.4, 0.3, "实验设计", size=10, bold=True, color=ORANGE)
bullets(s, 4.97, 2.26, 3.45, 1.9, [
    ("名义场景：", "3 天、3 个随机种子，餐食 45/70/75 g，均不告知。"),
    ("患者队列：", "5 人，敏感性 0.6-1.6 倍，基础率按个体标定。"),
    ("对照组：", "固定基础率、基础-餐时、PID、FuzzyAP。"),
    ("参数冻结：", "每条控制策略只在名义患者上整定一次。"),
], size=9, gap=6)

card(s, 8.74, 1.82, 3.89, 2.35, fill=WHITE, line=BORDER, accent=GRAY)
text(s, 8.99, 1.93, 3.4, 0.3, "评价指标", size=10, bold=True, color=GRAY)
for i, (a, b) in enumerate([("TIR", "70-180 mg/dL"), ("TBR", "< 70 与 < 54 mg/dL"),
                            ("TAR", "> 180 与 > 250 mg/dL"), ("均值 / CV", "血糖波动性"),
                            ("TDI", "每日胰岛素总量 U")]):
    y = 2.28 + i * 0.35
    text(s, 8.99, y, 1.1, 0.28, a, size=9.5, bold=True, color=INK)
    text(s, 10.1, y, 2.4, 0.28, b, size=9, color=GRAY)

card(s, 0.7, 4.35, 11.93, 0.85, fill=WHITE, line=BORDER)
text(s, 0.95, 4.46, 2.4, 0.28, "一个仿真日", size=9.5, bold=True, color=MAGENTA)
x0, x1 = 3.9, 11.2
rect(s, x0, 4.72, x1 - x0, 0.03, fill=PINK)
for label, hour in [("07:30 / 45 g", 7.5), ("13:00 / 70 g", 13.0), ("19:00 / 75 g", 19.0)]:
    x = x0 + hour / 24.0 * (x1 - x0)
    rect(s, x - 0.06, 4.66, 0.13, 0.13, fill=ORANGE, radius=0.5)
    text(s, x - 0.62, 4.4, 1.25, 0.25, label, size=8.5, color=GRAY,
         align=PP_ALIGN.CENTER)

card(s, 0.7, 5.42, 11.93, 0.98, fill=LIGHT, line=BORDER)
text(s, 0.95, 5.52, 2.4, 0.28, "公平原则", size=9.5, bold=True, color=ORANGE)
text(s, 0.95, 5.8, 11.3, 0.5,
     "所有组使用相同的 CGM 采样与噪声 / 任何控制器都不获得餐食信息 / 场景与随机种子完全一致 / "
     "不按患者重新整定 / 指标在 12 小时预热后统计。", size=9.5, color=INK, line_spacing=1.15)

# ============================================================ 18. 章节 05 === #
s = divider(5, "结果与性能")
notes(s, "第五部分：一天、三天、五个患者。")

# ================================================================ 19. 单日 === #
s = content_slide(4, "未告知餐食的一天",
                  "把这一天讲成故事：早餐、午餐、晚餐都没有提前告知。FuzzyAP 用更柔和的方式回到目标区间。")
picture(s, "fig_day.png", 1.65, 1.74, w=10.0)
for i, (a, b, color) in enumerate([
        ("FuzzyAP 有 70 % 时间达标", "全程不低于 70 mg/dL", MAGENTA),
        ("基础-餐时以低血糖换达标", "8 % 时间低于 70 mg/dL", ORANGE),
        ("开环方案始终回不来", "64 % 时间高于 180 mg/dL", GRAY)]):
    x = 0.7 + i * 4.02
    card(s, x, 6.18, 3.82, 0.58, fill=WHITE, line=BORDER, accent=color)
    text(s, x + 0.18, 6.23, 3.55, 0.26, a, size=9.5, bold=True, color=INK)
    text(s, x + 0.18, 6.46, 3.55, 0.26, b, size=9, color=GRAY)

# ================================================================ 20. 指标 === #
s = content_slide(4, "三天、三个种子：数字背后的形状",
                  "读表格：达标上升、低血糖为零、均值下降。然后诚实地讲取舍——完美计碳的基础-餐时在达标率上仍更高。")
picture(s, "fig_metrics.png", 0.7, 1.9, w=6.35)
rows = [["控制器", "达标", "低血糖", "高血糖", "均值", "总剂量"],
        ["固定基础率", "36.4", "0.0", "63.6", "203", "24.0"],
        ["基础-餐时", "78.6", "8.0", "13.5", "116", "44.8"],
        ["PID", "67.3", "0.0", "32.7", "156", "55.4"],
        ["**FuzzyAP", "**70.4", "**0.0", "**29.6", "**147", "**69.0"]]
table(s, rows, 7.35, 1.85, 5.28, 2.35, [1.55, 0.75, 0.75, 0.75, 0.7, 0.78],
      font=9.5, header_font=9, row_h=(0.33, 0.4))
text(s, 7.35, 4.32, 5.3, 0.3,
     "达标/低血糖/高血糖为时间百分比（界值 70 与 180 mg/dL）；均值为 mg/dL；总剂量为 U/天。",
     size=8.5, color=GRAY)

card(s, 0.7, 4.78, 6.35, 1.55, fill=WHITE, line=BORDER, accent=MAGENTA)
text(s, 0.95, 4.9, 5.9, 0.28, "如何读这张图", size=9.5, bold=True, color=MAGENTA)
bullets(s, 0.95, 5.2, 5.95, 1.0, [
    ("达标时间比开环多 34 个百分点", "（36.4 % → 70.4 %）。"),
    ("全程零低血糖", "，从未低于 70 mg/dL。"),
    ("比 PID 高 3 个百分点", "，但多用了胰岛素（69 对 55 U/天）。"),
], size=9.2, gap=3)

card(s, 7.35, 4.78, 5.28, 1.55, fill=LIGHT, line=BORDER, accent=ORANGE)
text(s, 7.6, 4.9, 4.8, 0.28, "必须说明的取舍", size=9.5, bold=True, color=ORANGE)
text(s, 7.6, 5.2, 4.95, 1.05,
     "基础-餐时的 78.6 % 达标只在碳水计算完全准确时才成立。FuzzyAP 在完全不依赖用户输入的情况下"
     "达到 70.4 %，且没有低血糖。", size=9.2, color=INK, line_spacing=1.15)

# ================================================================ 21. 队列 === #
s = content_slide(4, "参数冻结，五个患者：谁在退化？",
                  "当敏感性变化 2.6 倍且无人重新整定时，只有模糊控制器同时保持最高的达标率和零低血糖。")
picture(s, "fig_cohort.png", 0.9, 1.66, w=11.5)
for i, (title, body, color) in enumerate([
        ("FuzzyAP 70.0 ± 8.5 %", "平均达标最高，每位患者均为 0 % 低血糖", MAGENTA),
        ("PID 66.1 ± 7.8 %", "安全，但始终低于模糊控制器", ORANGE),
        ("基础-餐时 67.5 ± 10.6 %", "平均 18 % 低血糖，P5 高达 46 %", GRAY)]):
    x = 0.7 + i * 4.02
    card(s, x, 5.75, 3.82, 0.8, fill=WHITE, line=BORDER, accent=color)
    text(s, x + 0.18, 5.82, 3.55, 0.28, title, size=9.5, bold=True, color=INK)
    text(s, x + 0.18, 6.1, 3.55, 0.4, body, size=9, color=GRAY, line_spacing=1.05)

# ============================================================ 22. 章节 06 === #
s = divider(6, "结论、影响与演示")
notes(s, "第六部分：证明了什么、对谁有价值，以及演示链接。")

# ================================================================ 23. 局限 === #
s = content_slide(5, "这些结果能证明什么，不能证明什么",
                  "在老师提问之前先讲出不成立的部分。下面四条“质疑—回应”就是最可能的四个问题。")
card(s, 0.7, 1.82, 5.85, 1.98, fill=LIGHT, line=BORDER, accent=MAGENTA)
text(s, 0.95, 1.93, 5.4, 0.28, "有证据支持", size=10, bold=True, color=MAGENTA)
bullets(s, 0.95, 2.26, 5.45, 1.4, [
    "血糖回路不需要对象模型：无模型、无增益调度的控制已经足够。",
    "五种去模糊化方法的结果都落在 4.4-6.0 U/h 之间，差别有限。",
    "安全必须是架构层面的：安全层让五位患者全部保持在 70 mg/dL 以上。",
], size=9.2, gap=5)

card(s, 6.78, 1.82, 5.85, 1.98, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 7.03, 1.93, 5.4, 0.28, "未被证明（以及为什么重要）", size=10, bold=True,
     color=ORANGE)
bullets(s, 7.03, 2.26, 5.5, 1.4, [
    "每个敏感性档位只有一个虚拟患者：个体差异是模型生成的，不是实测的。",
    "主结果中没有纳入运动、生病或传感器故障场景。",
    "每日胰岛素用量偏高（69 U/天），真实组织吸收可能不同。",
    "没有泵故障测试：安全层默认泵会执行指令。",
], size=9.2, gap=5)

text(s, 0.72, 4.02, 11.9, 0.28, "对效度的质疑，逐条回应", size=10, bold=True, color=GRAY)
threats = [
    ("是不是只靠安全层？", "PID 使用同一个安全层仍然只有 67.3 %，对比 70.4 %——提升来自规则本身。"),
    ("是不是运气好？", "3 个种子 × 3 天，且报告了离散程度，排序从未反转。"),
    ("是不是只有一个患者走运？", "五个敏感性档位（0.6-1.6 倍），参数冻结不动。"),
    ("模型可信吗？", "以基础状态 110 mg/dL、60 g 餐食峰值约 240 mg/dL 为锚点标定。"),
]
for i, (q, a) in enumerate(threats):
    y = 4.38 + i * 0.55
    text(s, 0.75, y, 3.3, 0.28, q, size=10, bold=True, color=INK)
    text(s, 4.1, y, 8.45, 0.42, a, size=9.4, color=GRAY, line_spacing=1.12)

# ================================================================ 24. 结论 === #
s = content_slide(5, "项目说明了什么，对谁有价值",
                  "落到四条结论，再讲影响：这就是评分表里的 core impact。")
card(s, 0.7, 1.82, 5.9, 3.15, fill=WHITE, line=BORDER, accent=MAGENTA)
text(s, 0.95, 1.93, 5.4, 0.28, "结论", size=10, bold=True, color=MAGENTA)
bullets(s, 0.95, 2.26, 5.45, 2.0, [
    ("25 条规则的模糊控制器", "在未告知餐食的条件下超过 PID（70.4 % 对 67.3 %）和开环（36.4 %）。"),
    ("全程没有低血糖", "，三天仿真与五位虚拟患者均如此。"),
    ("敏感性变化 2.6 倍仍然安全", "，而参数只整定过一次。"),
    ("方法可审计。", "每个输出都能回溯到临床看得懂的规则。"),
], size=9.8, gap=8)
kpis = [("70.4 %", "达标时间", MAGENTA), ("0 %", "低于 70 mg/dL", ORANGE),
        ("5 / 5", "患者保持安全", GRAY)]
for i, (value, label, color) in enumerate(kpis):
    x = 1.0 + i * 1.85
    text(s, x, 4.02, 1.75, 0.34, value, size=17, bold=True, color=color)
    text(s, x, 4.36, 1.75, 0.26, label, size=9, color=GRAY)

text(s, 7.0, 1.9, 5.6, 0.28, "核心影响", size=10, bold=True, color=ORANGE)
impacts = [("临床", "无需碳水计数的闭环控制，有望提高最不擅长估算剂量的患者的达标时间。", MAGENTA),
           ("安全", "显式、可测试的安全边界，比黑箱控制器的隐式增益更容易通过认证。", ORANGE),
           ("可及性", "可在单片机上运行——对资源有限的基层诊所是可负担的方案。", GRAY)]
for i, (title, body, color) in enumerate(impacts):
    y = 2.24 + i * 0.92
    rect(s, 7.0, y + 0.02, 0.06, 0.72, fill=color)
    text(s, 7.18, y, 5.3, 0.28, title, size=10.5, bold=True, color=INK)
    text(s, 7.18, y + 0.29, 5.35, 0.6, body, size=9.2, color=GRAY, line_spacing=1.12)

card(s, 0.7, 5.2, 11.93, 1.0, fill=LIGHT, line=BORDER)
text(s, 0.95, 5.32, 2.4, 0.28, "后续工作", size=9.5, bold=True, color=MAGENTA)
text(s, 0.95, 5.6, 11.3, 0.5,
     "加入运动与传感器故障场景 / 换用经过验证的队列模型（UVA/Padova）/ 搭建故障注入测试台 / "
     "与模型预测控制（MPC）做对照。", size=9.8, color=INK, line_spacing=1.15)

# ================================================================ 25. 链接 === #
s = content_slide(5, "观看演示、查看代码、打开幻灯片",
                  "用链接收尾。如果现场无法播放视频，就运行 Notebook 跑一天，让老师看到控制器在工作。")
links = [
    ("演示视频", "youtube.com/watch?v=<video-id>", "4 分钟讲解：单日曲线、规则激活、队列对比", MAGENTA),
    ("代码仓库", "github.com/<username>/fuzzyap", "推理引擎、虚拟患者、实验脚本、绘图", INK),
    ("Notebook", "colab.research.google.com/.../FuzzyAP_Demo.ipynb", "两分钟内端到端跑完", ORANGE),
    ("本 PPT", "drive.google.com/.../FuzzyAP_Project_Report.pptx", "即当前文件", MAGENTA),
]
for i, (title, link, desc, color) in enumerate(links):
    y = 1.82 + i * 1.1
    card(s, 0.7, y, 7.5, 0.98, fill=WHITE, line=BORDER, accent=color)
    text(s, 0.95, y + 0.09, 2.0, 0.26, title, size=9, bold=True, color=GRAY)
    text(s, 0.95, y + 0.33, 6.9, 0.28, link, size=10.5, bold=True, color=color)
    text(s, 0.95, y + 0.62, 6.9, 0.26, desc, size=9, color=GRAY)

card(s, 8.5, 1.82, 4.13, 2.35, fill=LIGHT, line=BORDER)
text(s, 8.75, 1.93, 3.6, 0.28, "三步复现", size=10, bold=True, color=MAGENTA)
rich(s, 8.75, 2.26, 3.7, 1.8, [
    [("1.  ", {"bold": True, "size": 9, "color": ORANGE}),
     ("pip install numpy scikit-fuzzy matplotlib", {"size": 8.8, "color": INK})],
    [("2.  ", {"bold": True, "size": 9, "color": ORANGE}),
     ("python scripts/run_study.py", {"size": 8.8, "color": INK})],
    [("3.  ", {"bold": True, "size": 9, "color": ORANGE}),
     ("python scripts/make_figures.py", {"size": 8.8, "color": INK})],
    [("固定随机种子 → 结果完全一致。", {"size": 8.8, "color": GRAY, "italic": True})],
], line_spacing=1.5, space_after=1)

card(s, 8.5, 4.35, 4.13, 1.35, fill=WHITE, line=BORDER, accent=ORANGE)
text(s, 8.75, 4.46, 3.6, 0.28, "提交前请替换", size=10, bold=True, color=ORANGE)
text(s, 8.75, 4.74, 3.7, 0.85,
     "替换以上四个链接占位符与封面信息，并将视频以“不公开”方式上传到 YouTube。",
     size=9.2, color=INK, line_spacing=1.15)

# ================================================================ 26. 致谢 === #
s = dup(DONORS[22])
for sh in s.shapes:
    t = shape_text(sh)
    if t.startswith("Respondent"):
        set_lines(sh.text_frame, ["汇报人：<姓名>"], size=14, bold=True)
    elif t.startswith("Instructor"):
        set_lines(sh.text_frame, ["课程：<课程代码> / 第 <n> 组"], size=14, bold=True)
    elif t.startswith("Major"):
        set_lines(sh.text_frame, ["专业：生物医学工程"], size=14, bold=True)
    elif t.startswith("Research"):
        set_lines(sh.text_frame, ["算法：模糊逻辑"], size=14, bold=True)
notes(s, "结束语：一句话讲结果，一句话讲局限，然后请老师提问。")
