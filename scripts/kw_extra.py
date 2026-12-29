#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""补齐三类空白词：产品别名族、纯问题句、英文长尾。
用法：python3 scripts/kw_extra.py
输出：追加 data/keywords.json、data/auto_news.json、data/auto_news_en.json、kw_ledger.tsv、kw_state.json
"""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
sys.path.insert(0, str(ROOT / "scripts"))
import kw_publish as K          # noqa: E402

KW_CN, KW_EN = K.KW_CN, K.KW_EN
OUT_CN, OUT_EN = K.OUT_CN, K.OUT_EN
load = K.load

# ---------------------------------------------------------------- 一、别名族
ALIAS = [
    # (所属产品线, 别名, 词类型)
    ("50Hz/60Hz转换电源", "变周波电源", "核心词"),
    ("50Hz/60Hz转换电源", "周波转换器", "核心词"),
    ("50Hz/60Hz转换电源", "周波变频电源", "核心词"),
    ("50Hz/60Hz转换电源", "频率转换器", "核心词"),
    ("50Hz/60Hz转换电源", "频率转换电源", "核心词"),
    ("50Hz/60Hz转换电源", "Hz转换器", "核心词"),
    ("50Hz/60Hz转换电源", "50Hz变60Hz装置", "核心词"),
    ("变频电源", "静变电源", "核心词"),
    ("变频电源", "静止式变频电源", "核心词"),
    ("变频电源", "变压变频器", "核心词"),
    ("变频电源", "变频变压电源", "核心词"),
    ("变频电源", "可调频电源", "核心词"),
    ("变频电源", "程控变频电源", "核心词"),
    ("变频变压器", "变频变压器电源", "核心词"),
    ("变频变压器", "变频变压器组", "核心词"),
    ("变频变压器", "50Hz转60Hz变压器", "核心词"),
    ("交流稳频稳压电源", "交流稳压电源", "核心词"),
    ("交流稳频稳压电源", "稳频稳压器", "核心词"),
    ("交流稳频稳压电源", "恒频稳压电源", "核心词"),
    ("岸电变频电源", "岸电箱", "核心词"),
    ("岸电变频电源", "船舶岸电电源", "核心词"),
    ("岸电变频电源", "码头岸电装置", "核心词"),
    ("岸电变频电源", "岸电变频器", "核心词"),
    ("无局放试验变频电源", "无局放电源", "核心词"),
    ("无局放试验变频电源", "局放试验电源", "核心词"),
    ("无局放试验变频电源", "局部放电试验电源", "核心词"),
    ("交流调频调压电源", "调频调压电源", "核心词"),
    ("交流调频调压电源", "调压调频电源", "核心词"),
    ("400Hz中频电源", "400Hz静变电源", "核心词"),
    ("400Hz中频电源", "中频静变电源", "核心词"),
    ("400Hz中频电源", "航空地面电源", "核心词"),
    ("400Hz中频电源", "115V400Hz电源", "核心词"),
    ("400Hz中频电源", "400Hz变频器", "核心词"),
]
CAPS = ["10kVA", "30kVA", "60kVA", "100kVA", "200kVA", "500kVA"]
KV = ["400V", "6kV", "10kV"]

# ---------------------------------------------------------------- 二、问题句
QUESTIONS = [
    ("60Hz电机接在50Hz电网上会怎样", "50Hz/60Hz转换电源"),
    ("50Hz设备能用60Hz电源供电吗", "50Hz/60Hz转换电源"),
    ("进口设备60Hz在国内50Hz电网怎么用", "50Hz/60Hz转换电源"),
    ("变频电源和变频器有什么区别", "变频电源"),
    ("变频电源能当UPS用吗", "变频电源"),
    ("变频电源输出频率怎么调", "变频电源"),
    ("变频电源带电机启动为什么会跳闸", "变频电源"),
    ("变频电源需要多大容量", "变频电源"),
    ("变频电源耗电量大吗", "变频电源"),
    ("变频电源噪音大正常吗", "变频电源"),
    ("变频电源输出电压不稳是什么原因", "变频电源"),
    ("变频电源可以长时间连续运行吗", "变频电源"),
    ("变频器能代替变频电源吗", "变频电源"),
    ("变频电源和稳压器都要买吗", "交流稳频稳压电源"),
    ("稳压电源和变频电源的区别在哪", "交流稳频稳压电源"),
    ("电压波动大用稳压器还是变频电源", "交流稳频稳压电源"),
    ("岸电电源和普通变频电源有什么区别", "岸电变频电源"),
    ("船舶靠港用岸电怎么接", "岸电变频电源"),
    ("岸电改造需要办什么手续", "岸电变频电源"),
    ("码头岸电为什么要变频", "岸电变频电源"),
    ("无局放电源是什么意思", "无局放试验变频电源"),
    ("局放试验为什么必须用无局放电源", "无局放试验变频电源"),
    ("无局放电源的局放量要求是多少", "无局放试验变频电源"),
    ("变频变压器和普通变压器有什么区别", "变频变压器"),
    ("变频变压器能改频率吗", "变频变压器"),
    ("变压器能50Hz转60Hz吗", "变频变压器"),
    ("400Hz电源能带50Hz设备吗", "400Hz中频电源"),
    ("400Hz电源用在什么地方", "400Hz中频电源"),
    ("飞机地面电源为什么用400Hz", "400Hz中频电源"),
    ("调频调压电源和变频电源是一样的吗", "交流调频调压电源"),
    ("变频电源出口需要什么认证", "变频电源"),
    ("变频电源价格为什么差别这么大", "变频电源"),
]
SIZING = ["5.5kW", "15kW", "30kW", "55kW", "75kW", "110kW", "160kW", "250kW"]
SIZE_TPL = [
    ("{kw}电机需要多大变频电源", "变频电源"),
    ("{kw}电机用变频电源怎么选容量", "变频电源"),
    ("{kw}电机启动电流多大变频电源能带", "变频电源"),
    ("{kw}负载配多大kVA变频电源", "变频电源"),
    ("{kw}加热负载选多大变频电源", "变频电源"),
]
SCENE_Q = [
    ("出口设备测试用什么电源", "50Hz/60Hz转换电源"),
    ("出口欧洲的设备怎么测试50Hz", "50Hz/60Hz转换电源"),
    ("出口美国设备怎么做60Hz老化", "50Hz/60Hz转换电源"),
    ("实验室需要可调频电源怎么选", "变频电源"),
    ("生产线老化测试电源怎么配", "变频电源"),
    ("电机对拖试验需要什么电源", "变频电源"),
    ("变压器感应耐压试验用什么电源", "变频电源"),
    ("UPS测试用什么电源模拟电网", "变频电源"),
    ("船厂修船需要岸电怎么办", "岸电变频电源"),
    ("内河码头岸电怎么配电源", "岸电变频电源"),
    ("军工厂房测试电源怎么选", "400Hz中频电源"),
    ("航空部件测试400Hz电源怎么配", "400Hz中频电源"),
]
PRICE_Q = [
    ("50kVA变频电源大概多少钱", "变频电源"),
    ("100kVA变频电源价格", "变频电源"),
    ("200kVA变频电源多少钱一台", "变频电源"),
    ("岸电电源一套多少钱", "岸电变频电源"),
    ("400Hz中频电源价格", "400Hz中频电源"),
    ("无局放电源报价", "无局放试验变频电源"),
    ("变频变压器价格怎么算", "变频变压器"),
    ("二手变频电源能买吗", "变频电源"),
]

# ---------------------------------------------------------------- 三、英文长尾
EN_WORDS = [
    ("frequency converter 60Hz to 50Hz", "核心词", "50Hz/60Hz转换电源"),
    ("50Hz to 60Hz frequency converter", "核心词", "50Hz/60Hz转换电源"),
    ("60Hz to 50Hz power converter for imported equipment", "应用场景长尾", "50Hz/60Hz转换电源"),
    ("380V 50Hz to 440V 60Hz converter", "规格参数长尾", "50Hz/60Hz转换电源"),
    ("100kVA frequency converter price", "价格询价长尾", "变频电源"),
    ("static frequency converter", "核心词", "变频电源"),
    ("variable frequency power supply", "核心词", "变频电源"),
    ("programmable AC power source", "核心词", "变频电源"),
    ("frequency converter vs VFD", "对比辨析长尾", "变频电源"),
    ("shore power converter", "核心词", "岸电变频电源"),
    ("shore power supply for ships", "应用场景长尾", "岸电变频电源"),
    ("6kV shore power converter", "规格参数长尾", "岸电变频电源"),
    ("400Hz ground power unit", "核心词", "400Hz中频电源"),
    ("400Hz static converter for aircraft", "应用场景长尾", "400Hz中频电源"),
    ("115V 400Hz power supply", "规格参数长尾", "400Hz中频电源"),
    ("frequency transformer 50Hz to 60Hz", "核心词", "变频变压器"),
    ("variable frequency transformer", "核心词", "变频变压器"),
    ("frequency voltage stabilizer", "核心词", "交流稳频稳压电源"),
    ("AC voltage stabilizer for factory", "应用场景长尾", "交流稳频稳压电源"),
    ("PD-free test power supply", "核心词", "无局放试验变频电源"),
    ("partial discharge test power source", "应用场景长尾", "无局放试验变频电源"),
    ("adjustable frequency voltage power supply", "核心词", "交流调频调压电源"),
    ("variable voltage variable frequency source", "核心词", "交流调频调压电源"),
    ("how to choose a frequency converter capacity", "疑问解答长尾", "变频电源"),
    ("what is the difference between frequency converter and VFD", "疑问解答长尾", "变频电源"),
]


def kwrec(it):
    return {"id": it["id"], "kw": it["kw"], "line": it["line"], "type": it["type"],
            "intent": it.get("intent", "选型采购"), "page": it.get("page", "/news/"),
            "pri": it.get("pri", "P1"), "pos": it.get("pos", "正文 H2")}


def main():
    kw_file = json.loads(KW_CN.read_text(encoding="utf-8"))
    kws = kw_file["items"]
    have = {k["kw"] for k in kws}
    news = load(OUT_CN)
    slugs = {a["slug"] for a in news}
    en_news = load(OUT_EN)
    en_slugs = {a["slug"] for a in en_news}
    en_have = {a["kw"] for a in en_news}
    try:
        en_have |= {k["kw"] for k in json.loads(K.KW_EN.read_text(encoding="utf-8"))["items"]}
    except Exception:
        pass

    cn_items, en_items = [], []
    # 别名 + 容量/电压组合
    n = 0
    for line, alias, typ in ALIAS:
        for cap in (KV if line == "岸电变频电源" else CAPS):
            n += 1
            cn_items.append({"id": "AL%04d" % n, "kw": f"{cap} {alias}", "type": typ,
                             "line": line, "page": "/products/", "pri": "P1"})
        n += 1
        cn_items.append({"id": "AL%04d" % n, "kw": alias, "type": typ,
                         "line": line, "page": "/products/", "pri": "P1"})
    # 问题句
    m = 0
    for kw, line in QUESTIONS:
        m += 1
        cn_items.append({"id": "QA%04d" % m, "kw": kw, "type": "疑问解答长尾",
                         "line": line, "page": "/news/faq/", "pri": "P1"})
    for kw, line in SIZE_TPL:
        for load_kw in SIZING:
            m += 1
            cn_items.append({"id": "QA%04d" % m, "kw": kw.format(kw=load_kw), "type": "疑问解答长尾",
                             "line": line, "page": "/news/faq/", "pri": "P1"})
    for kw, line in SCENE_Q + PRICE_Q:
        m += 1
        cn_items.append({"id": "QA%04d" % m, "kw": kw,
                         "type": "价格询价长尾" if kw in [x for x, _ in PRICE_Q] else "应用场景长尾",
                         "line": line, "page": "/news/", "pri": "P2"})

    for i, (kw, typ, line) in enumerate(EN_WORDS, 1):
        en_items.append({"id": "EN1%03d" % i, "kw": kw, "type": typ, "line": line, "page": "/en/news/", "pri": "P1"})

    # 日期回填：最近 40 天内铺开
    today = date.today()
    span = 40

    add_kw, add_cn, add_en = [], [], []
    idx = 0
    for it in cn_items:
        if it["kw"] in have:
            continue
        it["date"] = (today - timedelta(days=(len(cn_items) - 1 - idx) % span)).isoformat()
        idx += 1
        try:
            a = K.build_article(it)
        except Exception as e:      # noqa
            print("FAIL", it["id"], it["kw"], repr(e))
            continue
        if a["slug"] in slugs:
            continue
        slugs.add(a["slug"])
        add_cn.append(a)
        add_kw.append(kwrec(it))
        have.add(it["kw"])

    for it in en_items:
        if it["kw"] in en_have:
            continue
        it["date"] = (today - timedelta(days=(len(en_items) - 1 - (en_items.index(it))) % span)).isoformat()
        try:
            a = K.en_article(it)
        except Exception as e:      # noqa
            print("FAIL-EN", it["id"], it["kw"], repr(e))
            continue
        if a is None or a["slug"] in en_slugs:
            continue
        a["date"] = it["date"]
        en_slugs.add(a["slug"])
        add_en.append(a)
        add_kw.append(kwrec(it))
        have.add(it["kw"])

    kws.extend(add_kw)
    news.extend(add_cn)
    en_news.extend(add_en)
    KW_CN.write_text(json.dumps(kw_file, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_CN.write_text(json.dumps(news, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_EN.write_text(json.dumps(en_news, ensure_ascii=False, indent=1), encoding="utf-8")

    st = K.state()
    st["date"] = today.isoformat()
    st["cn_done"] = len(news)
    st["en_done"] = len(en_news)
    st["runs"] = st.get("runs", 0) + 1
    K.save_state(st)

    header = not K.LEDGER.exists()
    with K.LEDGER.open("a", encoding="utf-8") as f:
        if header:
            f.write("date\tid\tkw\ttype\tline\tslug\tchars\n")
        for a in add_cn + add_en:
            f.write(f"{a['date']}\t{a['kw_id']}\t{a['kw']}\t{a.get('type','')}\t{a.get('line','')}\t{a['slug']}\t{a.get('chars', a.get('words'))}\n")

    print(f"keywords +{len(add_kw)} total {len(kws)}; cn +{len(add_cn)} total {len(news)}; en +{len(add_en)} total {len(en_news)}")
    from collections import Counter
    print("cn types", Counter(a["type"] for a in add_cn).most_common())
    if add_cn:
        print("cn chars min/avg", min(a["chars"] for a in add_cn), sum(a["chars"] for a in add_cn) // len(add_cn))


if __name__ == "__main__":
    main()
