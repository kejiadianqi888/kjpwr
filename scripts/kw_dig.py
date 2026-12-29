# -*- coding: utf-8 -*-
"""第二批应用场景挖掘：7 个新行业 51 个场景 → 扩词 → 出 xlsx

用法：python3 scripts/kw_dig.py <xlsx输出路径> <已有词库xlsx（去重用）>
"""
import json
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent

# (大类, 频段, 场景, 核心词, [hz], 目标方案页 slug, 客户)
SCENES = [
    # ---------------- 氢能与燃料电池 ----------------
    ("氢能", "1000–2000Hz", "燃料电池离心式空压机（10万转级）", "燃料电池空压机", [1000, 1500, 2000], "hydrogen-fuel-cell", "燃料电池系统厂、电堆测试台集成商"),
    ("氢能", "300–500Hz", "燃料电池氢气循环泵", "氢气循环泵", [400, 500], "hydrogen-fuel-cell", "燃料电池辅机厂"),
    ("氢能", "45–65Hz", "PEM 电解槽整流前级", "PEM电解槽", [50, 60], "hydrogen-fuel-cell", "制氢设备厂"),
    ("氢能", "45–65Hz", "碱性电解槽整流前级", "碱性电解槽", [50, 60], "hydrogen-fuel-cell", "制氢设备厂"),
    ("氢能", "45–65Hz", "燃料电池电堆测试台", "燃料电池电堆测试台", [50, 60], "hydrogen-fuel-cell", "电堆厂、第三方检测"),
    ("氢能", "45–65Hz", "加氢站压缩机", "加氢站压缩机", [50, 60], "hydrogen-fuel-cell", "加氢站建设方"),
    ("氢能", "45–65Hz", "氢燃料船用发电机组", "氢燃料船用发电机", [50, 60], "hydrogen-fuel-cell", "船厂、船舶设计院"),
    ("氢能", "1000–2000Hz", "氢燃料电池无人机电机", "氢燃料电池无人机电机", [1000, 2000], "hydrogen-fuel-cell", "无人机动力厂"),
    # ---------------- 暖通制冷与冷链 ----------------
    ("暖通制冷", "500–1000Hz", "磁悬浮离心压缩机（磁轴承高速）", "磁悬浮离心压缩机", [500, 600, 800], "hvac-chiller", "磁悬浮离心机组厂"),
    ("暖通制冷", "45–65Hz", "离心式冷水机组", "离心式冷水机组", [50, 60], "hvac-chiller", "中央空调厂、出口机组"),
    ("暖通制冷", "45–65Hz", "螺杆式冷水机组", "螺杆式冷水机组", [50, 60], "hvac-chiller", "中央空调厂"),
    ("暖通制冷", "45–65Hz", "空气源热泵", "空气源热泵", [50, 60], "hvac-chiller", "热泵厂、出口认证"),
    ("暖通制冷", "45–65Hz", "焓差实验室", "焓差实验室", [50, 60], "hvac-chiller", "空调检测中心、企业实验室"),
    ("暖通制冷", "45–65Hz", "冷藏集装箱机组", "冷藏集装箱机组", [50, 60], "hvac-chiller", "冷链装备厂、航运公司"),
    ("暖通制冷", "45–65Hz", "机房精密空调", "机房精密空调", [50, 60], "hvac-chiller", "数据中心配套厂"),
    ("暖通制冷", "45–65Hz", "制冷压缩机测试台", "制冷压缩机测试台", [50, 60], "hvac-chiller", "压缩机厂试验站"),
    ("暖通制冷", "45–65Hz", "冷库制冷机组", "冷库制冷机组", [50, 60], "hvac-chiller", "冷库工程商"),
    # ---------------- 半导体与电子制造 ----------------
    ("半导体电子", "1000–2000Hz", "晶圆研磨电主轴（6～12万转）", "晶圆研磨电主轴", [1000, 1500, 2000], "semiconductor-equipment", "半导体设备厂、晶圆厂"),
    ("半导体电子", "1000–2000Hz", "晶圆划片主轴", "晶圆划片主轴", [1000, 1500, 2000], "semiconductor-equipment", "划片机厂、封测厂"),
    ("半导体电子", "500–1000Hz", "磁悬浮分子泵", "磁悬浮分子泵", [500, 600, 800], "semiconductor-equipment", "真空泵厂、镀膜设备厂"),
    ("半导体电子", "45–65Hz", "引线键合机", "引线键合机", [50, 60], "semiconductor-equipment", "封装设备厂"),
    ("半导体电子", "45–65Hz", "半导体真空泵", "半导体真空泵", [50, 60], "semiconductor-equipment", "真空设备厂"),
    ("半导体电子", "300–500Hz", "光纤拉丝机牵引电机", "光纤拉丝机牵引电机", [300, 400], "semiconductor-equipment", "光纤光缆厂"),
    ("半导体电子", "45–65Hz", "高速贴片机", "高速贴片机", [50, 60], "semiconductor-equipment", "SMT 设备厂"),
    ("半导体电子", "45–65Hz", "真空镀膜机", "真空镀膜机", [50, 60], "semiconductor-equipment", "镀膜设备厂"),
    # ---------------- 石油天然气与矿山 ----------------
    ("石油矿山", "100–200Hz", "电驱压裂泵", "电驱压裂泵", [100, 150, 200], "oil-gas-mining", "油服公司、压裂泵厂"),
    ("石油矿山", "100–200Hz", "钻井顶驱电机", "钻井顶驱电机", [100, 150], "oil-gas-mining", "钻机厂、油田装备"),
    ("石油矿山", "45–65Hz", "钻井泥浆泵", "钻井泥浆泵", [50, 60], "oil-gas-mining", "钻机配套厂"),
    ("石油矿山", "100–200Hz", "电潜油泵（ESP）", "电潜油泵", [100, 150], "oil-gas-mining", "油田采油厂"),
    ("石油矿山", "100–200Hz", "LNG 潜液泵", "LNG潜液泵", [100, 150], "oil-gas-mining", "LNG 接收站、低温泵厂"),
    ("石油矿山", "100–200Hz", "矿井提升机电机", "矿井提升机电机", [100, 150], "oil-gas-mining", "矿山机电厂"),
    ("石油矿山", "45–65Hz", "矿用通风机", "矿用通风机", [50, 60], "oil-gas-mining", "矿山通风设备厂"),
    ("石油矿山", "45–65Hz", "球磨机", "球磨机", [50, 60], "oil-gas-mining", "矿山选矿厂"),
    ("石油矿山", "45–65Hz", "矿山排水泵", "矿山排水泵", [50, 60], "oil-gas-mining", "矿山排水系统集成商"),
    # ---------------- 医疗装备 ----------------
    ("医疗装备", "45–65Hz", "医用电子加速器", "医用电子加速器", [50, 60], "medical-equipment-power", "放疗设备厂、医院"),
    ("医疗装备", "100–200Hz", "X 射线管旋转阳极驱动", "X射线管旋转阳极", [150, 200], "medical-equipment-power", "X 光机厂、球管厂"),
    ("医疗装备", "300–500Hz", "医用高速离心机", "医用高速离心机", [300, 400], "medical-equipment-power", "离心机厂、检验科"),
    ("医疗装备", "100–200Hz", "手术机器人关节电机", "手术机器人关节电机", [100, 150], "medical-equipment-power", "手术机器人厂"),
    ("医疗装备", "45–65Hz", "医用制氧机压缩机", "医用制氧机压缩机", [50, 60], "medical-equipment-power", "制氧机厂"),
    ("医疗装备", "45–65Hz", "体外诊断流水线", "体外诊断设备", [50, 60], "medical-equipment-power", "IVD 设备厂"),
    # ---------------- 数据中心与 UPS ----------------
    ("数据中心", "300–500Hz", "飞轮储能 UPS", "飞轮储能UPS", [300, 400, 500], "datacenter-power", "UPS 厂、数据中心集成商"),
    ("数据中心", "45–65Hz", "柴油发电机组", "柴油发电机组", [50, 60], "datacenter-power", "柴发厂、数据中心建设方"),
    ("数据中心", "45–65Hz", "高压直流 UPS", "高压直流UPS", [50, 60], "datacenter-power", "HVDC 厂"),
    ("数据中心", "45–65Hz", "模块化 UPS（数据中心）", "模块化UPS", [50, 60], "datacenter-power", "UPS 厂、机房集成商"),
    ("数据中心", "45–65Hz", "蓄电池充放电测试", "蓄电池充放电测试", [50, 60], "datacenter-power", "电池检测机构"),
    # ---------------- 汽车与轨道车辆 ----------------
    ("汽车交通", "300–500Hz", "电动空调压缩机", "电动空调压缩机", [300, 400], "vehicle-rail-power", "汽车零部件厂"),
    ("汽车交通", "45–65Hz", "电子水泵", "电子水泵", [50, 60], "vehicle-rail-power", "汽车零部件厂"),
    ("汽车交通", "45–65Hz", "电动助力转向电机", "电动助力转向电机", [50, 60], "vehicle-rail-power", "转向系统厂"),
    ("汽车交通", "45–65Hz", "轨道车辆辅助逆变器", "轨道车辆辅助逆变器", [50, 60], "vehicle-rail-power", "轨道车辆厂、地铁公司"),
    ("汽车交通", "45–65Hz", "地铁车门电机", "地铁车门电机", [50, 60], "vehicle-rail-power", "车门系统厂"),
    ("汽车交通", "45–65Hz", "受电弓", "受电弓", [50, 60], "vehicle-rail-power", "受电弓厂"),
]

