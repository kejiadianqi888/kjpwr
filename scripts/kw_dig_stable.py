# -*- coding: utf-8 -*-
"""第三批：稳频稳压场景挖掘 —— 电压/频率不稳的 40 个现场 → 扩词 → xlsx

用法：python3 scripts/kw_dig_stable.py <xlsx输出路径> <已有词库xlsx（去重用）>
"""
import json
import sys
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
BIG = "稳频稳压"
BAND = "45–65Hz"
HUB = "/solutions/stabilizer-unstable-grid/"

# (分组, 场景, 核心词, 客户)
SCENES = [
    # ---------------- 发电机与自备电源 ----------------
    ("发电机自备电源", "柴油发电机组带载（频率随负载漂移）", "柴油发电机", "有自备柴油机组的工厂、医院、工地"),
    ("发电机自备电源", "船用辅机发电机", "船用发电机", "船厂、船东"),
    ("发电机自备电源", "沼气发电机组", "沼气发电机组", "沼气电站、养殖场"),
    ("发电机自备电源", "油田伴生气发电", "伴生气发电机组", "油田"),
    ("发电机自备电源", "农村小水电", "小水电", "小水电站、乡镇供电所"),
    ("发电机自备电源", "孤岛微电网", "孤岛微电网", "海岛、园区微网"),
    ("发电机自备电源", "应急发电车", "应急发电车", "应急保障、抢险、演出"),
    ("发电机自备电源", "燃气发电机组", "燃气发电机组", "天然气电站"),
    ("发电机自备电源", "移动方舱电站", "方舱电站", "军工、野外作业"),
    ("发电机自备电源", "施工现场临时用电", "工地临时用电", "建筑工地"),
    # ---------------- 弱电网与末端 ----------------
    ("弱电网末端", "农村末端低电压", "农村低电压", "乡镇供电所、农户"),
    ("弱电网末端", "老旧厂区供电", "老旧厂区供电", "老厂区、老工业园"),
    ("弱电网末端", "长距离低压线路末端", "线路末端低电压", "供电所、农网改造"),
    ("弱电网末端", "变压器容量不足", "变压器容量不足", "工厂、园区"),
    ("弱电网末端", "山区单线供电", "山区供电", "山区乡镇"),
    ("弱电网末端", "配电台区低电压", "台区低电压", "供电所、台区改造"),
    ("弱电网末端", "排灌站", "排灌站", "灌区、泵站"),
    # ---------------- 冲击与波动负载 ----------------
    ("冲击波动负载", "电焊机群", "电焊机", "机械加工车间"),
    ("冲击波动负载", "行车/起重机", "行车", "车间、仓库"),
    ("冲击波动负载", "空压机启动", "空压机启动", "工厂空压站"),
    ("冲击波动负载", "中频感应炉", "中频感应炉", "铸造厂、锻造厂"),
    ("冲击波动负载", "电弧炉", "电弧炉", "钢厂、铸造厂"),
    ("冲击波动负载", "破碎机", "破碎机", "矿山、砂石厂"),
    ("冲击波动负载", "注塑机", "注塑机", "注塑厂"),
    ("冲击波动负载", "冲床", "冲床", "五金厂"),
    # ---------------- 新能源与离网 ----------------
    ("新能源离网", "光伏离网系统", "光伏离网系统", "离网光伏安装商"),
    ("新能源离网", "风光柴储微电网", "风光柴储微电网", "微电网集成商"),
    ("新能源离网", "海岛供电", "海岛供电", "海岛开发、海岛驻军"),
    ("新能源离网", "边防哨所供电", "边防哨所", "边防、驻训点"),
    ("新能源离网", "通信基站", "通信基站", "铁塔、通信运营商"),
    # ---------------- 精密设备 ----------------
    ("精密设备", "实验室精密仪器", "实验室精密仪器", "检测中心、高校实验室"),
    ("精密设备", "医疗影像设备", "医疗影像设备", "医院设备科"),
    ("精密设备", "半导体设备", "半导体设备", "半导体厂、设备厂"),
    ("精密设备", "精密机床", "精密机床", "精密加工厂"),
    ("精密设备", "检测设备", "检测设备", "计量院、第三方检测"),
    ("精密设备", "制药设备", "制药设备", "制药厂"),
    # ---------------- 港口与交通 ----------------
    ("港口交通", "港口门机", "港口门机", "港口码头"),
    ("港口交通", "机场助航灯光", "机场助航灯光", "机场运行保障"),
    ("港口交通", "车载设备", "车载设备", "特种车辆、移动指挥车"),
    ("港口交通", "码头供船", "码头供船", "船厂码头、修船厂"),
]

