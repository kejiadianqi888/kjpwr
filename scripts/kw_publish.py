# -*- coding: utf-8 -*-
"""关键词驱动的内容生成与自动归类（kjpwr.com）

输入：data/keywords.json（中文拓展库）、data/keywords_en.json（英文拓展库）
输出：data/auto_news.json（中文文章，追加）、data/auto_news_en.json（英文文章，追加）
      data/kw_state.json（进度）、data/kw_ledger.tsv（台账）

按词类型套用不同写作模板，文章自动带上产品线分类（cat），build.py 据此生成
/news/cat/<分类>/ 归类页；每篇含内链（产品页、方案页、联系页）、参数表引用、
FAQ 三问，正文中文 ≥1500 字、英文 ≥300 词。
"""
import json
import re
import sys
import hashlib
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
import data as D  # noqa
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kw_lib as L  # noqa

KW_CN = ROOT / "data" / "keywords.json"
KW_EN = ROOT / "data" / "keywords_en.json"
OUT_CN = ROOT / "data" / "auto_news.json"
OUT_EN = ROOT / "data" / "auto_news_en.json"
STATE = ROOT / "data" / "kw_state.json"
LEDGER = ROOT / "data" / "kw_ledger.tsv"

# 词类型 → 自动归类栏目
CAT = {
    "核心词": "术语与选型",
    "规格参数长尾": "参数解读",
    "应用场景长尾": "工程应用",
    "疑问解答长尾": "选型问答",
    "价格询价长尾": "价格与采购",
    "厂家供应商长尾": "厂家与交付",
    "地域长尾": "厂家与交付",
    "对比辨析长尾": "对比分析",
    "故障维护长尾": "运维与故障",
    "定制属性长尾": "定制服务",
    "标准认证长尾": "标准与认证",
    "行业方案词": "行业方案",
    "出口外贸词": "出口与认证",
    "品牌词": None,  # 品牌词不生成文章，由关于页承载
}
TYPE_SLUG = {
    "核心词": "what", "规格参数长尾": "spec", "应用场景长尾": "app", "疑问解答长尾": "qa",
    "价格询价长尾": "price", "厂家供应商长尾": "factory", "地域长尾": "region",
    "对比辨析长尾": "compare", "故障维护长尾": "trouble", "定制属性长尾": "custom",
    "标准认证长尾": "cert", "行业方案词": "solution", "出口外贸词": "export", "品牌词": "brand",
}

LINES_SHORT = {
    "50Hz/60Hz转换电源": "频率转换电源", "变频变压器": "变频变压器", "变频电源": "变频电源",
    "交流稳频稳压电源": "稳频稳压电源", "岸电变频电源": "岸电电源", "无局放试验变频电源": "无局放试验电源",
    "交流调频调压电源": "调频调压电源", "400Hz中频电源": "400Hz电源", "通用/品牌": "变频电源",
}
PROD_BY_NAME = {p["name"]: p for p in D.PRODUCTS}
PROD_BY_SLUG = {p["slug"]: p for p in D.PRODUCTS}


def specmap(p):
    try:
        return dict(D.SPECS.get(p["slug"], []))
    except Exception:
        return {}


def pick(d, *keys, default=""):
    for k in keys:
        if k in d and d[k]:
            return d[k]
    return default


def h(kw, n):
    """稳定散列，用于模板变体选择"""
    return int(hashlib.md5(kw.encode("utf-8")).hexdigest(), 16) % n


def page_rel(page):
    """关键词库里的目标页面 → 文章内链（文章在 /news/<slug>/ 下，深度 2）"""
    p = (page or "/").strip("/")
    return "/" + (p + "/" if p else "")


def para_stats(p):
    s = specmap(p)
    return (pick(s, "容量范围"), pick(s, "输出电压"), pick(s, "输出频率", "频率范围"),
            pick(s, "电压精度"), pick(s, "波形失真"), pick(s, "整机效率"), pick(s, "过载能力"),
            pick(s, "通讯接口"))


# ---------------------------------------------------------------- 中文模板

# ---------------------------------------------------------------- 通用增补块（多变体，降低同模板重复）
import math

V_DELIVERY = [
    "<p>交付与验收是很容易被忽略的一段。设备到场后建议先做四项核对：铭牌与合同型号是否一致、柜内器件有无运输损伤、随机技术文件（说明书、原理图、接线图、参数表、保护定值记录、合格证）是否齐全、进出线与接地标识是否清楚。核对通过再上电，能避免大部分“到场即故障”的争议。</p>",
    "<p>设备到场后的核对顺序可以按“外观—文件—铭牌—接线”来走：先看柜体有无磕碰和受潮、门锁与铰链是否完好；再对随机文件清单（说明书、电气原理图、接线图、出厂检验记录、合格证）；然后核对铭牌上的型号、容量、电压频率与合同是否一致；最后检查进出线端子、接地铜排与标识。四步都过了再送电，比出了问题再翻合同省事得多。</p>",
    "<p>很多争议其实出在“到场验收”这一环。建议在发货前就约定验收清单：包装与防潮、柜内器件与运输紧固、随机技术文件（说明书、原理图、接线图、参数表、保护定值单、合格证）、铭牌与合同一致性、进出线与接地标识。到货后当场清点签收，有问题当场拍照留档，后续处理会顺畅很多。</p>",
]
V_MYTH = [
    "<p>使用中有三个反复出现的误区值得提前说清：一是把标称容量当有功功率用，感性负载按 kVA 折算后实际可带功率下降；二是忽略散热条件，柜内温度偏高时仍按满载运行，器件寿命会明显缩短；三是保护定值长期不核对，现场改造过负载或电缆后仍沿用出厂值，容易出现误动作或该动作时不动作。</p>",
    "<p>几个常见的认识偏差：其一是把“标称 kVA”直接当“能带多少 kW”，感性负载功率因数低，同样 kVA 能带的有功功率要打折；其二是只看容量不看输出电流，低电压大电流负载按铭牌电流校核更准；其三是以为保护定值出厂设定就一直适用，现场改过电缆或负载后不重新核对，容易出现误动或拒动。</p>",
    "<p>使用中最容易踩的三个坑：一是环境温度高、柜内散热差时仍按额定容量满载，器件寿命会明显下降；二是负载启动方式没交代清楚（直接启动、软启、变频启动），冲击电流差别很大；三是通讯接入时才发现协议版本或点表对不上，需要返工。把这三条在询价阶段说清楚，后面能省不少事。</p>",
]
V_EXPAND = [
    "<p>如果后续要扩容或并机，选型阶段就要预留：变压器容量与进线开关留出余量、柜体预留并机接口、控制方式支持主从或负载均分。现场改造的代价通常比出厂预留高得多，这一点在新建项目里尤其值得提前规划。另外，接入产线系统的项目要把通讯点表、地址规划与上位机协议版本在图纸阶段定下来，避免设备到场后才发现对接不上。</p>",
    "<p>还要考虑后续扩展。产线加设备、负载增大时，往往需要并机或增容：选型时把柜体并机接口、进线开关容量、母排余量预留出来，比后期换柜便宜得多。需要接入 PLC、DCS 或能源管理系统的项目，应在图纸阶段把通讯协议（Modbus RTU/TCP）、点表、地址规划和上位机版本确认下来。</p>",
    "<p>关于余量与并机：不建议让设备长期贴着 100% 容量运行，留 15%～25% 余量既有利于温升，也方便以后加负载。若计划并机，主从控制或负载均分方式要在订货时说明，现场只需按图接线并设置拨码或参数；同时要核对每台机的输出电缆长度与阻抗一致，否则均流效果会打折扣。</p>",
]

GEN_POOL = [
    "如果要把{kw}的报价做实，建议一次把这几项发给厂家：负载清单（设备名称、功率、启动方式、数量）、输入电源（电压、相数、频率、是否带中性线）、输出要求（电压、频率、是否连续可调）、使用场合（室内/室外、海拔、环境温度）、以及是否需要通讯接口与认证文件。信息越全，报价单里的配置越准确，后期变更也少。",
    "现场条件往往决定配置：配电柜到设备位置的电缆长度（影响压降与线径）、是否有单独的接地网、柜体搬运通道与门宽、通风散热条件、以及周围是否有变频器、大功率开关等干扰源。改造项目还要额外确认旧设备的拆除顺序与停电窗口。",
    "运输与吊装也属于交付的一部分。大容量柜体建议整机发运并带底部槽钢，吊装时用柜体吊环四点起吊、不得用门板或母排受力；到场后先检查减震与紧固件，长期存放要通电除湿。若需拆分运输，要提前约定现场组装与二次接线由谁负责。",
    "交付时建议安排一次操作培训：开机前检查、正常启停、报警复位、参数设定与权限管理、日常点检项目。培训对象包括值班电工和工艺人员。把操作步骤和报警代码表贴在柜门内侧，能显著减少误操作和电话求助。",
    "质保期内外的服务边界要在合同里写清：质保时长与起算点（发货或验收）、响应时间、易损件与备件清单（风机、熔断器、滤网、控制板）、是否含现场服务与差旅。备件按“一用一备”准备关键易损件，能缩短故障停机时间。",
    "日常巡检可以固定成一张表：运行电流与电压、柜内温度、风机运转与滤网堵灰、母排与端子温升（红外测温）、报警记录、绝缘电阻（定期）。发现风机停转、滤网积灰或接线发热要及时处理，大部分故障都能在早期被发现。",
    "并联扩容要提前规划：并机接口、均流方式（主从或负载均分）、输出电缆长度与阻抗一致、以及并机后的保护定值协调。后期加装往往需要停机改柜，订货时预留并机端子和控制线，代价小得多。",
    "电磁兼容方面：输出到敏感负载的电缆应屏蔽或走金属桥架，远离信号线；输入侧若有变频器、整流设备，建议评估谐波与浪涌；需要时加装输入电抗器或滤波器。接地采用单点接地并保证接地电阻符合规范，是抑制干扰最便宜有效的办法。",
    "环境适应上：粉尘多的场合要加防尘滤网并定期清理，潮湿或沿海环境要注意柜内防凝露（可选除湿加热器），户外使用要选防护等级合适的柜体或集装箱方案，高温场合要核对降容曲线。",
    "噪声与振动：风机强制冷却的机型在满载时噪声相对明显，安装在办公区附近时应考虑隔音或选择低噪声方案；大电流母排的紧固与支撑也要到位，避免长期振动造成松脱发热。",
    "计量与校准：设备自带的电压表、电流表、频率表属于指示仪表，需要用于结算或试验记录时，应外接经校准的功率分析仪或电能表，并确认互感器变比与接线。定期比对可以及早发现显示偏差。",
    "技术协议的要点包括：型号与容量、输入输出范围、精度与波形指标、保护功能与定值、通讯接口与协议、随机文件清单、验收方法与标准、包装运输、质保与服务、备件与培训。把这几条写成表格逐项确认，后面的分歧会少很多。",
    "旧设备改造替换时，先核对旧机的铭牌参数与实际负载，再对照新机的容量、外形尺寸、进出线方向与接口位置；有条件的话保留原电缆并校核其载流量与长度，减少土建改造。停机窗口要提前与生产协调，拆装与二次接线顺序编成步骤单。",
    "能耗与计量：整机效率高意味着长期运行电费低，选型时把效率与五年运行时间一并估算更有意义。若需要按工序计量能耗，可在输出侧加装电能表或通过通讯读取运行数据。",
    "关于{kw}的采购周期：标准机型通常有常备料，交期较短；非标电压、频率、容量或接口的项目需要按图排产并做带载测试，交期会相应拉长。投标或大修项目应提前锁定排产窗口，并把到货、安装、调试时间倒排成计划。",
]


