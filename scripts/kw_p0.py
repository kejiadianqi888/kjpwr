# -*- coding: utf-8 -*-
"""把「100-2000Hz 场景扩词库」的 P0 词写成文章并入库

用法：python3 scripts/kw_p0.py <扩词库.xlsx> [P0|P1|P2|all]

与 kw_bulk.py 的差别：
- 输入是场景扩词库（9 列：编号/关键词/频段/大类/应用场景/词类型/搜索意图/目标页面/优先级）
- 每篇额外写入 band（频段）与 big（大类）字段，供频段专题页做文章索引
- 产品线按「大类 + 频段 + 词面」判定，而不是取 xlsx 里的产品线列
"""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "content"))
import kw_publish as K  # noqa

BAND_MAP = {
    "45–65Hz": "45-65", "45-65Hz": "45-65",
    "100–200Hz": "100-200", "100-200Hz": "100-200",
    "300–500Hz": "300-500", "300-500Hz": "300-500",
    "500–1000Hz": "500-1000", "500-1000Hz": "500-1000",
    "1000–2000Hz": "1000-2000", "1000-2000Hz": "1000-2000",
    "45–2000Hz": "45-2000", "45-2000Hz": "45-2000",
    "航空军工": "aviation",
}

TYPE_MAP = {
    "核心词": "核心词", "规格参数长尾": "规格参数长尾", "应用场景长尾": "应用场景长尾",
    "疑问解答长尾": "疑问解答长尾", "价格询价长尾": "价格询价长尾",
    "厂家供应商长尾": "厂家供应商长尾", "定制属性长尾": "定制属性长尾",
    "标准认证长尾": "标准认证长尾", "出口外贸词": "出口外贸词",
    "对比辨析长尾": "对比辨析长尾", "故障维护长尾": "故障维护长尾",
    "行业方案词": "行业方案词", "地域长尾": "地域长尾", "品牌词": "品牌词",
}
TYPE_ALIAS = {"价格": "价格询价长尾", "价格询价": "价格询价长尾", "厂家": "厂家供应商长尾",
              "定制": "定制属性长尾", "标准认证": "标准认证长尾", "疑问解答": "疑问解答长尾",
              "应用场景": "应用场景长尾", "规格参数": "规格参数长尾", "出口": "出口外贸词"}

CONTACT = ("电话", "手机", "联系", "客服", "微信", "地址", "邮箱")


def pick_line(big, band, kw):
    """大类 + 频段 + 词面 → 8 条产品线之一（必须是 data.PRODUCTS 里的 name）"""
    t = kw
    # 第二批新行业（氢能/暖通制冷/半导体电子/石油矿山/医疗装备/数据中心/汽车交通）优先按频段与行业判定
    if big == "稳频稳压":
        return "交流稳频稳压电源"
    if big == "进出口制式":
        return "变频变压器" if "变压器" in t else "50Hz/60Hz转换电源"
    if big in ("氢能", "暖通制冷", "半导体电子", "石油矿山", "医疗装备", "数据中心", "汽车交通"):
        return "交流调频调压电源" if band in ("300-500", "500-1000", "1000-2000") else "变频电源"
    if any(w in t for w in ("岸电", "码头", "港口", "船舶", "船用", "邮轮", "港机")):
        return "岸电变频电源" if "400" not in t else "400Hz中频电源"
    if any(w in t for w in ("稳频", "稳压", "稳频稳压")):
        return "交流稳频稳压电源"
    if any(w in t for w in ("变频变压器", "变频变压器组")):
        return "变频变压器"
    if big == "电力试验" or any(w in t for w in ("局放", "感应耐压", "倍频试验", "无局放")):
        return "无局放试验变频电源"
    if big == "航空军工":
        return "400Hz中频电源" if band in ("300-500", "aviation") else "交流调频调压电源"
    if big == "船舶港口":
        return "岸电变频电源" if band == "45-65" else "400Hz中频电源"
    if big in ("电机驱动", "磁性元件", "科研实验"):
        return "交流调频调压电源"
    if "400Hz" in t or "400hz" in t:
        return "400Hz中频电源"
    # 第二批新行业：高频段（>300Hz）走调频调压，工频段走变频电源
    if band in ("300-500", "500-1000", "1000-2000"):
        return "交流调频调压电源"
    return "变频电源"