T = [
    ("{hz}Hz{core}电源", "规格参数长尾", "按参数选", "P0"),
    ("{hz}Hz{core}试验电源", "规格参数长尾", "按参数选", "P0"),
    ("{hz}Hz{core}供电", "应用场景长尾", "找方案", "P1"),
    ("{core}测试电源", "核心词", "了解", "P0"),
    ("{core}变频电源", "核心词", "了解", "P0"),
    ("{core}供电方案", "应用场景长尾", "找方案", "P0"),
    ("{core}电源怎么选", "疑问解答长尾", "解决疑问", "P0"),
    ("{core}电源多少钱", "价格询价长尾", "了解价格", "P0"),
    ("{core}电源厂家", "厂家供应商长尾", "找厂家", "P1"),
    ("{core}电源定制", "定制属性长尾", "定做", "P1"),
    ("{core}电源验收", "标准认证长尾", "验收依据", "P1"),
    ("{core}试验电源", "核心词", "了解", "P1"),
    ("{core}电源改造", "应用场景长尾", "找方案", "P1"),
    ("{core}供电频率", "疑问解答长尾", "解决疑问", "P1"),
]
BAD = ("电源电源", "试验试验", "测试测试", "？", "?", "不适用")
BASE = "https://www.kjpwr.com"