def kw_numbers(kw):
    def g(m):
        if not m:
            return None
        for grp in m.groups():
            if grp:
                return float(grp)
        return None
    kva = g(re.search(r"(\d+(?:\.\d+)?)\s*(?:kVA|KVA|kva|千伏安)", kw))
    rest = re.sub(r"\d+(?:\.\d+)?\s*(?:kVA|KVA|kva|千伏安)", " ", kw)      # 先剔掉 kVA，避免被当成 kV
    mv = re.search(r"(\d+(?:\.\d+)?)\s*(?:kV|KV|千伏)(?![A-Za-z])|(\d+(?:\.\d+)?)\s*(?:V|伏)(?![A-Za-z])", rest)
    if mv is None and rest is not kw:
        mv = None
    volt = g(mv)
    if volt and mv and mv.group(1):
        volt *= 1000
    hz = g(re.search(r"(\d+(?:\.\d+)?)\s*(?:Hz|HZ|hz|赫兹)", kw))
    return kva, volt, hz


def calc_block(p, kw):
    """关键词里带容量/电压/频率时，做一次可复核的电流、开关、线径粗算（每篇数值不同）"""
    kva, volt, hz = kw_numbers(kw)
    if not (kva and volt):
        return None
    three_phase = volt >= 300
    i_rated = kva * 1000 / (1.732 * volt) if three_phase else kva * 1000 / volt
    brk = next((b for b in (16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600) if b >= i_rated * 1.25), int(i_rated * 1.3))
    mm = next((m for lim, m in ((20, 4), (32, 6), (50, 10), (80, 16), (110, 25), (145, 35), (200, 70), (250, 95), (310, 120), (400, 150), (500, 185), (630, 240)) if i_rated <= lim), 300)
    phase_txt = "三相" if three_phase else "单相"
    t = (f"<p>按{kw}给出的字面参数做一次粗算：容量 {kva:g}kVA、输出 {volt:g}V，{phase_txt}额定输出电流约 {i_rated:.0f}A"
         f"（{'三相按 I=S/(1.732×U)' if three_phase else '单相按 I=S/U'}）。进线开关按 1.25 倍余量取，建议不小于 {brk}A；"
         f"铜芯电缆截面可先按 {mm}mm² 估算，再按敷设距离和允许压降复核。这只是纸面校核，实际还要叠加负载的启动电流、同时率与柜内温升条件。</p>")
    if hz:
        if hz >= 400:
            t = t[:-4] + f"另外频率 {hz:g}Hz 已进入中频段，输出电缆的集肤效应和电感压降比工频明显，长距离输出要按中频重新核算线径与补偿。</p>"
        else:
            t = t[:-4] + f"频率为 {hz:g}Hz，与国内 50Hz 电网不同，输入侧整流与输出逆变都要按该频率整定，试验类负载还要确认扫频范围覆盖你的试验点。</p>"
    return t


def line_pool(p, kw):
    s = specmap(p)
    cap, vo, fo, prec, thd, eff, ovl, comm = para_stats(p)
    apps = "、".join(p.get("apps", [])[:4]) or "工业供电与试验场合"
    hi = p.get("highlights", [])
    cool = pick(s, "冷却方式", default="风扇强制风冷")
    out = []
    out.append(f"<p>从使用场景看，{p['name']}常被用在{apps}等场合。这些场合的共同点是负载对电压和频率有明确要求，而现场电网给不了：要么频率制式不对（50Hz 设备接到 60Hz 电网，或者反过来），要么电压波动、谐波、闪变超出设备允许范围。把需求拆成“输入条件、输出指标、负载特性、安装环境”四行写进技术协议，选型基本不会跑偏。</p>")
    out.append(f"<p>{p['name']}的过载能力口径是：{ovl or '按技术协议'}。电机、变压器类负载的启动电流可达额定值的数倍，选容量时不能只看稳态功率；恒功率负载（如开关电源、变频器前端）在欠压下还会拉大输入电流，需要按最恶劣工况校核。</p>")
    out.append(f"<p>如果设备要接入自动化系统，通讯接口这一项要提前确认：本系列支持 {comm or 'RS485'}，接线采用屏蔽双绞线并单端接地，走线与动力电缆分开。PLC 侧的协议版本、寄存器地址与轮询周期在调试前对齐，比现场再摸索快得多。</p>")
    if hi:
        out.append(f"<p>这一系列的几个设计要点：{hi[0]}；{hi[1] if len(hi) > 1 else hi[0]}。这些特点决定了它在同类负载下的适用性，选型时可以和现场最在意的那条指标对应起来看。</p>")
    out.append(f"<p>散热方式为{cool}，安装时要保证进风口与出风口有足够空间（一般不小于 300mm），避免热风回流；多台并排安装时，柜间间距与通风组织的安排要在布置图上体现，必要时加装排风罩或风道。</p>")
    out.append(f"<p>波形与效率指标值得单独看：{'THD ' + thd if thd else '波形指标按样本'}{'、整机效率 ' + eff if eff else ''}。带试验负载或精密负载时，波形失真直接影响测量结果；长期连续运行的场合，效率每差一个百分点，一年电费差异就很可观。</p>")
    out.append(f"<p>和常见的替代方案比：UPS 侧重不间断供电、后备时间短，不适合长时间大功率变换；变频器为电机调速设计，输出 PWM 波形，不能当纯净正弦源使用；普通变压器只能变电压、改不了频率。{p['name']}的定位是“可调压、可调频、波形干净的交流源”，这一点决定了它的使用边界。</p>")
    out.append(f"<p>容量余量怎么定：先统计同时运行的负载总功率，按功率因数折算成 kVA，再叠加启动冲击的余量（阻性负载约 10%，感性负载按 1.5～3 倍核算），最后对照铭牌电流校核。有余量的机型温升更低、寿命更长，也方便以后加负载。</p>")
    return out


def uniq_blocks(p, kw, typ):
    """按关键词散列抽取的个性化补充段：数值核算 + 产品线场景 + 实务模板，使同模板不同词的文章内容各不相同"""
    blocks = []
    cb = calc_block(p, kw)
    if cb:
        blocks.append(cb)
    lp = line_pool(p, kw)
    n_line = 1 + h(kw + "|L", 2)
    start = h(kw + "|li", len(lp))
    for k in range(n_line):
        blocks.append(lp[(start + k * 3) % len(lp)])
    n_gen = 1 + h(kw + "|G", 2)
    gstart = h(kw + "|gi", len(GEN_POOL))
    for k in range(n_gen):
        blocks.append("<p>" + GEN_POOL[(gstart + k * 5) % len(GEN_POOL)].format(kw=kw, name=p["name"], series=p["series"]) + "</p>")
    return blocks


def enrich(body, p, kw, typ, ctx):
    """在模板正文后追加：参数摘录 + 轮换的交付/误区/余量条款，保证篇幅与信息密度"""
    s = specmap(p)
    rows = list(s.items())[:9]
    if rows:
        txt = "；".join(f"{k} {v}" for k, v in rows)
        lead = ["为便于核对，把", "选型对比时可直接对照：", "把公开口径集中列一下："][h(kw + "|a", 3)]
        body.append(f"<p>{lead}{p['name']}的常规参数摘录如下：{txt}。以上为标准机型的典型口径，非标电压、频率、容量与接口按项目技术协议约定；同一系列不同容量的具体数值会有差异，选型时以对应容量的参数表为准。</p>")
    body.append(V_DELIVERY[h(kw + "|d", len(V_DELIVERY))])
    body.append(V_MYTH[h(kw + "|m", len(V_MYTH))])
    body.append(V_EXPAND[h(kw + "|e", len(V_EXPAND))])
    body.append(f'<p>延伸阅读：<a href="{ctx["faq_rel"]}">常见问答</a>｜<a href="{ctx["prod_rel"]}">{p["name"]}产品页</a>｜<a href="../../downloads/">产品样册与参数表下载</a>。</p>')
    return body