def read_xlsx(path, level):
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb["扩词库"] if "扩词库" in wb.sheetnames else wb.worksheets[0]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or len(r) < 9 or not r[1]:
            continue
        pri = str(r[8] or "P2").strip()
        if level != "all" and pri != level:
            continue
        typ = str(r[5] or "").strip()
        typ = TYPE_MAP.get(typ, TYPE_ALIAS.get(typ, ""))
        if not typ or not K.CAT.get(typ):
            continue
        kw = str(r[1]).strip()
        if any(w in kw for w in CONTACT):        # 联系方式类词不生成文章
            continue
        band = BAND_MAP.get(str(r[2] or "").strip(), "45-2000")
        big = str(r[3] or "通用方法").strip()
        out.append({
            "id": str(r[0]).strip(), "kw": kw, "type": typ,
            "line": pick_line(big, band, kw),
            "intent": str(r[6] or ""), "page": str(r[7] or "/faq/"),
            "pri": pri, "pos": "", "band": band, "big": big,
        })
    return out


def main():
    if len(sys.argv) < 2:
        print("usage: kw_p0.py <xlsx> [P0]")
        return
    xlsx = Path(sys.argv[1])
    level = sys.argv[2] if len(sys.argv) > 2 else "P0"
    days = int(sys.argv[3]) if len(sys.argv) > 3 else 30

    items = read_xlsx(xlsx, level)
    kw_file = json.loads(K.KW_CN.read_text(encoding="utf-8"))
    existing = {i["id"] for i in kw_file["items"]}
    new_kw = [i for i in items if i["id"] not in existing]
    kw_file["items"].extend(new_kw)
    kw_file["count"] = len(kw_file["items"])
    kw_file["updated"] = date.today().isoformat()
    if new_kw:
        K.KW_CN.write_text(json.dumps(kw_file, ensure_ascii=False, indent=1), encoding="utf-8")

    news = K.load(K.OUT_CN)
    done = {a.get("kw_id") for a in news if a.get("kw_id")}
    slugs = {a["slug"] for a in news}
    pool = [i for i in items if i["id"] not in done]
    total = len(pool) or 1
    today = date.today()
    added, short, fail = [], [], 0
    for idx, it in enumerate(pool):
        it = dict(it)
        it["date"] = (today - timedelta(days=(total - 1 - idx) * days // total)).isoformat()
        try:
            a = K.build_article(it)
        except Exception as e:  # noqa
            fail += 1
            print("FAIL", it["id"], it["kw"], repr(e))
            continue
        if a["slug"] in slugs:
            continue
        a["band"] = it["band"]
        a["big"] = it["big"]
        slugs.add(a["slug"])
        added.append(a)
        if a["chars"] < 1500:
            short.append((a["kw"], a["chars"]))

    news.extend(added)
    K.OUT_CN.write_text(json.dumps(news, ensure_ascii=False, indent=1), encoding="utf-8")

    st = K.state()
    st["date"] = today.isoformat()
    st["cn_done"] = len(news)
    st["en_done"] = len(K.load(K.OUT_EN))
    st["runs"] = st.get("runs", 0) + 1
    K.save_state(st)

    header = not K.LEDGER.exists()
    with K.LEDGER.open("a", encoding="utf-8") as f:
        if header:
            f.write("date\tlang\tkw_id\tkeyword\ttype\tcat\tslug\tchars\tstatus\n")
        for a in added:
            f.write(f"{a['date']}\tzh\t{a['kw_id']}\t{a['kw']}\t{a['type']}\t{a['cat']}\t{a['slug']}\t{a['chars']}\tsubmitted\n")

    print(f"level {level}: candidates {len(items)}  keywords +{len(new_kw)}  articles +{len(added)}  total {len(news)}  fail {fail}")
    if added:
        print("min chars", min(a["chars"] for a in added), "avg", sum(a["chars"] for a in added) // len(added))
    if short:
        print("WARN short", len(short), short[:5])


if __name__ == "__main__":
    main()