def load_existing(excel):
    words = set()
    kf = ROOT / "data" / "keywords.json"
    if kf.exists():
        for it in json.loads(kf.read_text(encoding="utf-8"))["items"]:
            words.add(it["kw"].strip())
    if excel and Path(excel).exists():
        wb = openpyxl.load_workbook(excel, read_only=True)
        ws = wb.worksheets[0]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if r and len(r) > 1 and r[1]:
                words.add(str(r[1]).strip())
    return words


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("kjpwr_扩词库_新应用场景.xlsx")
    old = sys.argv[2] if len(sys.argv) > 2 else ""
    seen = load_existing(old)
    rows, dup = [], 0
    for big, band, scene, core, hz, page, cust in SCENES:
        for tpl, typ, intent, pri in T:
            for v in (hz if "{hz}" in tpl else [None]):
                kw = tpl.format(hz=v, core=core) if v is not None else tpl.format(core=core)
                if len(kw) < 6 or len(kw) > 32 or any(b in kw for b in BAD):
                    continue
                if kw in seen:
                    dup += 1
                    continue
                seen.add(kw)
                rows.append([kw, band, big, scene, typ, intent, f"/solutions/{page}/", pri])
    rows.sort(key=lambda r: (r[2], r[1], r[7], r[0]))
    rows = [["DGA%03d" % i] + r for i, r in enumerate(rows, 1)]

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "扩词库"
    head = ["编号", "关键词", "频段", "大类", "应用场景", "词类型", "搜索意图", "目标页面", "优先级"]
    ws.append(head)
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
    for col, wd in zip("ABCDEFGHI", [10, 38, 14, 12, 34, 18, 12, 34, 8]):
        ws.column_dimensions[col].width = wd
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:I{ws.max_row}"

    s2 = wb.create_sheet("新场景清单")
    s2.append(["大类", "频段", "场景", "核心词", "客户", "目标页", "派生词数"])
    cnt = {}
    for r in rows:
        cnt[(r[4], r[3])] = cnt.get((r[4], r[3]), 0) + 1
    for big, band, scene, core, hz, page, cust in SCENES:
        s2.append([big, band, scene, core, cust, f"/solutions/{page}/", cnt.get((big, scene), 0)])
    for col, wd in zip("ABCDEFG", [12, 14, 34, 22, 30, 34, 10]):
        s2.column_dimensions[col].width = wd
    s2.freeze_panes = "A2"

    s3 = wb.create_sheet("统计")
    s3.append(["维度", "取值", "词数"])
    from collections import Counter
    for k, v in Counter(r[3] for r in rows).most_common():
        s3.append(["大类", k, v])
    s3.append([])
    for k, v in Counter(r[2] for r in rows).most_common():
        s3.append(["频段", k, v])
    s3.append([])
    for k, v in Counter(r[5] for r in rows).most_common():
        s3.append(["词类型", k, v])
    s3.append([])
    for k in ("P0", "P1"):
        s3.append(["优先级", k, sum(1 for r in rows if r[8] == k)])
    for col, wd in zip("ABC", [12, 16, 8]):
        s3.column_dimensions[col].width = wd

    wb.save(out)
    print("scenes", len(SCENES), "words", len(rows), "dup_skipped", dup)
    print(Counter(r[3] for r in rows).most_common())
    print(Counter(r[8] for r in rows).most_common())


if __name__ == "__main__":
    main()