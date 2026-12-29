# -*- coding: utf-8 -*-
"""第四批：进出口机电设备 50Hz/60Hz 频率+电压转换场景 → 扩词 → xlsx

用法：python3 scripts/kw_dig_imex.py <xlsx输出路径> <已有词库xlsx（去重用）>
"""
import json
import sys
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
BIG = "进出口制式"
BAND = "45–65Hz"
HUB = "/solutions/import-export-50-60hz/"

UP = ("60Hz", "50Hz转60Hz")      # 出口：中国 50Hz → 目标国 60Hz
DOWN = ("50Hz", "60Hz转50Hz")    # 进口：海外 60Hz 设备 → 国内 50Hz

# (分组, 场景, 核心词, hz, conv, 客户)
SCENES = [
    # ---------------- 出口：按目标国制式 ----------------
    ("出口国别制式", "出口美国设备（120/208/277/480V 60Hz）", "出口美国设备", "60Hz", "50Hz转60Hz", "出口美国的机械设备厂、贸易商"),
    ("出口国别制式", "出口加拿大设备（347/600V 60Hz）", "出口加拿大设备", "60Hz", "50Hz转60Hz", "出口加拿大的设备厂"),
    ("出口国别制式", "出口墨西哥设备（127/220V 60Hz）", "出口墨西哥设备", "60Hz", "50Hz转60Hz", "出口墨西哥的工厂"),
    ("出口国别制式", "出口巴西设备（127/220V 60Hz）", "出口巴西设备", "60Hz", "50Hz转60Hz", "出口巴西的设备厂"),
    ("出口国别制式", "出口日本设备（100/200V 50/60Hz 并存）", "出口日本设备", "100V 60Hz", "50Hz转60Hz", "出口日本的设备厂"),
    ("出口国别制式", "出口韩国设备（220/380V 60Hz）", "出口韩国设备", "60Hz", "50Hz转60Hz", "出口韩国的设备厂"),
    ("出口国别制式", "出口沙特设备（380/400V 60Hz）", "出口沙特设备", "60Hz", "50Hz转60Hz", "出口中东的机电厂"),
    ("出口国别制式", "出口菲律宾设备（220V 60Hz）", "出口菲律宾设备", "60Hz", "50Hz转60Hz", "出口东南亚的工厂"),
    ("出口国别制式", "出口印度设备（415V 50Hz）", "出口印度设备", "415V 50Hz", "380V转415V", "出口印度的设备厂"),
    ("出口国别制式", "出口欧洲设备（400V 50Hz）", "出口欧洲设备", "400V 50Hz", "380V转400V", "出口欧洲的设备厂"),
    ("出口国别制式", "出口澳洲设备（400V 50Hz）", "出口澳洲设备", "400V 50Hz", "380V转400V", "出口澳洲的设备厂"),
    # ---------------- 出口：按设备类型 ----------------
    ("出口设备类型", "出口机床", "出口机床", "60Hz", "50Hz转60Hz", "机床厂、出口贸易商"),
    ("出口设备类型", "出口注塑机", "出口注塑机", "60Hz", "50Hz转60Hz", "注塑机厂"),
    ("出口设备类型", "出口纺织机械", "出口纺织机械", "60Hz", "50Hz转60Hz", "纺织机械厂"),
    ("出口设备类型", "出口包装机械", "出口包装机械", "60Hz", "50Hz转60Hz", "包装机械厂"),
    ("出口设备类型", "出口印刷设备", "出口印刷设备", "60Hz", "50Hz转60Hz", "印刷设备厂"),
    ("出口设备类型", "出口食品机械", "出口食品机械", "60Hz", "50Hz转60Hz", "食品机械厂"),
    ("出口设备类型", "出口电梯", "出口电梯", "60Hz", "50Hz转60Hz", "电梯厂"),
    ("出口设备类型", "出口水泵", "出口水泵", "60Hz", "50Hz转60Hz", "水泵厂"),
    ("出口设备类型", "出口风机", "出口风机", "60Hz", "50Hz转60Hz", "风机厂"),
    ("出口设备类型", "出口压缩机", "出口压缩机", "60Hz", "50Hz转60Hz", "压缩机厂"),
    ("出口设备类型", "出口充电桩", "出口充电桩", "60Hz", "50Hz转60Hz", "充电桩厂"),
    ("出口设备类型", "出口光伏逆变器", "出口光伏逆变器", "60Hz", "50Hz转60Hz", "光伏逆变器厂"),
    ("出口设备类型", "出口医疗器械", "出口医疗器械", "60Hz", "50Hz转60Hz", "医疗器械厂"),
    ("出口设备类型", "出口焊接设备", "出口焊接设备", "60Hz", "50Hz转60Hz", "焊机厂"),
    ("出口设备类型", "出口电动工具", "出口电动工具", "60Hz", "50Hz转60Hz", "电动工具厂"),
    # ---------------- 进口：60Hz 设备在国内 50Hz 电网使用 ----------------
    ("进口设备国内使用", "进口美国机床", "进口美国机床", "50Hz", "60Hz转50Hz", "机械加工厂、设备代理"),
    ("进口设备国内使用", "进口日本机床", "进口日本机床", "50Hz", "60Hz转50Hz", "精密加工厂"),
    ("进口设备国内使用", "进口韩国设备", "进口韩国设备", "50Hz", "60Hz转50Hz", "电子、制造厂"),
    ("进口设备国内使用", "进口美国压缩机", "进口美国压缩机", "50Hz", "60Hz转50Hz", "压缩机使用厂"),
    ("进口设备国内使用", "进口美国水泵", "进口美国水泵", "50Hz", "60Hz转50Hz", "水处理、暖通工程"),
    ("进口设备国内使用", "进口美国风机", "进口美国风机", "50Hz", "60Hz转50Hz", "暖通、工艺风机用户"),
    ("进口设备国内使用", "进口医疗设备", "进口医疗设备", "50Hz", "60Hz转50Hz", "医院设备科、代理"),
    ("进口设备国内使用", "进口二手设备", "进口二手设备", "50Hz", "60Hz转50Hz", "二手设备进口商"),
    ("进口设备国内使用", "进口生产线", "进口生产线", "50Hz", "60Hz转50Hz", "工厂、园区"),
    ("进口设备国内使用", "外资工厂设备搬迁", "外资工厂设备搬迁", "50Hz", "60Hz转50Hz", "外资工厂、搬迁工程"),
    # ---------------- 贸易环节 ----------------
    ("贸易环节", "出口设备出厂测试（FAT）", "出口设备出厂测试", "60Hz", "50Hz转60Hz", "设备厂测试站"),
    ("贸易环节", "出口设备老化房", "出口设备老化房", "60Hz", "50Hz转60Hz", "出厂老化线"),
    ("贸易环节", "出口设备随机配套电源", "出口设备随机配套", "60Hz", "50Hz转60Hz", "整机厂、海外项目"),
    ("贸易环节", "海外 EPC 项目设备", "海外EPC项目设备", "60Hz", "50Hz转60Hz", "EPC 总包、海外工地"),
    ("贸易环节", "海外工厂整线供电", "海外工厂整线供电", "60Hz", "50Hz转60Hz", "海外建厂企业"),
    ("贸易环节", "二手设备出口", "二手设备出口", "60Hz", "50Hz转60Hz", "二手设备出口商"),
    ("贸易环节", "展会样机测试", "展会样机", "60Hz", "50Hz转60Hz", "参展企业"),
]