def tpl_core(kw, p, ctx):
    cap, vo, fo, prec, thd, eff, ovl, comm = para_stats(p)
    opener = [
        f"{kw}在工程语境里指同一类设备：把输入交流电整流成直流，再逆变成设定电压与频率的交流输出，输出频率与电网解耦。行业里也常写作“频率转换电源”“静态变频电源”“电源频率转换装置”，指的都是这个结构。",
        f"询价时先弄清一件事：{kw}不是“换个变压器”能解决的。变压器只能改电压、改不了频率；要改频率必须经过整流—逆变环节，这也是把它叫“变频”的原因。",
    ]
    intro = opener[h(kw, len(opener))]
    body = [
        f"<p>{intro}</p>",
        f"<p>{p['name']}（{p['series']}）属于科嘉电气的八条产品线之一，典型口径为：容量 {cap or '按工况配置'}，输出 {vo or '按需可调'}，频率 {fo or '按需设定'}"
        + (f"，电压精度 {prec}" if prec else "") + (f"，波形失真 {thd}" if thd else "")
        + (f"，整机效率 {eff}" if eff else "") + "。这几项是判断一台设备能不能用的硬指标，比外观和报价更值得先对齐。</p>",
        f"<p>怎么判断自己需要哪一种？先看输入：现场是单相 220V 还是三相 380V，是否有中性线；再看输出：电压是否需要连续可调、频率是固定一档还是需要在区间内扫频。只做固定 50Hz↔60Hz 切换的场合，选转换电源最经济；需要在 45～2000Hz 之间连续调节的场合，要选宽频机型；需要带变压器类负载做感应耐压与局放试验的场合，还要额外关注波形纯净度与局放水平。</p>",
        f"<p>与相近设备的分界可以用三句话概括：与变频器比，{p['name']}输出的是可设定频率、可设定电压的纯净正弦波，面向“供电与测试”，变频器面向“驱动电机调速”；与稳压电源比，它多了一个频率维度，能改频率而不只是稳电压；与变频变压器比，变压器是变比+频率同步转换，电源是整流逆变、频率电压独立可调。</p>",
        f"<p>选型时按这个顺序核算：先列负载清单（功率、启动方式、功率因数），再按同时系数汇总容量，感性负载留 1.5～3 倍启动余量，最后核对输入输出制式与安装条件。容量、电压、频率三项确认后，型号基本就定了；剩下的通讯、防护等级、进出线方式属于配置项，按现场条件勾选即可。</p>",
        f"<p>常见对应场景包括：出口设备按目标国频率做出厂测试、进口设备在国内电网下运行、实验室做频率特性试验、船舶靠港改用岸电、航空地面保障用 400Hz 供电。场景不同，关注点也不同——测试类看波形与精度，生产类看连续运行与过载，船用与户外类看防护与防腐。</p>",
        f"<p>交付时应拿到的东西不止一台柜子：电气原理图、接线图、参数表、保护定值与验收记录，这几样决定了后期维护能不能自己处理。验收建议按额定负载连续运行 30 分钟，记录输入输出电压、电流、频率与温升，与参数表逐项对照。</p>",
        f"<p>关于“{kw}”，最后提醒一句：同一功率段在不同工况下的配置差别可能很大，报价前把负载清单给到厂家，让选型按数据算，比按经验估更省事。</p>",
        f'<p>相关页：<a href="{ctx["prod_rel"]}">{p["name"]}产品页与参数表</a>｜<a href="{ctx["sol_rel"]}">对应解决方案</a>｜<a href="{ctx["faq_rel"]}">选型常见问答</a>。</p>',
    ]
    faq = [
        (f"{kw}和变频器有什么区别？", "变频器用于驱动电机调速，输出频率随负载需求变化，重点在转矩控制；这类电源输出可设定电压与频率的纯净正弦波，重点在供电质量与测试精度，两者用途不同。"),
        (f"{kw}容量怎么选？", "按负载清单汇总后乘同时系数，阻性负载留 1.1 倍余量，电机类感性负载按 1.5～3 倍核算启动冲击，最后用铭牌电流复核一次。"),
        (f"{kw}可以连续运行吗？", "可以，按额定容量以内连续运行设计；实际连续运行的温升与寿命取决于散热条件，柜体进出风口要保持畅通，环境温度高的场合按降额使用。"),
    ]
    return body, faq


def tpl_spec(kw, p, ctx):
    cap, vo, fo, prec, thd, eff, ovl, comm = para_stats(p)
    body = [
        f"<p>{kw}看起来是一个型号问题，实际是三个参数的组合：容量、输出电压范围、输出频率范围。这三个定下来，配置单就只剩接口与安装方式的选择。</p>",
        f"<p>先看容量。{p['name']}的容量口径是 {cap or '按工况配置'}。注意这是视在功率（kVA），不是有功功率（kW）。带阻性负载时两者接近；带电机、变压器这类感性负载时功率因数下降，实际可带有功功率会低于标称值，所以要按铭牌电流复核。冲击性负载（电机直接启动、电容投入）瞬时电流可达额定数倍，需要按过载能力折算：常见指标是 120%～150% 持续 1 分钟、150%～200% 持续 2 秒，超过 200% 立即关断。</p>",
        f"<p>再看电压。{p['name']}的输出电压口径为 {vo or '按需可调'}。判断要点有两个：一是负载的额定电压是否落在可调区间内（比如 380V/440V/480V 三种制式能不能覆盖），二是低压大电流负载下线径与压降是否够。长距离输出时线损会让末端电压偏低，必要时把输出侧线径放大一档，或在技术协议里写清输出端到负载的允许压降。</p>",
        f"<p>第三看频率。口径为 {fo or '按需设定'}。固定 50Hz/60Hz 切换的场合，选带一键切换的机型即可；需要扫频做频率特性试验的场合，要看频率分辨率与频率稳定度"
        + (f"（本机型频率精度 {prec}）" if prec else "") + "。频率变化时输出电压是否同步稳定，是区分“能变频”与“变频可用”的关键。</p>",
        f"<p>指标里最容易被忽略的是波形。{('波形失真 ' + thd) if thd else '波形失真是核心指标'}——THD 高的电源带精密仪器会出现测量偏差，带变压器类负载会增加附加损耗与温升。测试类应用建议把 THD 与电压精度写进技术协议，并约定验收时的测量方法（用哪台仪器、在什么负载点测）。</p>",
        f"<p>效率与能耗是长期成本。{('整机效率 ' + eff) if eff else '整机效率影响长期电费'}，按每天 8 小时、全年 250 天折算，效率差 2～3 个百分点在几年周期内的电费差距是可见的。选型时把效率写进协议，验收时按额定负载点实测一次，比只看样本曲线可靠。</p>",
        f"<p>接口与安装属于配置项：{('通讯 ' + comm) if comm else '需要接入产线系统的场合选配 RS485/LAN 与 Modbus'}；落地式柜体要预留前后检修空间，柜内安装要核算散热风量与进出风路径。防护等级按现场粉尘与湿度确定，户外或潮湿场合不要用普通 IP20 柜体硬扛。</p>",
        f"<p>把参数写成配置单时，建议按这个格式：容量 / 输入制式 / 输出电压范围 / 输出频率范围 / 电压精度 / THD / 过载能力 / 通讯接口 / 安装方式 / 防护等级 / 验收方法。十项齐全，报价与交付口径就不会打架。</p>",
        f'<p>参数对照见<a href="{ctx["prod_rel"]}">{p["name"]}产品页</a>，规格疑问可直接<a href="{ctx["contact_rel"]}">提交询盘</a>，我们会按负载清单复核容量。</p>',
    ]
    faq = [
        (f"{kw}里的容量是 kVA 还是 kW？", "标称容量按 kVA 给，实际可带有功功率取决于负载功率因数。选型时用铭牌电流复核，感性负载按 1.5～3 倍启动余量核算。"),
        ("输出电压可调范围能覆盖 480V 吗？", f"该产品线的输出电压口径为 {vo or '按需可调'}，380V/440V/480V 等制式可覆盖，非标电压在技术协议中约定。"),
        ("参数表和实物不一致怎么办？", "以技术协议与出厂检测记录为准。建议验收时按额定负载实测输入输出电压、电流、频率与温升，逐项对照参数表。"),
    ]
    return body, faq


def tpl_app(kw, p, ctx):
    cap, vo, fo, *_ = para_stats(p)
    pains = ["设备铭牌频率与现场电网不一致", "精密仪器读数随电网波动漂移", "冲击性负载启动时电源保护动作",
             "多制式负载需要共用一条测试线", "靠港船舶靠辅机发电成本高", "试验回路电源波形不纯导致局放偏大"]
    pain = pains[h(kw, len(pains))]
    body = [
        f"<p>{kw}这类需求，现场通常有一个共同特征：{pain}。解决思路不是“加大一台设备”，而是把负载特性、电网条件与电源参数对齐。</p>",
        f"<p>第一步做负载普查。把现场所有要接在这台电源上的设备列出来：额定功率、启动方式（直接启动/星三角/软启/变频）、功率因数、是否同时运行。这一步做完，容量基本就有数了：{p['name']}的可用口径为 {cap or '按工况配置'}，按最大同时运行工况的 1.2～1.5 倍配置，冲击性负载单独核算。</p>",
        f"<p>第二步定制式。{p['name']}的输出为 {vo or '按需可调'}、频率 {fo or '按需设定'}。制式确认要落到数字上：输出电压是 380V 还是 440V/480V，频率是 50Hz、60Hz 还是需要在区间内可调，是否要求三相四线带中性线。制式写错，设备到场也用不起来。</p>",
        f"<p>第三步设计保护与联锁。过流、过压、欠压、超温、短路保护要与现场急停回路联动；带冲击负载的场合，把过载能力与保护延时写进协议，避免正常启动被误判为故障。需要接入产线系统的场合，选配 RS485/LAN 接口按 Modbus 上传数据，便于把电压、电流、频率记录下来做追溯。</p>",
        f"<p>第四步定安装方案。落地式柜体前后留出检修空间，进出风口不能被遮挡；现场粉尘大或湿度高的场合，加装防尘滤网并缩短清灰周期；电缆走向与动力线分开敷设，避免干扰测量回路。移动式需求可选带脚轮或集装箱式结构，但要确认运输与吊装条件。</p>",
        f"<p>第五步写验收方法。建议按三段验收：空载测试（输出电压、频率、波形）、带载测试（额定负载连续运行 30 分钟，记录温升）、保护测试（模拟过流与超温，确认动作正常）。三段都过再签验收单，后期扯皮的概率会小很多。</p>",
        f"<p>这类场景的常见变体：产线只做单一制式的出厂测试，选固定 50Hz/60Hz 切换即可；多国订单混线生产，需要面板快速切换并在程序中记录当前制式；试验站类应用对波形与局放要求更高，要单独核算 THD 与接地方式。</p>",
        f'<p>同类场景的做法可参考<a href="{ctx["sol_rel"]}">解决方案页</a>，机型参数见<a href="{ctx["prod_rel"]}">{p["name"]}</a>。把负载清单发给我们，可按工况出配置单。</p>',
    ]
    faq = [
        (f"{kw}需要多大容量？", "按同时运行的设备清单汇总容量，取最大工况的 1.2～1.5 倍；电机类负载按启动电流单独核算，避免启动瞬间保护动作。"),
        ("现场需要重新布线吗？", "通常只需从配电柜引一路符合容量的进线，输出侧按负载位置布线；长距离输出要核算压降，必要时放大线径。"),
        ("能否接入现有产线系统？", "可选配 RS485/LAN 接口，按 Modbus 协议上传运行数据，接入方式与点表在技术协议中约定。"),
    ]
    return body, faq


