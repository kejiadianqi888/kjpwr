# -*- coding: utf-8 -*-
"""批量生成并入库：把长尾词库（xlsx）里的词全部写成文章

用法：python3 scripts/kw_bulk.py [xlsx路径]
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

XLSX = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/user/Doubao/chats/38462385506358018/kjpn长尾.xlsx")
DAYS = 90                      # 发布日期回填天数

TYPE_MAP = {
    "核心词": "核心词", "规格参数长尾": "规格参数长尾", "应用场景长尾": "应用场景长尾",
    "疑问解答长尾": "疑问解答长尾", "价格询价长尾": "价格询价长尾", "厂家供应商长尾": "厂家供应商长尾",
    "地域长尾": "地域长尾", "对比辨析长尾": "对比辨析长尾", "故障维护长尾": "故障维护长尾",
    "定制属性长尾": "定制属性长尾", "标准认证长尾": "标准认证长尾", "行业方案词": "行业方案词",
    "出口外贸词": "出口外贸词", "品牌词": "品牌词",
}


def read_xlsx(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb["长尾词拓展库5000"] if "长尾词拓展库5000" in wb.sheetnames else wb.worksheets[0]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or not r[1]:
            continue
        out.append({
            "id": str(r[0]).strip(), "kw": str(r[1]).strip(), "line": str(r[2]).strip(),
            "type": TYPE_MAP.get(str(r[3]).strip(), str(r[3]).strip()),
            "intent": str(r[4] or ""), "page": str(r[5] or "/faq/"), "pri": str(r[6] or "P2"),
            "pos": str(r[7] or ""),
        })
    return out


def main():
    items = read_xlsx(XLSX)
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
    CONTACT = ("电话", "手机", "联系", "客服", "微信", "地址", "邮箱")
    pool = [i for i in kw_file["items"] if i["id"] not in done and K.CAT.get(i["type"])
            and not any(w in i["kw"] for w in CONTACT)]   # 品牌联系方式类词只留作联系页用，不生成文章
    total = len(pool)
    per_day = max(1, -(-total // DAYS))
    today = date.today()
    added, short = [], []
    for idx, it in enumerate(pool):
        it = dict(it)
        it["date"] = (today - timedelta(days=(total - 1 - idx) // per_day)).isoformat()
        try:
            a = K.build_article(it)
        except Exception as e:  # noqa
            print("FAIL", it["id"], it["kw"], repr(e))
            continue
        if a["slug"] in slugs:
            continue
        slugs.add(a["slug"])
        added.append(a)
        if a["chars"] < 1500:
            short.append((a["kw"], a["chars"]))
        if (idx + 1) % 1000 == 0:
            print("  built", idx + 1)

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

    print(f"keywords +{len(new_kw)} total {kw_file['count']}; articles +{len(added)} total {len(news)}")
    print("per_day", per_day, "span_days", DAYS)
    if short:
        print("WARN short:", short[:5], len(short))
    print("min chars", min(a["chars"] for a in added), "avg", sum(a["chars"] for a in added) // len(added))


if __name__ == "__main__":
    main()
