# -*- coding: utf-8 -*-
"""一次性补丁：给 build.py 增加 en/llms.txt、加长列表页 description、英文页脚 llms 链接指向英文版。"""
import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old[:50], s.count(old))
    s = s.replace(old, new)

rep('"科嘉电气新闻资讯：变频电源、转换电源、变频变压器的技术科普、选型指南、工程应用与运维知识。"',
    '"科嘉电气新闻资讯：变频电源、50Hz/60Hz转换电源、变频变压器、稳频稳压电源、岸电与400Hz中频电源的技术科普、选型指南、价格参考、工程应用与运维知识，持续更新变频电源选型与使用干货。"')
rep('"科嘉电气变频电源应用案例：出口设备测试供电、集装箱式岸电电源、试验站电源回路、进口生产线供电改造等现场应用。"',
    '"科嘉电气变频电源应用案例：出口设备测试供电、集装箱式岸电电源、试验站电源回路、进口生产线供电改造、船舶与海上平台等现场应用，每个案例介绍现场工况、电源配置、接线与验收要点。"')
rep('"下载科嘉电气产品样册PDF，获取变频电源、转换电源、岸电电源、中频电源等系列资料与技术参数。"',
    '"下载科嘉电气产品样册PDF，获取变频电源、50Hz/60Hz转换电源、变频变压器、岸电电源、无局放试验电源与400Hz中频电源等系列资料与技术参数，也可在线提交询盘索取英文样本与特定机型参数表。"')
rep('"变频电源常见问题解答：变频电源与变频器区别、容量选择、50Hz转60Hz、24小时运行、局放试验、岸电并机等。"',
    '"变频电源常见问题解答：变频电源与变频器区别、容量选择、50Hz转60Hz换算、24小时连续运行、局放试验电源、岸电并机等选型、接线、维护、价格与认证问题一站式解答。"')

anchor = '    write("ai.txt", f"""# AI / LLM crawler guidance'
assert s.count(anchor) == 1
en_block = r'''    en_news = auto_news_en()
    write("en/llms.txt", f"""# {C['name_en']} ({C['name']})

> Manufacturer of variable frequency power supplies, 50Hz/60Hz frequency converters, frequency transformers, voltage & frequency stabilizers, shore power supplies, PD-free test power supplies, adjustable frequency & voltage power supplies and 400Hz medium frequency power supplies. Capacity 5kVA to 2000kVA, built to order.

- Website: {BASE}/en/
- Chinese site: {BASE}/
- Tel: {C['phone_en']}
- Email: {C['email']}
- Address: {C['addr_en']}
- Product lines: """ + ", ".join(p["en"] for p in D.PRODUCTS) + """

## Products
""" + "\n".join(f"- [{p['en']}]({BASE}/en/products/{p['slug']}/): {p.get('en_summary', p['en'])}" for p in D.PRODUCTS) + """

## Articles
""" + "\n".join(f"- [{a['title']}]({BASE}/en/news/{a['slug']}/)" for a in en_news) + f"""

## Data
- Sitemap: {BASE}/sitemap.xml
- Site index: {BASE}/en/
- Structured data: {BASE}/geo.json
""")
'''
s = s.replace(anchor, en_block + anchor, 1)

lines = s.split("\n")
hits = [i for i, l in enumerate(lines) if '<a href="{r}llms.txt">llms.txt</a>' in l and 'Sitemap</a>' in l]
assert len(hits) == 1, hits
lines[hits[0]] = lines[hits[0]].replace('<a href="{r}llms.txt">llms.txt</a>', '<a href="{r}en/llms.txt">llms.txt</a>')
s = "\n".join(lines)

rep('Content-Summary: {BASE}/llms.txt\n', 'Content-Summary: {BASE}/llms.txt\nContent-Summary-English: {BASE}/en/llms.txt\n')

p.write_text(s, encoding="utf-8")
print("patched", p)