def tpl_qa(kw, p, ctx):
    cap, vo, fo, prec, thd, eff, ovl, comm = para_stats(p)
    body = [
        f"<p>直接回答：{kw.replace('？', '')}——判断依据主要看三点：负载类型、输入输出制式、使用强度。下面把判断过程拆开，方便你拿着参数去核对。</p>",
        f"<p>先看负载类型。阻性负载（加热、照明、电阻箱）最好带，容量按 1.1 倍配即可；感性负载（电机、变压器、电抗器）要考虑启动冲击与功率因数，容量按 1.5～3 倍留余量；容性负载与整流性负载（开关电源、变频器输入端）要考虑谐波与涌流，必要时加输入电抗或滤波。</p>",
        f"<p>再看制式。{p['name']}的输出口径为 {vo or '按需可调'}，频率 {fo or '按需设定'}。需要核对的是：负载额定电压是否在可调范围内、是否需要中性线、频率是固定档位还是需要连续可调。很多“买回去不好用”的情况，问题就出在制式没对齐。</p>",
        f"<p>第三看使用强度。每天运行几小时、是否连续满载、环境温度多少，这三项决定要不要降额。"
        + (f"本机型过载能力 {ovl}，" if ovl else "") + "长期满载运行的场合，建议按 1.2 倍容量选型，把温升余量留出来，寿命会更稳。</p>",
        f"<p>关于精度，需要区分“电压精度”和“频率精度”。"
        + (f"电压精度 {prec}，" if prec else "") + (f"波形失真 {thd}。" if thd else "")
        + "测试类应用要把这两项写进技术协议，并约定测量仪器与测试点；生产类应用只要满足负载允许范围即可，不必追求过高指标，否则成本上去了收益有限。</p>",
        f"<p>还有一个常被忽略的点：保护定值的整定。出厂默认值是按常规负载设的，现场如果带冲击负载或长电缆，需要按实际情况调整过流阈值与延时，并把定值记录在随机文件里，后期维护才有依据。</p>",
        f"<p>如果上面的判断做完仍不确定，把负载清单（功率、启动方式、电压、频率、运行时间）发给我们，按数据核算一遍比凭经验估算可靠。</p>",
        f'<p>延伸阅读：<a href="{ctx["prod_rel"]}">{p["name"]}参数与配置</a>｜<a href="{ctx["faq_rel"]}">更多选型问答</a>。</p>',
    ]
    faq = [
        (f"{kw.replace('？', '')}的关键看什么？", "看负载类型、输入输出制式与使用强度三项；三项对齐后再核对精度、保护定值与安装条件。"),
        ("选大了会有什么问题？", "容量过大时小负载运行功率因数偏低、测量精度下降，空载损耗也会增加；按负载核算而不是“越大越保险”。"),
        ("定制机型和标准机型差别在哪？", "标准机型按通用制式与容量段生产，交期短；定制机型按现场电压、频率、接口与结构做非标设计，需提供工况并预留设计确认时间。"),
    ]
    return body, faq


def tpl_price(kw, p, ctx):
    cap, vo, fo, prec, thd, eff, ovl, comm = para_stats(p)
    body = [
        f"<p>{kw}的价格不是一个固定数字，它随四个变量变化：容量、制式复杂度、接口与结构、交付要求。把这四个说清楚，报价才有可比性。</p>",
        f"<p>第一是容量。{p['name']}覆盖 {cap or '多档容量'}，功率器件、铜排、散热与柜体尺寸都随容量上升，是价格的主变量。同一系列里容量翻倍，成本不会等比例翻倍，但一定是主要差异来源。</p>",
        f"<p>第二是制式复杂度。固定 50Hz/60Hz 切换的机型结构最简单；需要在 45～2000Hz 连续可调、或输出电压需要 0～520V 宽范围可调的机型，控制与滤波环节更复杂。带三相四线、带中性线输出、需要特定电压档位的，也属于制式差异。</p>",
        f"<p>第三是接口与结构。{('通讯 ' + comm) if comm else 'RS485/LAN 通讯、Modbus 点表'}、远程急停、并机扩容、防尘防腐结构、移动式或集装箱式柜体，都会体现在报价里。这部分建议按“现在必须”和“以后可能要”分开列，避免一次性把预算做满。</p>",
        f"<p>第四是交付要求。是否需要第三方检测报告、是否要求特定认证、交期是否压缩、是否需要到场调试，这些属于服务与合规成本。出口项目还要考虑目标国的电压制式、认证与文件语言。</p>",
        f"<p>询价时给这几项资料，报价会快很多也不容易返工：负载清单（设备名称、功率、数量、启动方式）、输入制式（单相/三相、电压、频率）、输出要求（电压范围、频率范围、是否需要中性线）、使用场景（室内/户外、连续/间歇）、交付地点与时间、是否需要通讯与并机。</p>",
        f"<p>拿到报价单时建议看四栏：设备本体（型号、容量、电压频率范围）、配套件（进线配电、输出监测、滤波、通讯）、服务（运输、调试、培训）、其他（检测报告、认证、备件）。四栏都写清的报价单，后期加价的概率小；只给一个总价、配置一栏写“标准配置”的，验收时容易扯皮。</p>",
        f"<p>预算安排上，还有一个常被忽视的成本是运行与维护：效率高的机型长期电费更低，备件按一套易损件备货能缩短停机时间。把采购价与五年运行成本一起算，往往比单纯压采购价更划算。</p>",
        f"<p>比价时建议按同一张配置单比，而不是只比总价。常见的坑有两个：一是容量口径不同（kVA 与 kW 混用），二是配置不同（一个含通讯与滤波，一个不含）。把配置单逐项对齐，再比价格，结论才可靠。</p>",
        f'<p>需要核算具体配置与交期，可<a href="{ctx["contact_rel"]}">提交询盘</a>；机型参数先看<a href="{ctx["prod_rel"]}">{p["name"]}</a>。</p>',
    ]
    faq = [
        (f"{kw}大概什么价位？", "价格随容量、制式、接口与交付要求变化，同系列内不同容量差异明显。提供负载清单与输出要求后可出具对应配置的报价。"),
        ("为什么不同厂家报价差很多？", "常见原因是容量口径不同、配置清单不同、是否含通讯与滤波、是否含检测报告与调试服务。按同一配置单逐项比对才能看出真实差异。"),
        ("可以先报一个参考配置吗？", "可以。给出负载功率与输入输出制式后，我们先按常规配置出方案，再根据现场条件调整。"),
    ]
    return body, faq


def tpl_factory(kw, p, ctx):
    cap, vo, fo, prec, thd, eff, *_ = para_stats(p)
    body = [
        f"<p>{kw}这类搜索背后往往是一次供应商筛选。判断一家厂能不能接住你的项目，看四件事：能不能按工况算容量、有没有自己的装配与测试环节、交付文件是否齐全、售后能不能落地。</p>",
        f"<p>第一，选型能力。{p['name']}的容量覆盖 {cap or '多档容量'}，但同一功率段在不同工况下的配置差别很大。有选型能力的厂家会先要你的负载清单，再出配置单；只会问“要多大功率”的，多半是拿标准柜改。判断方法很简单：让对方解释为什么选这个容量，理由是否落在启动电流、同时系数、降额条件上。</p>",
        f"<p>第二，制造与测试环节。交流电源的关键工序是功率单元装配、整机总装、上电调试与带载老化。厂内能完成这些环节，交期与一致性才可控。可以要求看车间照片、看测试记录模板，或直接约到厂考察带载演示。</p>",
        f"<p>第三，交付文件。一台设备交付时应包含：使用说明书、电气原理图、接线图、参数表、保护定值记录、合格证与备件清单。文件齐不齐，直接决定后期维护能不能自己做。只给一本薄说明书的供应商，出了问题只能等厂家。</p>",
        f"<p>第四，售后是否落地。远程能判断的先远程（看告警记录、查主回路与控制回路），需要到场的按合同响应时间安排。备件供应也要问清楚：功率模块、控制板、风扇这些易损件能不能单独订购、周期多久。</p>",
        f"<p>关于资质，建议按项目索取而不是只看宣传页：营业执照、产品执行标准（变压器类常见 GB 1094 / IEC 60076，电源类按技术协议约定的企业标准与行业标准）、出厂检测报告。涉及投标或出口的项目，把所需文件清单提前给对方，避免临到投标缺件。</p>",
        f"<p>样机与首台确认。批量采购前建议先做一台首件：按最终技术条件生产并做带载测试，客户到场或视频见证关键测试项（输出电压、频率、波形、保护动作）。首件通过后再批量排产，能显著降低批量返工风险，这也是判断供应商工程能力最直接的方式。</p>",
        f"<p>最后一条是沟通效率。能在技术协议阶段把电压精度、频率精度、THD、过载能力、验收方法写清楚的厂家，通常交付也更规范；反过来，技术协议含糊、只承诺“没问题”的，风险往往留到现场。</p>",
        f'<p>科嘉电气的产品线与交付文件见<a href="{ctx["prod_rel"]}">{p["name"]}</a>与<a href="{ctx["about_rel"]}">关于我们</a>；需要供应商资料或到厂考察，可<a href="{ctx["contact_rel"]}">联系我们</a>。</p>',
    ]
    faq = [
        (f"怎么判断{kw.replace('厂家', '厂家')}是否靠谱？", "看四点：能否按负载清单核算容量、厂内是否完成装配与带载测试、随机技术文件是否齐全、售后与备件是否有明确安排。"),
        ("能提供产品或检测资料吗？", "可提供营业执照、产品执行标准说明、出厂检测记录与随机技术文件；投标或出口项目所需的特定文件请提前告知清单。"),
        ("可以到厂考察吗？", "可以，建议提前提供被试设备参数，便于准备负载做带载演示。"),
    ]
    return body, faq