T = [
    ("{core}稳频稳压电源", "核心词", "选型采购", "P0"),
    ("{core}稳压稳频电源", "核心词", "选型采购", "P1"),
    ("{core}电压不稳怎么办", "疑问解答长尾", "解决疑问", "P0"),
    ("{core}频率不稳", "疑问解答长尾", "解决疑问", "P1"),
    ("{core}电压波动", "疑问解答长尾", "解决疑问", "P0"),
    ("{core}稳压稳频装置", "核心词", "了解", "P1"),
    ("{core}稳频稳压器", "核心词", "了解", "P1"),
    ("{core}电压波动解决方案", "应用场景长尾", "找方案", "P1"),
    ("{core}稳压电源怎么选", "疑问解答长尾", "解决疑问", "P0"),
    ("{core}用稳压器还是稳频稳压电源", "对比辨析长尾", "对比", "P0"),
    ("{core}稳频稳压电源多少钱", "价格询价长尾", "了解价格", "P0"),
    ("{core}稳频稳压电源厂家", "厂家供应商长尾", "找厂家", "P1"),
    ("{core}稳频稳压电源定制", "定制属性长尾", "定做", "P1"),
    ("{core}供电质量", "应用场景长尾", "找方案", "P1"),
    ("{core}电源不稳", "疑问解答长尾", "解决疑问", "P1"),
    ("{core}输入电压波动范围", "规格参数长尾", "按参数选", "P1"),
]
BAD = ("电源电源", "试验试验", "测试测试", "？", "?", "不适用")


def load_existing(excel):
    words = set()
    kf = ROOT / "data" / "keywords.json"
    if kf.exists():
        for it in json.loads(kf.read_text(encoding="utf-8"))["items"]:
            words.add(it["kw"].strip())
    if excel and Path(excel).exists():
        wb = openpyxl.load_workbook(excel, read_only=True)
        for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
            if r and len(r) > 1 and r[1]:
                words.add(str(r[1]).strip())
    return words


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("kjpwr_扩词库_稳频稳压场景.xlsx")
    old = sys.argv[2] if len(sys.argv) > 2 else ""
    seen = load_existing(old)
    rows, dup = [], 0
    for grp, scene, core, cust in SCENES:
        for tpl, typ, intent, pri in T:
            kw = tpl.format(core=core)
            if len(kw) < 6 or len(kw) > 32 or any(b in kw for b in BAD):
                continue
            if kw in seen:
                dup += 1
                continue
            seen.add(kw)
            rows.append([kw, BAND, BIG, scene, typ, intent, HUB, pri])
    rows.sort(key=lambda r: (r[3], r[7], r[0]))
    rows = [["WY%03d" % i] + r for i, r in enumerate(rows, 1)]

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "扩词库"
    ws.append(["编号", "关键词", "频段", "大类", "应用场景", "词类型", "搜索意图", "目标页面", "优先级"])
    green = PatternFill("solid", fgColor="30A01A")
    zebra = PatternFill("solid", fgColor="F4F8F2")
    for c in range(1, 10):
        cell = ws.cell(1, c)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = green
        cell.alignment = Alignment(horizontal="center")
    for r in rows:
        ws.append(r)
    for i, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=9)):
        for c in row:
            c.alignment = Alignment(vertical="center")
        if i % 2 == 0:
            for c in row:
                c.fill = zebra
    for col, wd in zip("ABCDEFGHI", [10, 36, 12, 12, 34, 18, 12, 34, 8]):
        ws.column_dimensions[col].width = wd
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:I{ws.max_row}"

    s2 = wb.create_sheet("场景清单")
    s2.append(["分组", "场景", "核心词", "客户", "目标页", "派生词数"])
    cnt = Counter(r[3] for r in rows)
    for grp, scene, core, cust in SCENES:
        s2.append([grp, scene, core, cust, HUB, cnt.get(scene, 0)])
    for col, wd in zip("ABCDEF", [14, 32, 18, 30, 34, 10]):
        s2.column_dimensions[col].width = wd
    s2.freeze_panes = "A2"

    s3 = wb.create_sheet("统计")
    s3.append(["维度", "取值", "词数"])
    for k, v in Counter(r[4] for r in rows).most_common():
        s3.append(["分组", k, v])
    s3.append([])
    for k, v in Counter(r[5] for r in rows).most_common():
        s3.append(["词类型", k, v])
    s3.append([])
    for k in ("P0", "P1"):
        s3.append(["优先级", k, sum(1 for r in rows if r[8] == k)])
    for col, wd in zip("ABC", [14, 18, 8]):
        s3.column_dimensions[col].width = wd

    wb.save(out)
    print("scenes", len(SCENES), "words", len(rows), "dup_skipped", dup)
    print(Counter(r[4] for r in rows).most_common())
    print(Counter(r[8] for r in rows).most_common())


if __name__ == "__main__":
    main()