T = [
    ("{core}{hz}电源", "核心词", "选型采购", "P0"),
    ("{core}{conv}电源", "规格参数长尾", "按参数选", "P0"),
    ("{core}{conv}变压器", "规格参数长尾", "按参数选", "P1"),
    ("{core}{hz}供电方案", "应用场景长尾", "找方案", "P0"),
    ("{core}测试电源", "核心词", "了解", "P0"),
    ("{core}{hz}电源怎么选", "疑问解答长尾", "解决疑问", "P0"),
    ("{core}{hz}电源多少钱", "价格询价长尾", "了解价格", "P0"),
    ("{core}{hz}电源厂家", "厂家供应商长尾", "找厂家", "P1"),
    ("{core}{hz}电源定制", "定制属性长尾", "定做", "P1"),
    ("{core}电压频率转换", "疑问解答长尾", "解决疑问", "P1"),
    ("{core}变频变压器", "核心词", "了解", "P1"),
    ("{core}电源容量怎么算", "疑问解答长尾", "解决疑问", "P1"),
    ("{core}电源验收", "标准认证长尾", "验收依据", "P1"),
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
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("kjpwr_扩词库_进出口制式场景.xlsx")
    old = sys.argv[2] if len(sys.argv) > 2 else ""
    seen = load_existing(old)
    rows, dup = [], 0
    for grp, scene, core, hz, conv, cust in SCENES:
        for tpl, typ, intent, pri in T:
            kw = tpl.format(core=core, hz=hz, conv=conv)
            if len(kw) < 6 or len(kw) > 32 or any(b in kw for b in BAD):
                continue
            if kw in seen:
                dup += 1
                continue
            seen.add(kw)
            rows.append([kw, BAND, BIG, scene, typ, intent, HUB, pri])
    rows.sort(key=lambda r: (r[3], r[7], r[0]))
    rows = [["IEb%03d" % i] + r for i, r in enumerate(rows, 1)]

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
    for col, wd in zip("ABCDEFGHI", [10, 36, 12, 12, 36, 18, 12, 34, 8]):
        ws.column_dimensions[col].width = wd
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:I{ws.max_row}"

    s2 = wb.create_sheet("场景清单")
    s2.append(["分组", "场景", "核心词", "目标频率", "转换方向", "客户", "目标页", "派生词数"])
    cnt = Counter(r[3] for r in rows)
    for grp, scene, core, hz, conv, cust in SCENES:
        s2.append([grp, scene, core, hz, conv, cust, HUB, cnt.get(scene, 0)])
    for col, wd in zip("ABCDEFGH", [14, 34, 18, 12, 14, 26, 34, 10]):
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