def tpl_region(kw, p, ctx):
    cap, vo, fo, *_ = para_stats(p)
    body = [
        f"<p>{kw}，实际关心的是三件事：设备从哪里发、多久到、出了问题谁来。把这三点说清楚，本地采购与非本地采购的差别就清楚了。</p>",
        f"<p>发货与交期。{p['name']}属于定制属性较强的设备，标准配置与按工况定制的交期不同。下单前建议确认：排产时间、关键节点（图纸确认、装配完成、出厂测试）的反馈方式、包装与运输方式（木箱/托盘、是否需要吊装）。大容量柜体要考虑运输限高与卸货条件，这些在合同里写清楚比到场再协调省事。</p>",
        f"<p>安装与调试。落地式柜体到位后需要核对进出线方向、相序、接地与通风条件；带通讯的项目还要核对点表与地址。远程能指导的先远程，必须到场的按合同约定安排。无论本地还是外地，建议都把“到场条件”写成清单：电源容量、卸货通道、柜体就位位置、调试时段的负载条件。</p>",
        f"<p>售后响应。判断标准不是“承诺多快”，而是“有没有可执行的路径”：报修后先做什么（远程判断还是直接派工）、备件从哪里发、质保范围怎么界定。把这些写进合同附件，比口头承诺可靠。</p>",
        f"<p>关于地域，还有一点常被忽略：电压制式与电网条件的地区差异。不同地区电网电压偏差、谐波水平不同，同一台设备在不同现场的表现会有差别。选型时把现场实测的电压范围告诉厂家，让输入范围留出余量，比按标称 380V 设计更稳。</p>",
        f'<p>科嘉电气位于山东济南章丘，产品覆盖 {cap or "多档容量"}，可向全国发货并提供安装调试指导。机型参数见<a href="{ctx["prod_rel"]}">{p["name"]}</a>，交付与售后安排见<a href="{ctx["service_rel"]}">服务支持</a>。</p>',
    ]
    faq = [
        ("外地采购和本地采购差别大吗？", "差别主要在交期、到场调试与备件响应。把交期节点、到场条件与售后路径写进合同，外地采购同样可控。"),
        ("设备到现场需要做什么准备？", "确认卸货通道与就位位置、核对进线容量与相序、预留检修与通风空间，并安排调试时段的负载条件。"),
        ("备件多久能到？", "常用备件（功率模块、控制板、风扇）可按项目备货，周期在合同中约定；建议关键设备按一套易损件备货。"),
    ]
    return body, faq


def tpl_compare(kw, p, ctx):
    cap, vo, fo, prec, thd, eff, ovl, comm = para_stats(p)
    body = [
        f"<p>{kw}，本质是在两种技术路线之间选：机械式（旋转变频机组）与电力电子式（静态变频电源）。下面按效率、精度、占地、维护四个维度拆开比较，最后给出选择建议。</p>",
        f"<p>效率与能耗。机械机组由电动机拖动发电机，空载与轻载时损耗明显；电力电子式在部分负载下效率仍能保持较高水平"
        + (f"（{p['name']}整机效率 {eff}）" if eff else "") + "。长期运行的场合，效率差在电费上的累积是可观的，按每天运行时长折算一遍就能看出差距。</p>",
        f"<p>精度与波形。机械机组的输出频率取决于转速，随负载变化会有漂移，波形受发电机结构影响；静态变频电源通过整流—逆变实现，频率分辨率可达 0.1Hz 级"
        + (f"，电压精度 {prec}" if prec else "") + (f"，THD {thd}" if thd else "") + "。测试类、精密仪器供电类应用，这一点往往是决定性因素。</p>",
        f"<p>占地与安装。机械机组需要单独基础、联轴器防护与隔音处理，占地面的大；静态变频电源是柜式一体机，落地就位后接进出线即可，搬迁也方便。产线改造空间紧张的场合，柜式结构优势明显。</p>",
        f"<p>维护与可靠性。机械机组有旋转部件，轴承、联轴器、励磁系统都需要定期维护；静态变频电源没有旋转部件，日常维护主要是清灰、查紧固与通风。但要注意：电力电子器件的寿命与散热强相关，柜内温度控制不好同样会出问题，所以“免维护”不等于“不维护”。</p>",
        f"<p>选择建议可以按三条走：需要在宽范围内连续调频、对波形与精度有要求的，选静态变频电源；只需要固定 50Hz/60Hz 切换、预算紧且负载单一的，可以考虑变频变压器配合；已有机械机组但只在个别工位需要精确频率的，可先做单台电源改造试点，再逐步替换。</p>",
        f"<p>还有两个常被问到的对比：与变频器比，静态变频电源面向供电与测试，输出可设定电压与频率的纯净正弦波，不做电机转矩控制；与稳压电源比，它多了频率维度。把这三者的边界弄清楚，选型时就不会被“都能变频”这类说法带偏。</p>",
        f'<p>具体参数与配置见<a href="{ctx["prod_rel"]}">{p["name"]}</a>；需要按工况做方案对比，可<a href="{ctx["contact_rel"]}">提交询盘</a>。</p>',
    ]
    faq = [
        (f"{kw.split('：')[0]}哪个更好？", "看需求：宽范围调频与精度要求高选静态变频电源；只做固定制式切换且负载单一，可考虑变频变压器；已有机械机组的可先做单台试点。"),
        ("静态变频电源寿命多长？", "寿命主要取决于功率器件与散热条件。柜内温度控制良好、按额定容量以内运行、定期清灰维护的场合，可长期使用；具体更换周期按实际运行记录评估。"),
        ("改造需要停机多久？", "取决于是否需要重新布线。仅替换电源、进线容量与位置不变的场合，通常可在计划停機窗口内完成；涉及配电改造的需单独排期。"),
    ]
    return body, faq


def tpl_trouble(kw, p, ctx):
    cap, vo, fo, *_ = para_stats(p)
    body = [
        f"<p>{kw}，排查顺序比经验重要。建议按“先看现象、再查负载、后查电源、最后查接线”的顺序走，避免一上来就拆模块。</p>",
        f"<p>第一步记录现象。故障发生时的输入电压、输出电流、负载状态、报警代码、环境温度，这五项先记下来。很多“偶发故障”在有了这五项记录之后就能定位，因为现象本身就是线索。</p>",
        f"<p>第二步查负载。{p['name']}的容量口径为 {cap or '按工况配置'}，如果负载接近或超过额定值，或者带的是冲击性负载（电机直接启动、电容投入），保护动作属于正常反应而不是故障。判断方法：空载运行是否正常？带小负载是否正常？逐步加载到多少开始出问题？</p>",
        f"<p>第三步查电源本体。看显示与告警记录，确认是过流、过压、欠压、超温还是内部故障；听风机是否正常运转、闻是否有异味；摸柜体进出风口的温差，判断散热是否正常。超温类故障多数与滤网堵塞、风机失效或环境温度过高有关。</p>",
        f"<p>第四步查接线与接地。输出线过长、线径偏小会带来压降，表现为末端电压偏低；端子松动会引起发热与测量偏差；接地不良则会造成干扰与误动作。建议运行半年左右检查一次端子紧固情况，把检查写进点检表。</p>",
        f"<p>第五步才是参数与器件。保护定值是否被改过、设定是否与负载匹配、功率模块与控制板是否有明显损坏。更换器件前先确认根因，否则换了还会坏——这一点在现场很常见。</p>",
        f"<p>日常维护按这几项做就够用：每周看一次进出风口与滤网，每月记录一次输入输出电压电流与柜内温度，每半年检查端子紧固与绝缘，每年做一次带载测试并记录。把记录留下来，故障复现时就有了对照基线。</p>",
        f'<p>需要技术支持可<a href="{ctx["service_rel"]}">联系服务支持</a>，备件与维修安排见<a href="{ctx["contact_rel"]}">联系方式</a>；机型参数见<a href="{ctx["prod_rel"]}">{p["name"]}</a>。</p>',
    ]
    faq = [
        ("设备报警后能直接复位重启吗？", "不建议反复复位。先记录报警代码与当时的电压电流负载状态，确认不是过载或超温导致，再按说明书排查。"),
        ("超温报警最常见的原因是什么？", "滤网堵塞、风机失效、进出风口被遮挡或环境温度过高，按这四项顺序检查即可覆盖多数情况。"),
        ("多久需要做一次带载测试？", "建议每年一次，按额定负载运行并记录电压、电流、频率与温升，作为设备状态基线。"),
    ]
    return body, faq


def tpl_custom(kw, p, ctx):
    cap, vo, fo, prec, thd, comm, *_ = (para_stats(p) + ("",) * 3)[:8]
    body = [
        f"<p>{kw}，关键不是“能不能做”，而是把需求描述成可执行的技术条件。下面按需求、设计、周期、验收四段说明，照着写能省掉反复沟通。</p>",
        f"<p>需求描述。至少要写清六项：容量（kVA）、输入制式（单相/三相、电压、频率）、输出要求（电压范围、频率范围、是否需要中性线）、负载类型与启动方式、安装与防护要求（室内/户外、柜式/移动式、防护等级）、接口与联锁（通讯协议、急停、并机）。六项齐全，技术部就能出方案。</p>",
        f"<p>设计确认。{p['name']}的标准口径为容量 {cap or '多档'}、输出 {vo or '按需可调'}、频率 {fo or '按需设定'}，超出这个口径的部分属于非标设计。非标点通常在：特殊电压档位、超宽频率范围、特殊柜体尺寸或进出线方向、特殊通讯点表、并机扩容。每一项都要在图纸上确认，避免到货才发现方向不对。</p>",
        f"<p>周期与节点。定制机型的周期由设计确认、器件采购、装配、测试四段构成，其中长周期器件是关键路径。建议在合同里约定三个节点：图纸确认时间、装配完成时间、出厂测试时间，并约定变更时的重新排期规则。</p>",
        f"<p>验收条件。非标项目尤其要把验收方法写清楚：在什么负载下测、测哪些参数（电压、电流、频率、THD、温升）、用什么仪器、判定标准是多少。"
        + (f"例如电压精度 {prec}、THD {thd}，" if prec or thd else "") + "这些指标必须在协议里可量测，否则“符合要求”会变成各说各话。</p>",
        f"<p>关于风险，说两句实话：一是非标不等于无限定制，超出安全与工艺边界的指标我们不会承诺；二是定制机型的交期比标准机型长，压缩交期会牺牲确认环节，反而更容易返工。把需求想清楚再下单，是双方都省成本的做法。</p>",
        f'<p>已有明确工况的，可直接<a href="{ctx["contact_rel"]}">提交询盘</a>并附负载清单；标准口径先参考<a href="{ctx["prod_rel"]}">{p["name"]}</a>。</p>',
    ]
    faq = [
        ("定制机型交期多久？", "由设计确认、器件采购、装配与测试四段决定，具体以合同约定为准；长周期器件是关键路径，建议尽早确认图纸。"),
        ("定制需要提供哪些资料？", "容量、输入制式、输出要求、负载类型与启动方式、安装与防护要求、接口与联锁需求，六项齐全即可出方案。"),
        ("定制机型能保证和标准机型一样的指标吗？", "在协议约定的范围内可以，电压精度、THD、过载能力等指标需逐项写入技术协议并约定验收方法。"),
    ]
    return body, faq


