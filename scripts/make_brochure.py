#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成科嘉品牌产品样册 assets/brochure.pdf（A4，八条产品线参数表）。
内容源：content/data.py，不引用任何第三方品牌资料。
"""
import sys, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
import data as D

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, PageBreak, KeepTogether, Image, NextPageTemplate)

GREEN = colors.HexColor("#30a01a")
DARK = colors.HexColor("#1f2d18")
GREY = colors.HexColor("#5a6b52")
LIGHT = colors.HexColor("#f2f7ee")
ORANGE = colors.HexColor("#f39800")

# Noto CJK 是 CFF 轮廓，reportlab 无法嵌入；改用 PDF 内置中文 CID 字体（STSong-Light）
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
pdfmetrics.registerFontFamily("STSong-Light", normal="STSong-Light", bold="STSong-Light",
                              italic="STSong-Light", boldItalic="STSong-Light")
CJKF = "STSong-Light"

S = {
    "h1": ParagraphStyle("h1", fontName=CJKF, fontSize=26, leading=34, textColor=colors.white),
    "h2": ParagraphStyle("h2", fontName=CJKF, fontSize=17, leading=24, textColor=GREEN, spaceAfter=6),
    "h3": ParagraphStyle("h3", fontName=CJKF, fontSize=13, leading=19, textColor=DARK, spaceBefore=8, spaceAfter=4),
    "p": ParagraphStyle("p", fontName=CJKF, fontSize=9.6, leading=16, textColor=DARK),
    "p2": ParagraphStyle("p2", fontName=CJKF, fontSize=9, leading=15, textColor=GREY),
    "li": ParagraphStyle("li", fontName=CJKF, fontSize=9.4, leading=15, textColor=DARK, leftIndent=10),
    "cap": ParagraphStyle("cap", fontName=CJKF, fontSize=8, leading=12, textColor=GREY),
    "cover_sub": ParagraphStyle("cs", fontName=CJKF, fontSize=11, leading=20, textColor=colors.white),
    "cell": ParagraphStyle("cell", fontName=CJKF, fontSize=8.6, leading=12.5, textColor=DARK),
    "cellb": ParagraphStyle("cellb", fontName=CJKF, fontSize=8.6, leading=12.5, textColor=DARK),
}

C = D.COMPANY if hasattr(D, "COMPANY") else {"phone": "15820090586", "email": "15820090586@163.com"}
PHONE = C.get("phone", "15820090586")
EMAIL = C.get("email", "15820090586@163.com")
ADDR = C.get("addr", "山东省济南市章丘区世纪大道1617号")


def spec_table(p):
    rows = [[Paragraph("项目", S["cellb"]), Paragraph("参数", S["cellb"])]]
    for k, v in D.SPECS.get(p["slug"], []):
        rows.append([Paragraph(k, S["cellb"]), Paragraph(v, S["cell"])])
    t = Table(rows, colWidths=[38 * mm, 132 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d8bf")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    return t


def cover_page(canv, doc):
    canv.saveState()
    canv.setFillColor(GREEN)
    canv.rect(0, 0, A4[0], A4[1], stroke=0, fill=1)
    canv.setFillColor(colors.HexColor("#26890f"))
    canv.rect(0, 0, A4[0], 320, stroke=0, fill=1)
    canv.setFillColor(colors.white)
    canv.setFont(CJKF, 40)
    canv.drawString(22 * mm, A4[1] - 105 * mm, "科嘉电气")
    canv.setFont(CJKF, 15)
    canv.drawString(22 * mm, A4[1] - 120 * mm, "KEJIA ELECTRIC  ｜  变频电源与频率转换电源制造商")
    canv.setStrokeColor(ORANGE)
    canv.setLineWidth(3)
    canv.line(22 * mm, A4[1] - 128 * mm, 70 * mm, A4[1] - 128 * mm)
    canv.restoreState()


def body_page(canv, doc):
    canv.saveState()
    canv.setFillColor(GREEN)
    canv.rect(0, A4[1] - 16 * mm, A4[0], 16 * mm, stroke=0, fill=1)
    canv.setFillColor(colors.white)
    canv.setFont(CJKF, 10)
    canv.drawString(20 * mm, A4[1] - 10.5 * mm, "山东科嘉电气有限公司")
    canv.setFont(CJKF, 8)
    canv.drawRightString(A4[0] - 20 * mm, A4[1] - 10.5 * mm, "产品样册 2026")
    canv.setFillColor(GREY)
    canv.setFont(CJKF, 7.6)
    canv.drawString(20 * mm, 12 * mm, f"{ADDR}   电话 {PHONE}   邮箱 {EMAIL}    www.kjpwr.com")
    canv.drawRightString(A4[0] - 20 * mm, 12 * mm, f"第 {doc.page} 页")
    canv.setStrokeColor(colors.HexColor("#d8e4d0"))
    canv.line(20 * mm, 16 * mm, A4[0] - 20 * mm, 16 * mm)
    canv.restoreState()


def build():
    out = ROOT / "assets" / "brochure.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(out), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=22 * mm, bottomMargin=22 * mm,
                          title="山东科嘉电气产品样册 2026", author="山东科嘉电气有限公司")
    f = Frame(20 * mm, 22 * mm, A4[0] - 40 * mm, A4[1] - 44 * mm, id="n")
    doc.addPageTemplates([PageTemplate(id="cover", frames=[f], onPage=cover_page),
                          PageTemplate(id="body", frames=[f], onPage=body_page)])

    st = []
    st.append(NextPageTemplate("body"))
    # —— 封面
    st.append(Spacer(1, 118 * mm))
    st.append(Paragraph("产品样册", ParagraphStyle("cv", fontName=CJKF, fontSize=30, leading=40, textColor=colors.white)))
    st.append(Spacer(1, 6 * mm))
    st.append(Paragraph("50Hz/60Hz 转换电源  ｜  变频变压器  ｜  变频电源  ｜  稳频稳压电源<br/>"
                        "岸电变频电源  ｜  无局放试验变频电源  ｜  调频调压电源  ｜  400Hz 中频电源",
                        S["cover_sub"]))
    st.append(Spacer(1, 14 * mm))
    st.append(Paragraph("5kVA～2000kVA　按工况选型与定制", ParagraphStyle("cv2", fontName=CJKF, fontSize=12, textColor=colors.white)))
    st.append(Spacer(1, 30 * mm))
    st.append(Paragraph("山东科嘉电气有限公司<br/>" + ADDR, ParagraphStyle("cv3", fontName=CJKF, fontSize=10.5, leading=17, textColor=colors.white)))
    st.append(PageBreak())

    # —— 公司简介
    ab = D.ABOUT
    st.append(Paragraph("公司简介", S["h2"]))
    st.append(Paragraph(ab["intro"], S["p"]))
    st.append(Spacer(1, 3 * mm))
    st.append(Paragraph(ab["p2"], S["p"]))
    st.append(Spacer(1, 5 * mm))
    grid = [[Paragraph(f"<b>{a}</b>", S["cell"]), Paragraph(b, S["cell"])] for a, b in ab["points"]]
    t = Table(grid, colWidths=[40 * mm, 130 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#d8e4d0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    st.append(t)

    st.append(Spacer(1, 8 * mm))
    st.append(Paragraph("产品线总览", S["h2"]))
    rows = [[Paragraph("序号", S["cellb"]), Paragraph("产品线", S["cellb"]),
             Paragraph("系列", S["cellb"]), Paragraph("典型容量", S["cellb"])]]
    for i, p in enumerate(D.PRODUCTS, 1):
        cap = dict(D.SPECS.get(p["slug"], [])).get("容量范围", "—")
        rows.append([Paragraph(str(i), S["cell"]), Paragraph(p["name"], S["cell"]),
                     Paragraph(p.get("series", "—"), S["cell"]), Paragraph(cap, S["cell"])])
    t2 = Table(rows, colWidths=[12 * mm, 46 * mm, 30 * mm, 82 * mm], hAlign="LEFT")
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d8bf")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    st.append(t2)

    # —— 每条产品线一页
    for p in D.PRODUCTS:
        st.append(PageBreak())
        st.append(Paragraph(f"{p['name']}", S["h2"]))
        st.append(Paragraph(p.get("tagline", ""), ParagraphStyle("tg", fontName=CJKF, fontSize=9.5, leading=15, textColor=GREY)))
        st.append(Spacer(1, 3 * mm))
        _intro = p.get("intro", "")
        _paras = list(_intro) if isinstance(_intro, (list, tuple)) else str(_intro).split("\n")
        for para in _paras:
            if para.strip():
                st.append(Paragraph(para.strip(), S["p"]))
                st.append(Spacer(1, 2 * mm))
        if p.get("highlights"):
            st.append(Paragraph("产品特点", S["h3"]))
            for h in p["highlights"]:
                txt = h if isinstance(h, str) else "：".join(h)
                st.append(Paragraph("｜ " + txt, S["li"]))
        if p.get("apps"):
            st.append(Paragraph("典型应用", S["h3"]))
            st.append(Paragraph("；".join(p["apps"]) + "。", S["p"]))
        st.append(Spacer(1, 3 * mm))
        st.append(Paragraph("技术参数", S["h3"]))
        st.append(spec_table(p))
        st.append(Spacer(1, 2 * mm))
        st.append(Paragraph("注：以上为标准机型参数，非标电压、频率、容量与接口可按项目定制，以技术协议为准。", S["cap"]))

    # —— 应用与联系
    st.append(PageBreak())
    st.append(Paragraph("解决方案与典型应用", S["h2"]))
    for s in D.SOLUTIONS:
        st.append(Paragraph(f"<b>{s['name']}</b>", S["li"]))
        st.append(Paragraph(s.get("summary", s.get("desc", "")), S["p2"]))
        st.append(Spacer(1, 2.5 * mm))
    st.append(Spacer(1, 4 * mm))
    st.append(Paragraph("订购与联系", S["h2"]))
    st.append(Paragraph(
        "订购流程：提交设备清单与工况 → 选型核算并出具配置清单 → 签订合同与技术协议 → 生产与节点反馈 → "
        "出厂带载测试 → 包装发运 → 安装调试指导 → 验收与售后。", S["p"]))
    st.append(Spacer(1, 3 * mm))
    info = [[Paragraph("公司名称", S["cellb"]), Paragraph("山东科嘉电气有限公司", S["cell"])],
            [Paragraph("地址", S["cellb"]), Paragraph(ADDR, S["cell"])],
            [Paragraph("电话 / 微信", S["cellb"]), Paragraph(PHONE, S["cell"])],
            [Paragraph("邮箱", S["cellb"]), Paragraph(EMAIL, S["cell"])],
            [Paragraph("官网", S["cellb"]), Paragraph("www.kjpwr.com", S["cell"])]]
    t3 = Table(info, colWidths=[32 * mm, 138 * mm], hAlign="LEFT")
    t3.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d8bf")),
        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    st.append(t3)
    st.append(Spacer(1, 4 * mm))
    st.append(Paragraph("本样册参数以随机技术文件与技术协议为准；科嘉电气保留因产品升级调整参数的权利。", S["cap"]))

    doc.build(st)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    build()