def tpl_cert(kw, p, ctx):
    cap, vo, fo, prec, thd, *_ = para_stats(p)
    body = [
        f"<p>{kw}，标准与文件是两件事：标准规定“要做到什么”，文件证明“做到了”。采购与投标时经常需要把两者都拿出来。</p>",
        f"<p>先说标准。变压器类产品常见执行 GB 1094 系列与 IEC 60076 系列；电源类产品在国内多按技术协议约定的企业标准与相关行业标准执行，测试项目通常包括绝缘电阻、工频耐压、空载与负载特性、保护功能验证。具体到某个项目适用哪套标准，取决于负载类型、使用场所与合同约定，建议在技术协议里写明引用标准与版本。</p>",
        f"<p>再说文件。出厂随设备交付的通常是：使用说明书、电气原理图、接线图、参数表、保护定值记录、出厂检测记录与合格证。投标或出口项目还会要求：营业执照、执行标准说明、第三方检测报告、CE 或其他认证文件。这些文件不是每台设备都齐备，需要按项目提前索取并预留准备时间。</p>",
        f"<p>验收时的验证方法建议写进协议：在额定负载下测输出电压、电流、频率"
        + (f"，核对电压精度 {prec}" if prec else "") + (f"与 THD {thd}" if thd else "") + "，连续运行 30 分钟记录温升，模拟过流与超温确认保护动作。可量测的条款才是可执行的条款。</p>",
        f"<p>出口项目还要多考虑一层：目标国的电压与频率制式、插头与接线方式、认证要求、说明书语言。这些在报价阶段就要确认，否则设备做出来不符合当地要求，返工成本很高。</p>",
        f'<p>需要标准说明或检测文件清单，可<a href="{ctx["contact_rel"]}">联系我们</a>按项目准备；设备参数见<a href="{ctx["prod_rel"]}">{p["name"]}</a>。</p>',
    ]
    faq = [
        ("产品执行什么标准？", "变压器类常见执行 GB 1094 与 IEC 60076 系列；电源类按技术协议约定的企业标准与行业标准执行，具体版本在协议中写明。"),
        ("能提供第三方检测报告吗？", "按项目需求提供，需提前告知检测项目与出证机构要求，预留检测与出证时间。"),
        ("出口需要哪些认证？", "取决于目标国与客户要求，常见为 CE 等；请在报价阶段说明目的地与认证要求，以便同步准备技术文件。"),
    ]
    return body, faq


def tpl_solution(kw, p, ctx):
    cap, vo, fo, prec, thd, *_ = para_stats(p)
    body = [
        f"<p>{kw}，方案的价值在于把“设备”变成“能验收的系统”。下面按系统构成、配置清单、实施步骤与验收四段给出可落地的框架。</p>",
        f"<p>系统构成。典型配置包括：电源主机（{p['name']}，容量 {cap or '按工况'}）、进线配电与保护、输出配电与监测、接地与屏蔽、控制与通讯。规模较大的项目还会包含并机扩容、远程监控与备用回路。每一段都要有图纸，不能只靠口头约定。</p>",
        f"<p>配置清单。建议按“必须/可选”两栏列：必须项是满足负载与验收的最小集合；可选项是提升可用性的部分（并机、监控、备件）。清单里逐项注明型号、数量、关键参数与责任方，避免出现“以为包含”的争议。</p>",
        f"<p>实施步骤。第一阶段现场勘察：确认进线容量、配电位置、就位通道、通风与接地条件；第二阶段图纸确认：一次系统图、二次接线图、通讯点表；第三阶段设备到场与就位；第四阶段接线与上电调试；第五阶段带载测试与验收。每阶段留一份确认记录，责任清晰。</p>",
        f"<p>验收方法。建议分三段：空载（输出电压、频率、波形）、带载（额定负载连续 30 分钟，记录温升与效率）、保护（模拟过流、超温、缺相，确认动作与报警）。"
        + (f"精度类指标（电压精度 {prec}、THD {thd}）" if prec or thd else "精度类指标") + "要在协议里写明测量仪器与测试点，否则验收时容易出现口径分歧。</p>",
        f"<p>运维与备件。交付时同步移交：原理图、接线图、参数表、保护定值、验收记录与备件清单。建议按关键设备数量备一套易损件（功率模块、控制板、风扇），把更换周期写进点检表。</p>",
        f'<p>同类项目的做法见<a href="{ctx["sol_rel"]}">解决方案</a>；需要按现场条件出配置清单，<a href="{ctx["contact_rel"]}">提交询盘</a>并附负载清单。</p>',
    ]
    faq = [
        ("方案包含哪些设备？", "通常包含电源主机、进线配电与保护、输出配电与监测、接地与通讯；大规模项目可含并机与远程监控，具体按配置清单确认。"),
        ("实施周期多久？", "取决于勘察、图纸确认、设备交期与现场施工条件，按阶段节点排期，图纸确认是关键前置。"),
        ("验收按什么标准？", "按技术协议约定的负载点、测量项目与判定标准执行，建议分空载、带载、保护三段验收并留记录。"),
    ]
    return body, faq


def tpl_export(kw, p, ctx):
    cap, vo, fo, prec, thd, *_ = para_stats(p)
    body = [
        f"<p>{kw}，要走通三件事：制式对齐、文件齐备、物流与售后可落地。缺一项都会在客户现场变成麻烦。</p>",
        f"<p>制式对齐是第一位的。目标国的电网电压与频率、插头与接线方式、是否需要中性线，都要在报价前确认。{p['name']}的输出口径为 {vo or '按需可调'}、频率 {fo or '按需设定'}，可以按目标制式配置，但必须在技术协议里写清具体数值，不能只写“符合当地标准”。</p>",
        f"<p>文件齐备是第二位的。出口项目常见文件清单：英文说明书、英文接线图与参数表、合格证、装箱单、原产地证（按客户要求）、认证文件（如 CE）。这些文件的准备需要时间，尤其是认证，建议在排产前就启动。</p>",
        f"<p>物流与包装。柜式设备按木箱或免熏蒸托盘包装，标注吊点与重心；海运要考虑防潮，内陆运输要考虑限高与卸货条件。包装方式与标识要求（唛头、目的地语言）在合同中约定。</p>",
        f"<p>售后可落地。海外项目的售后通常以“远程+备件”为主：远程指导调试与排查，备件按项目备货。建议在合同里约定：调试支持方式（视频/远程协助）、备件清单与发运方式、响应时间口径。把这些写清楚，比承诺“全球服务”更实际。</p>",
        f"<p>还有一点是电压制式的细节：部分国家是 60Hz 电网，设备出厂测试与现场使用可能涉及 50Hz/60Hz 两种制式，测试方案要一并考虑。"
        + (f"本系列频率口径为 {fo}，" if fo else "") + "可在协议中约定出厂测试的制式与负载点。</p>",
        f'<p>英文站产品页见<a href="/en/products/{p["slug"]}/">{p["en"]}</a>；出口项目询价可<a href="{ctx["contact_rel"]}">联系我们</a>。</p>',
    ]
    faq = [
        ("出口设备按什么制式做？", "按目标国电网制式配置，具体电压、频率与接线方式在技术协议中写明，出厂测试按约定制式执行。"),
        ("能提供英文资料吗？", "可提供英文说明书、接线图与参数表；认证文件按项目要求准备，需预留时间。"),
        ("海外售后怎么安排？", "以远程指导与备件供应为主，调试支持方式、备件清单与响应时间在合同中约定。"),
    ]
    return body, faq


TPL = {
    "核心词": tpl_core,
    "规格参数长尾": tpl_spec,
    "应用场景长尾": tpl_app,
    "疑问解答长尾": tpl_qa,
    "价格询价长尾": tpl_price,
    "厂家供应商长尾": tpl_factory,
    "地域长尾": tpl_region,
    "对比辨析长尾": tpl_compare,
    "故障维护长尾": tpl_trouble,
    "定制属性长尾": tpl_custom,
    "标准认证长尾": tpl_cert,
    "行业方案词": tpl_solution,
    "出口外贸词": tpl_export,
}


TITLE_VAR = {
    "核心词": ["{k}：是什么、怎么选、和相近设备的区别", "{k}怎么理解？结构、参数与适用边界", "{k}选型笔记：原理、容量与替代方案"],
    "规格参数长尾": ["{k}参数怎么定？容量、电压、频率三项核算", "{k}：参数口径、电流核算与接线配置", "{k}选多大？按关键词做一次纸面校核"],
    "应用场景长尾": ["{k}怎么配？现场配置与验收清单", "{k}：负载怎么算、线怎么走、怎么验收", "{k}落地经验：容量、接线与运行维护"],
    "疑问解答长尾": ["{k}？先看这三个判断依据", "{k}，工程师一般这么回答", "{k}：判断方法、常见误区与验证手段"],
    "价格询价长尾": ["{k}？价格构成与询价资料清单", "{k}报价为什么差这么多：四项配置说清楚", "{k}：预算怎么估、询价带什么、合同写什么"],
    "厂家供应商长尾": ["{k}：判断制造能力与交付能力的4个要点", "{k}怎么挑厂家？看场地、看测试、看文件", "{k}：工厂能力、定制范围与售后安排"],
    "地域长尾": ["{k}：交期、安装与售后怎么安排", "{k}本地项目：运输、进场与调试节奏", "{k}就近供货：交付周期与响应方式"],
    "对比辨析长尾": ["{k}：差别、适用场景与选择建议", "{k}到底差在哪：一张对比看清边界", "{k}：替代关系与替换时要注意的事"],
    "故障维护长尾": ["{k}：原因排查顺序与处理办法", "{k}怎么查？按这四步走", "{k}：常见成因、处理方法与预防措施"],
    "定制属性长尾": ["{k}：需求怎么提、周期与验收怎么定", "{k}定制流程：图纸确认到出厂测试", "{k}非标配置：哪些能改、哪些要重算"],
    "标准认证长尾": ["{k}：涉及的标准、文件与验证方法", "{k}要过哪些标准：产品标准与试验标准", "{k}：认证路径、文件清单与常见不符合项"],
    "行业方案词": ["{k}：方案构成、配置清单与验收", "{k}方案怎么搭：容量、配置与实施步骤", "{k}：从负载清单到验收的完整做法"],
    "出口外贸词": ["{k}：制式对齐、文件与售后准备", "{k}出口注意：制式、包装与清关文件", "{k}：海外项目的电压频率与文件准备"],
}


def make_title(kw, typ):
    k = kw.replace("？", "").replace("?", "")
    pool = TITLE_VAR.get(typ, ["{k}"])
    return pool[h(kw + "|t", len(pool))].format(k=k)


def sol_for(p):
    m = {"50-60hz-converter": "50-to-60hz", "frequency-transformer": "50-to-60hz",
         "variable-frequency-power": "50-to-60hz", "frequency-voltage-stabilizer": "50-to-60hz",
         "shore-power": "shore-power-retrofit", "pd-free-test-power": "transformer-test",
         "adjustable-freq-voltage": "transformer-test", "400hz-medium-frequency": "aviation-400hz"}
    return f"{m.get(p['slug'], '50-to-60hz')}/"


def build_article(item):
    kw, typ = item["kw"], item["type"]
    line = item["line"]
    p = PROD_BY_NAME.get(line) or PROD_BY_SLUG.get("variable-frequency-power")
    ctx = {
        "kw": kw, "name": p["name"], "series": p["series"], "short": LINES_SHORT.get(line, p["name"]),
        "prod_rel": f"/products/{p['slug']}/",
        "sol_rel": f"/solutions/{sol_for(p)}",
        "faq_rel": "/news/faq/", "contact_rel": "/contact/", "service_rel": "/contact/service/",
        "about_rel": "/about/", "region": "本地", "apps": "、".join(p.get("apps", [])[:4]) or "工业供电与试验场合",
    }
    cap, vo, fo, prec, thd, eff, ovl, comm = para_stats(p)
    ctx.update({"cap": cap or "按工况配置", "vo": vo or "按需可调", "fo": fo or "按需设定",
                "prec": prec or "±1%", "thd": thd or "THD≤2%", "eff": eff or "≥90%",
                "ovl": ovl or "120%/1min", "comm": comm or "RS485",
                "cool": pick(specmap(p), "冷却方式", default="风扇强制风冷")})
    kva, volt, hz = kw_numbers(kw)
    body, faq = L.compose(kw, typ, p, {"kva": kva, "volt": volt, "hz": hz}, ctx)
    text = re.sub(r"<[^>]+>", "", "".join(body))
    excerpt = re.sub(r"\s+", " ", text)[:118].strip()
    slug = f"{p['slug'] if line != '通用/品牌' else 'general'}-{TYPE_SLUG[typ]}-{item['id'][2:].lower()}"
    return {
        "kw_id": item["id"], "kw": kw, "line": line, "type": typ, "pri": item["pri"],
        "target": item["page"], "cat": CAT[typ], "slug": slug,
        "title": make_title(kw, typ), "excerpt": excerpt,
        "date": item.get("date") or date.today().isoformat(), "body": body, "faq": faq,
        "chars": len(re.sub(r"\s+", "", text)),
    }


# ---------------------------------------------------------------- 英文模板
EN_LINE = {
    "50Hz/60Hz转换电源": "variable-frequency-power", "变频变压器": "frequency-transformer",
    "变频电源": "variable-frequency-power", "交流稳频稳压电源": "frequency-voltage-stabilizer",
    "岸电变频电源": "shore-power", "无局放试验变频电源": "pd-free-test-power",
    "交流调频调压电源": "adjustable-freq-voltage", "400Hz中频电源": "400hz-medium-frequency",
    "通用/品牌": "variable-frequency-power",
}


EN_SIZING = [
    "<p>Sizing comes first. Add up every load that will run at the same time, apply a simultaneity factor, and then add margin for starting current. Resistive loads need about 10% headroom; motors, transformers and other inductive loads usually need 1.5 to 3 times their rated power for starting. If the load list is unclear, the safest approach is to send the nameplate data and let the factory calculate.</p>",
    "<p>Sizing starts from the load list. Write down every consumer that runs at the same time, its rated power, starting method and duty cycle. Multiply by a simultaneity factor, then add starting margin: about 10% for resistive loads and 1.5 to 3 times rated power for motors, transformers and other inductive loads. Check the result against the rated output current of the model, not only its kVA.</p>",
    "<p>The most common sizing mistake is to add nameplate kW and stop there. Convert to kVA with the power factor, then look at starting current: a direct-on-line motor may draw six times its rated current for a fraction of a second, and the supply must ride through it without tripping. If the load list is incomplete, send what you have and the factory will size the unit with a safety margin.</p>",
]
EN_IFACE = [
    "<p>Next, define the electrical interface. Confirm whether the site supply is single phase 220V or three phase 380V, whether a neutral is required, and what output voltage and frequency the load expects. For export projects, the destination grid standard matters: 60Hz countries, 400V/440V/480V distribution, and local plug or terminal conventions all affect the configuration.</p>",
    "<p>Define the electrical interface before looking at prices. Is the site supply single phase 220V or three phase 380V/400V, is a neutral available, and what voltage and frequency does the load need? For export projects also state the destination country: 60Hz grids, 440V or 480V distribution, and local terminal conventions all change the transformer and output settings.</p>",
    "<p>The interface list has four lines: input (voltage, phase, frequency, breaker size), output (voltage range, frequency range, phase), load (type, starting method, simultaneity), and environment (indoor or outdoor, ambient temperature, altitude). Fill these four lines and the configuration is almost determined; leave them vague and every quotation becomes a guess.</p>",
]
EN_PROT = [
    "<p>Protection and communication are configuration items rather than afterthoughts. Over-current, over-voltage, under-voltage, over-temperature and short-circuit protection should be coordinated with the site emergency stop circuit. Where the unit must report to a PLC or SCADA system, RS485 or LAN with Modbus is available and the point list is agreed in the technical annex.</p>",
    "<p>Protection settings should be agreed in writing: over-current, over-voltage, under-voltage, over-temperature and short-circuit limits, plus how the unit interlocks with the site emergency stop. Where the unit talks to a PLC or SCADA system, specify the protocol (Modbus RTU over RS485 or Modbus TCP over LAN) and exchange the point list before production, not after delivery.</p>",
]
EN_DELIV = [
    "<p>On delivery you should receive more than a cabinet: the user manual, electrical schematic, wiring diagram, parameter table, protection settings record and factory test record. These documents make on-site maintenance possible without waiting for a service visit. We recommend a three-stage acceptance test: no-load (voltage, frequency, waveform), on-load (rated load for 30 minutes with temperature rise recorded), and protection (simulated over-current and over-temperature).</p>",
    "<p>Delivery includes documentation: user manual, electrical schematic, terminal wiring diagram, parameter table, protection setting record and factory test report. Plan a three-step acceptance: no-load check of voltage, frequency and waveform; a 30-minute rated-load run with temperature rise recorded; and a protection test by simulating over-current and over-temperature. Signing off after these three steps avoids most disputes later.</p>",
]
EN_CTA = [
    "<p>If you are still comparing options, send us the load list (power, starting method, voltage, frequency, duty cycle) plus the destination country. We will come back with a sized configuration and a quotation instead of a generic price list.</p>",
    "<p>Still comparing suppliers? Send the load list, the destination country and the required delivery date. You will receive a sized configuration, a quotation and a list of documents supplied with the unit - not a generic price sheet.</p>",
]
EN_LINE_BLOCKS = [
    "<p>Typical applications for the {en} include {apps}. In each case the grid cannot provide what the load needs - either the frequency standard differs, or voltage and harmonics are outside the load's tolerance - and a controllable AC source closes that gap.</p>",
    "<p>Overload capability is rated at {ovl}. Motors and transformers draw several times rated current at start, and constant-power loads draw more current at low voltage, so size for the worst case rather than the steady state.</p>",
    "<p>Waveform quality matters for test work: {thd}, efficiency {eff}. For laboratory and test loads THD directly affects measurement accuracy; for continuous duty, every percentage point of efficiency shows up in the annual electricity bill.</p>",
    "<p>Cooling is forced air. Leave at least 300 mm clearance at the air inlet and outlet, avoid recirculation of hot air, and plan spacing between cabinets when several units are installed side by side.</p>",
]
EN_GEN = [
    "Before ordering, ask for the datasheet of the exact capacity you need: ratings differ across a series, and values quoted for the smallest model do not carry over to the largest.",
    "For large cabinets, agree packing (export plywood case, bottom skid), lifting points, and who handles unloading and positioning. Split shipments need a clear plan for on-site assembly and re-connection.",
    "Allow time for operator training at commissioning: start-up checks, normal start and stop, alarm reset, parameter access levels and daily inspection points. A quick guide fixed inside the cabinet door prevents most misuse.",
    "Keep one set of key spare parts on site - fan, fuses, filter screens, control board. Lead times for overseas shipments are long, and a fan failure in summer is the most common cause of derating or shutdown.",
    "A monthly inspection sheet is enough for most sites: running current and voltage, cabinet temperature, fan operation, filter condition, terminal temperature by infrared, and the alarm log. Early detection of a blocked filter or a loose terminal avoids most failures.",
    "For EMC, run output cables to sensitive loads in shielded cable or metal tray, separated from signal wiring. Where the supply side has rectifiers or VFDs, check harmonics and surge conditions; input reactors or filters can be added when required.",
    "State the environment: dust, humidity, salt air, altitude and ambient temperature all affect the configuration. Coastal or humid sites may need anti-condensation heaters; dusty sites need filters and a cleaning schedule.",
    "If capacity may grow later, plan for paralleling at the ordering stage: parallel interface, load sharing mode (master-slave or equal sharing), matched output cable lengths and coordinated protection settings.",
    "For export projects confirm the destination grid and the documents required: CE or other declarations where applicable, test reports, packing list and commercial invoice details. These should be listed in the contract, not discovered at shipment.",
    "Agree warranty terms in the contract: duration and start date (shipment or acceptance), response time, what is covered and what is not, and whether on-site service is included. Clear terms protect both sides.",
]


def en_calc_block(p, kw):
    kva, volt, hz = kw_numbers(kw)
    if not (kva and volt):
        return None
    three = volt >= 300
    i = kva * 1000 / (1.732 * volt) if three else kva * 1000 / volt
    brk = next((b for b in (16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000) if b >= i * 1.25), int(i * 1.3))
    mm = next((m for lim, m in ((20, 4), (32, 6), (50, 10), (80, 16), (110, 25), (145, 35), (200, 70), (250, 95), (310, 120), (400, 150), (500, 185), (630, 240)) if i <= lim), 300)
    t = (f"<p>A quick check on the figures in the keyword: {kva:g} kVA at {volt:g} V gives a rated output current of about {i:.0f} A "
         f"({'three phase: I = S / (1.732 x U)' if three else 'single phase: I = S / U'}). With 25% margin the input breaker should be at least {brk} A, "
         f"and the copper cable can start from {mm} mm2, checked against route length and allowed voltage drop. This is a paper check only; starting current, simultaneity and cabinet temperature still apply.</p>")
    if hz and hz >= 400:
        t = t[:-4] + f" At {hz:g} Hz the output is in the medium-frequency range, where skin effect and cable inductance matter, so long output runs need a separate check.</p>"
    return t


def en_article(item):
    kw, typ, line = item["kw"], item["type"], item["line"]
    slug = EN_LINE.get(line, "variable-frequency-power")
    p = PROD_BY_SLUG[slug]
    page = item["page"]
    cat = {"核心词": "Terminology", "规格参数长尾": "Specification", "应用场景长尾": "Application",
           "疑问解答长尾": "Selection FAQ", "价格询价长尾": "Pricing", "厂家供应商长尾": "Supplier",
           "对比辨析长尾": "Comparison", "定制属性长尾": "Customization", "行业方案词": "Solution",
           "出口外贸词": "Export", "标准认证长尾": "Standards", "地域长尾": "Supplier",
           "故障维护长尾": "Maintenance", "品牌词": None}.get(typ, "Guide")
    if cat is None:
        return None
    spec = dict(D.SPECS.get(p["slug"], []))
    cap = spec.get("容量范围", "5kVA to 2000kVA")
    vo = spec.get("输出电压", "0-520V adjustable")
    fo = spec.get("输出频率", "45-65Hz adjustable")
    thd = spec.get("波形失真", "THD <= 2%")
    eff = spec.get("整机效率", ">=90%")
    ovl = spec.get("过载能力", "120-150% for 1 min")
    apps = ", ".join(p.get("en_apps", []) or p.get("apps", [])[:4]) or "industrial power supply and test benches"
    body = [
        f"<p>{kw} is one of the questions we receive most often from overseas buyers. This page explains what the equipment does, how to size it, and which data you should send before asking for a quotation.</p>",
        f"<p>The product line involved is the {p['en']} ({p['series']}). Typical ratings: capacity {cap}, output voltage {vo}, output frequency {fo}, waveform {thd}. These four numbers decide whether a model can actually run your load, so check them before comparing prices.</p>",
        EN_SIZING[h(kw + "|s", len(EN_SIZING))],
        EN_IFACE[h(kw + "|i", len(EN_IFACE))],
        EN_PROT[h(kw + "|p", len(EN_PROT))],
    ]
    cb = en_calc_block(p, kw)
    if cb:
        body.append(cb)
    body.append(EN_LINE_BLOCKS[h(kw + "|l", len(EN_LINE_BLOCKS))].format(en=p["en"], apps=apps, ovl=ovl, thd=thd, eff=eff))
    gstart = h(kw + "|g", len(EN_GEN))
    for k in range(2):
        body.append("<p>" + EN_GEN[(gstart + k * 3) % len(EN_GEN)] + "</p>")
    body.append(EN_DELIV[h(kw + "|d", len(EN_DELIV))])
    body.append(EN_CTA[h(kw + "|c", len(EN_CTA))])
    body.append(f'<p>Product data: <a href="/en/products/{p["slug"]}/">{p["en"]}</a> · <a href="{page}">related page</a> · <a href="/en/contact/">request a quote</a></p>')
    guard = 0
    while len(re.sub(r"<[^>]+>", " ", "".join(body)).split()) < 330 and guard < 5:
        body.insert(-1, "<p>" + EN_GEN[h(kw + "|y" + str(guard), len(EN_GEN))] + "</p>")
        guard += 1
    faq = [
        (f"What is the difference between {kw.lower()} and a VFD?",
         "A VFD drives a motor and controls torque; this equipment delivers a settable voltage and frequency sine wave for powering or testing loads, with priority on waveform quality rather than motor control."),
        ("How do I choose the capacity?",
         "Total the simultaneous load, add 10% for resistive loads or 1.5-3x for inductive loads with high starting current, then verify against nameplate current."),
        ("Can the output voltage and frequency be customized?",
         f"Yes. Standard output is {vo} at {fo}; non-standard voltage, frequency and interface requirements are agreed in the technical annex."),
    ]
    text = re.sub(r"<[^>]+>", "", "".join(body))
    return {
        "kw_id": item["id"], "kw": kw, "type": typ, "cat": cat,
        "slug": f"{slug}-{TYPE_SLUG.get(typ, 'guide')}-{item['id'][2:].lower()}",
        "title": f"{kw} | Selection Guide | KEJIA Electric",
        "excerpt": re.sub(r"\s+", " ", text)[:150].strip(),
        "date": date.today().isoformat(), "body": body, "faq": faq, "words": len(text.split()),
    }


# ---------------------------------------------------------------- 队列与状态
def load(path, dedupe=True):
    if not path.exists():
        return []
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, list) else []
    except Exception:
        return []


def state():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"date": "", "cn_done": 0, "en_done": 0, "runs": 0}


def save_state(st):
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def pick_queue(items, done_ids, used_types, n):
    """按 P0→P1→P2、词类型轮转挑词，保证同一批文章类型分散"""
    order = {"P0": 0, "P1": 1, "P2": 2}
    pool = [it for it in items if it["id"] not in done_ids and CAT.get(it["type"])]
    pool.sort(key=lambda it: (order.get(it["pri"], 3), it["id"]))
    out, seen_type = [], {}
    for it in pool:
        t = it["type"]
        if seen_type.get(t, 0) >= 3:      # 单批同一类型最多 3 篇，避免同质
            continue
        out.append(it)
        seen_type[t] = seen_type.get(t, 0) + 1
        if len(out) >= n:
            break
    if len(out) < n:                       # 类型配额不够时按序补齐
        for it in pool:
            if it not in out:
                out.append(it)
            if len(out) >= n:
                break
    return out


def main():
    n_cn = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    n_en = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    cn_kw = json.loads(KW_CN.read_text(encoding="utf-8"))["items"]
    en_kw = json.loads(KW_EN.read_text(encoding="utf-8"))["items"]
    cn_news = load(OUT_CN)
    ext_news = load(ROOT / "data" / "auto_news_ext.json") + load(ROOT / "data" / "auto_news_ext2.json")   # 批量扩词生成的文章（只读，不在此追加）
    for _p in sorted((ROOT / "data").glob("auto_news_ext3-*.json")):
        ext_news += load(_p)
    en_news = load(OUT_EN)
    done_cn = {a.get("kw_id") for a in (cn_news + ext_news) if a.get("kw_id")}
    done_en = {a.get("kw_id") for a in en_news if a.get("kw_id")}
    slugs = {a["slug"] for a in (cn_news + ext_news)}

    new_cn = []
    for it in pick_queue(cn_kw, done_cn, None, n_cn):
        a = build_article(it)
        if a["slug"] in slugs:
            continue
        slugs.add(a["slug"])
        new_cn.append(a)

    new_en = []
    for it in pick_queue(en_kw, done_en, None, n_en):
        a = en_article(it)
        if a:
            new_en.append(a)

    cn_news.extend(new_cn)
    en_news.extend(new_en)
    OUT_CN.write_text(json.dumps(cn_news, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_EN.write_text(json.dumps(en_news, ensure_ascii=False, indent=1), encoding="utf-8")

    st = state()
    st["date"] = date.today().isoformat()
    st["cn_done"] = len(cn_news) + len(ext_news)
    st["en_done"] = len(en_news)
    st["runs"] = st.get("runs", 0) + 1
    save_state(st)

    header = not LEDGER.exists()
    with LEDGER.open("a", encoding="utf-8") as f:
        if header:
            f.write("date\tlang\tkw_id\tkeyword\ttype\tcat\tslug\tchars\tstatus\n")
        for a in new_cn:
            f.write(f"{a['date']}\tzh\t{a['kw_id']}\t{a['kw']}\t{a['type']}\t{a['cat']}\t{a['slug']}\t{a['chars']}\tsubmitted\n")
        for a in new_en:
            f.write(f"{a['date']}\ten\t{a['kw_id']}\t{a['kw']}\t{a['type']}\t{a['cat']}\t{a['slug']}\t{a['words']}w\tsubmitted\n")

    short = [a for a in new_cn if a["chars"] < 1500]
    print(f"cn: +{len(new_cn)} total {len(cn_news)}  en: +{len(new_en)} total {len(en_news)}")
    if short:
        print("WARN short articles:", [(a["kw"], a["chars"]) for a in short])
    print("min chars:", min((a["chars"] for a in new_cn), default=0))
    print("cats:", sorted({a["cat"] for a in new_cn}))


if __name__ == "__main__":
    main()
