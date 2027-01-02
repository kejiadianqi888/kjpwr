# -*- coding: utf-8 -*-
"""静态站生成器：python scripts/build.py → dist/"""
import json, html, shutil, sys, hashlib
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
sys.path.insert(0, str(ROOT / "scripts"))
import data as D  # noqa
from product_aliases import ALIASES, ALIASES_EN  # noqa

# 产品词落地页（由扩词库诊断出的产品词生成，见 data/product_variants.json）
VARIANTS = []
try:
    VARIANTS = json.loads((ROOT / "data" / "product_variants.json").read_text(encoding="utf-8"))
except Exception:
    VARIANTS = []
VARIANT_BY_SLUG = {v["slug"]: v for v in VARIANTS}

# 英文叫法落地页（425 个中文称呼词按英文叫法聚合，见 data/en_variants.json）
EN_VARIANTS = []
try:
    EN_VARIANTS = json.loads((ROOT / "data" / "en_variants.json").read_text(encoding="utf-8"))
except Exception:
    EN_VARIANTS = []

# 别名词 → 已有「术语与选型」文章，用于产品页内链
ALIAS_ART = {}
try:
    for _a in json.loads((ROOT / "data" / "auto_news.json").read_text(encoding="utf-8")):
        if _a.get("cat") == "术语与选型" and _a.get("line") and _a.get("kw"):
            ALIAS_ART.setdefault((_a["line"], _a["kw"]), _a["slug"])
except Exception:
    pass
import tpl  # noqa  shhgdq 版式模板（CSS / 六大板块导航 / 页脚）

OUT = ROOT / "dist"
C = D.COMPANY
BASE = C["base"]
BRAND = C["brand"]
TODAY = date.today().isoformat()
INDEXNOW_KEY = "kjpwrindexnow20261228a1b2c3d4e5f6"
PAGES = []  # registry: dict(lang, path, loc, lastmod, pr, kind)

SPEC_TERMS = [("风扇强制风冷", "Forced air cooling"), ("三相四线+PE", "3-phase 4-wire + PE"), ("单相两线+PE", "1-phase 2-wire + PE"),
              ("三相四线", "3-phase 4-wire"), ("干式隔离", "Dry-type isolation"), ("按技术协议为准", "per technical agreement"),
              ("可定制", "customizable"), ("选配", "optional"), ("定制", "customized")]


def tr(v):
    for a, b in SPEC_TERMS:
        v = v.replace(a, b)
    return v


def esc(s):
    return html.escape(str(s), quote=True)


def write(path, text):
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def rel(path):
    """root prefix for a page path like 'products/x/' or '' """
    d = len([x for x in path.strip("/").split("/") if x])
    return "../" * d


def loc(lang, path):
    p = path.strip("/")
    if lang == "en":
        p = ("en/" + p).strip("/") if not p.startswith("en") else p
    return BASE + "/" + (p + "/" if p else "")


def reg(lang, path, lastmod=TODAY, pr="0.6", kind="page", title=""):
    p = path.strip("/")
    if lang == "en" and not p.startswith("en"):
        p = ("en/" + p).strip("/")
    PAGES.append(dict(lang=lang, path=p, loc=BASE + "/" + (p + "/" if p else ""), lastmod=lastmod, pr=pr, kind=kind, title=title))


CSS = """
:root{--b:#0b3f8f;--b2:#0a57c2;--acc:#e8661c;--ink:#17212f;--mut:#5a6a80;--line:#dfe7f2;--bg:#f4f7fb}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:15px/1.75 "Microsoft YaHei","PingFang SC","Noto Sans CJK SC",Arial,sans-serif;color:var(--ink);background:#fff}
a{color:inherit;text-decoration:none}img{max-width:100%;display:block}
.wrap{max-width:1200px;margin:0 auto;padding:0 20px}
.topbar{background:#0a2f6b;color:#cfe0f7;font-size:13px;padding:6px 0}
.topbar .wrap{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
.topbar a{color:#fff}.lang a{color:#cfe0f7;margin-left:8px}.lang a.on{color:#fff;font-weight:700}
header.hd{position:sticky;top:0;z-index:50;background:#fff;box-shadow:0 2px 14px rgba(11,63,143,.09)}
.hd .wrap{display:flex;align-items:center;gap:18px;height:74px}
.logo img{height:40px;width:auto}
.nav{display:flex;gap:4px;margin-left:auto;flex-wrap:wrap}
.nav a{padding:8px 12px;border-radius:6px;font-size:15px;color:#22324a;white-space:nowrap}
.nav a:hover,.nav a.on{background:#eaf1fb;color:var(--b);font-weight:700}
.btn{display:inline-block;padding:10px 22px;border-radius:8px;background:var(--acc);color:#fff;font-weight:700;border:0;cursor:pointer;font-size:15px;text-align:center}
.btn.b{background:var(--b)}.btn.gh{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.7)}
.btn:hover{filter:brightness(1.08)}
.menu-btn{display:none;margin-left:auto;font-size:26px;background:none;border:0;color:var(--b);cursor:pointer}
.banner{position:relative;background:#0b2f66 center/cover no-repeat;color:#fff;padding:64px 0 52px}
.banner:before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,28,66,.92) 0%,rgba(8,40,94,.78) 55%,rgba(8,40,94,.35) 100%)}
.banner .wrap{position:relative}
.banner .crumb{font-size:13px;color:#b9d0ee;margin-bottom:8px}
.banner h1{margin:0 0 8px;font-size:32px;line-height:1.35}
.banner p{margin:0;color:#d6e4f8;max-width:760px}
.home-hero{padding:92px 0 84px}.home-hero h1{font-size:42px;max-width:780px}
.home-hero .sub{font-size:17px;margin:14px 0 26px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.chips a,.tags span{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.3);color:#fff;padding:4px 12px;border-radius:20px;font-size:13px}
.sec{padding:56px 0}.sec.alt{background:var(--bg)}
.sh{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;margin-bottom:26px;flex-wrap:wrap}
.sh h2{margin:0;font-size:26px;color:#10254a}.sh h2 small{display:block;font-size:13px;color:var(--mut);font-weight:400;letter-spacing:1px;text-transform:uppercase}
.sh a.more{color:var(--b);font-weight:700}
.grid{display:grid;gap:20px}.g4{grid-template-columns:repeat(4,1fr)}.g3{grid-template-columns:repeat(3,1fr)}.g2{grid-template-columns:repeat(2,1fr)}
.card{border:1px solid var(--line);border-radius:12px;background:#fff;overflow:hidden;display:flex;flex-direction:column;transition:.2s}
.card:hover{box-shadow:0 10px 28px rgba(11,63,143,.12);transform:translateY(-2px);border-color:#bcd2f0}
.card .ph{background:#f2f6fc;aspect-ratio:4/3;display:flex;align-items:center;justify-content:center}
.card .ph img{width:100%;height:100%;object-fit:cover}
.card .bd{padding:16px 18px 18px;flex:1;display:flex;flex-direction:column}
.card h3{margin:0 0 6px;font-size:18px;color:#11264a}
.card p{margin:0 0 10px;color:var(--mut);font-size:13.5px;flex:1}
.card .k{font-size:12px;color:#8a9ab0;margin-bottom:6px}
.card .go{color:var(--b);font-weight:700;font-size:14px}
.prose p{margin:0 0 16px;font-size:15.5px;color:#28364a}
.two{display:grid;grid-template-columns:1.05fr 1fr;gap:34px;align-items:center}
.pt{width:100%;border-collapse:collapse;font-size:14px;margin:14px 0 8px}
.pt th,.pt td{border:1px solid #d9e3f1;padding:10px 12px;text-align:left;vertical-align:top}
.pt th{background:#eef4fc;color:#16315e;width:26%;font-weight:700}
.pt tr:nth-child(even) td{background:#fafcff}
.note{font-size:13px;color:var(--mut)}
.gal{display:grid;grid-template-columns:80px 1fr;gap:12px}
.gal .thumbs{display:flex;flex-direction:column;gap:10px}
.gal .thumbs img{border:1px solid var(--line);border-radius:8px;cursor:pointer;background:#f2f6fc}
.gal .main img{border:1px solid var(--line);border-radius:12px;width:100%}
.pinfo h2{margin:0 0 6px;font-size:26px;color:#10254a}
.pinfo .tag{color:var(--mut);margin:0 0 14px}
.kv{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:16px 0}
.kv div{background:var(--bg);border-radius:10px;padding:10px 14px}
.kv b{display:block;color:var(--b);font-size:13px}.kv span{font-size:14px}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
.hl{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.hl div{background:var(--bg);border-left:3px solid var(--b2);border-radius:6px;padding:12px 14px;font-size:14px}
details.fq{border:1px solid var(--line);border-radius:10px;margin-bottom:10px;background:#fff}
details.fq summary{cursor:pointer;padding:14px 18px;font-weight:700;color:#14294e;list-style:none;position:relative}
details.fq summary:after{content:"+";position:absolute;right:16px;top:11px;color:var(--b2);font-size:20px}
details.fq[open] summary:after{content:"–"}
details.fq .a{padding:0 18px 16px;color:#31435c}
.fq-list{max-width:920px}
.steps{counter-reset:s;list-style:none;padding:0;margin:0}
.steps li{counter-increment:s;position:relative;padding:12px 0 12px 52px;border-bottom:1px dashed var(--line)}
.steps li:before{content:counter(s);position:absolute;left:0;top:12px;width:32px;height:32px;border-radius:50%;background:var(--b);color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:14px}
.ul{list-style:none;padding:0;margin:0}.ul li{padding:8px 0 8px 26px;position:relative;border-bottom:1px dashed var(--line)}
.ul li:before{content:"";position:absolute;left:4px;top:17px;width:8px;height:8px;background:var(--b2);border-radius:2px;transform:rotate(45deg)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;text-align:center}
.stats div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:22px 10px}
.stats b{display:block;font-size:30px;color:var(--b)}
.stats span{font-size:13.5px;color:var(--mut)}
.cta{background:linear-gradient(100deg,#0b3f8f,#0a57c2);color:#fff;border-radius:14px;padding:30px 34px;display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
.cta h3{margin:0 0 4px;font-size:22px}.cta p{margin:0;color:#d5e5fb}
form.iq{display:grid;grid-template-columns:1fr 1fr;gap:12px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px}
form.iq .full{grid-column:1/-1}
form.iq label{font-size:13px;color:#3b4d66;display:block;margin-bottom:4px}
form.iq input,form.iq select,form.iq textarea{width:100%;border:1px solid #cfdcee;border-radius:8px;padding:10px 12px;font:inherit;background:#fbfdff}
form.iq textarea{min-height:96px}
form.iq .msg{grid-column:1/-1;font-size:14px;color:#1a7f37;min-height:20px}
.art{max-width:820px;margin:0 auto}.art h1{font-size:30px;margin:0 0 10px;color:#10254a}
.meta{color:var(--mut);font-size:13px;margin-bottom:22px}
.tags{display:flex;gap:8px;flex-wrap:wrap}.tags span{background:#eaf1fb;border-color:#c9dbf5;color:var(--b)}
.caseimg{border-radius:12px;overflow:hidden;border:1px solid var(--line)}
.caseimg img{width:100%;height:100%;object-fit:cover;aspect-ratio:16/10}
footer.ft{background:#0a2554;color:#b9cbe4;margin-top:20px;font-size:13.5px}
.ft .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr 1.2fr;gap:28px;padding:46px 0 30px}
.ft h4{color:#fff;margin:0 0 12px;font-size:15px}.ft a{color:#b9cbe4}.ft a:hover{color:#fff}
.ft .qr{width:108px;border-radius:8px;background:#fff;padding:4px}
.ft .bot{border-top:1px solid rgba(255,255,255,.12);padding:14px 0;color:#8fa8c8;font-size:12.5px}
.ft .idx{display:flex;flex-wrap:wrap;gap:6px 14px;padding-bottom:14px}
.pager{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.pager a{padding:6px 12px;border:1px solid var(--line);border-radius:6px}
.pager a.on{background:var(--b);color:#fff;border-color:var(--b)}
.kf{position:fixed;right:18px;bottom:22px;z-index:60;display:flex;flex-direction:column;gap:8px;align-items:flex-end}
.kf button,.kf a.k{width:48px;height:48px;border-radius:50%;background:var(--b);color:#fff;border:0;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;box-shadow:0 6px 18px rgba(11,63,143,.35);line-height:1.15;text-align:center}
.kf a.k.acc{background:var(--acc)}
.kf .panel{display:none;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;box-shadow:0 10px 30px rgba(0,0,0,.15);width:210px;text-align:center}
.kf .panel.on{display:block}
.kf .panel b{color:var(--b)}.kf .panel img{width:160px;margin:8px auto}
.crumb2{font-size:13px;color:var(--mut);margin:0 0 14px}
.tbl-wrap{overflow-x:auto}
@media(max-width:960px){.g4{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}
.ft .cols{grid-template-columns:1fr 1fr}.stats{grid-template-columns:repeat(2,1fr)}.hl{grid-template-columns:1fr}
.hd .wrap{height:64px}.menu-btn{display:block}.nav{display:none;position:absolute;top:64px;left:0;right:0;background:#fff;flex-direction:column;padding:10px 16px;box-shadow:0 12px 20px rgba(0,0,0,.08)}
.nav.on{display:flex}.nav a{padding:12px 6px;border-bottom:1px solid var(--line)}.home-hero{padding:56px 0}.home-hero h1{font-size:30px}.banner h1{font-size:24px}}
@media(max-width:600px){.g4,.g3,.g2{grid-template-columns:1fr}.ft .cols{grid-template-columns:1fr}form.iq{grid-template-columns:1fr}.gal{grid-template-columns:1fr}.gal .thumbs{flex-direction:row}
.topbar{font-size:12px}.topbar .wrap{display:block}.topbar a{display:inline-block;margin-right:12px}.topbar div:first-child a:last-child{display:none}
header.hd .wrap>.btn{display:none}.logo img{height:34px}.home-hero h1{font-size:26px}.banner{padding:40px 0 34px}.sec{padding:36px 0}}
"""

JS = """
document.addEventListener('click',function(e){
 var t=e.target.closest('[data-nav]');if(t){document.getElementById('nav').classList.toggle('on');}
 var sw=e.target.closest('[data-lang]');if(sw){document.cookie='lang='+sw.dataset.lang+';path=/;max-age=31536000';}
 var pv=e.target.closest('[data-panel]');if(pv){document.getElementById('kfpanel').classList.toggle('on');}
 var up=e.target.closest('[data-top]');if(up){window.scrollTo({top:0,behavior:'smooth'});}
 var th=e.target.closest('.thumbs img');if(th){var m=document.getElementById('mainimg');if(m)m.src=th.dataset.big||th.src;}
});
document.querySelectorAll('form.js-iq').forEach(function(f){
 f.addEventListener('submit',function(ev){
  ev.preventDefault();var m=f.querySelector('.msg');m.textContent='正在提交…';
  var sp=f.querySelector('[name=来源页面]');if(sp)sp.value=location.href;
  var data=new FormData(f);
  fetch('https://formsubmit.co/ajax/15820090586@163.com',{method:'POST',headers:{'Accept':'application/json'},body:data})
   .then(function(r){return r.json()}).then(function(r){m.style.color='#1a7f37';m.textContent='提交成功，我们会尽快与您联系。';f.reset();})
   .catch(function(){m.style.color='#b42318';m.textContent='在线提交失败，请直接致电 15820090586 或发邮件 15820090586@163.com。';});
 });
});
"""

FLOAT = """
<div class="kf">
 <div class="panel" id="kfpanel"><b>微信咨询</b><img src="{r}img/qr-wechat.png" alt="科嘉电气微信二维码" loading="lazy"><div>电话 {phone}</div><div>微信 {wechat}</div></div>
 <button data-panel title="微信咨询">微信</button>
 <a class="k acc" href="tel:{phone}" title="拨打电话">电话</a>
 <button data-top title="回到顶部">顶部</button>
</div>"""


def header(lang, path):
    """统一走 shhgdq 版式：浅色顶栏 + 固定头部 + 六大板块下拉导航"""
    return tpl.header(lang, path, C, D)


def _legacy_header(lang, path):
    r = rel(path if lang == "zh" else ("en/" + path if not path.startswith("en") else path))
    ah = (lambda p: r + p) if lang == "zh" else (lambda p: r + "en/" + p)
    home = r + ("" if lang == "zh" else "en/")
    if lang == "zh":
        items = [("首页", ""), ("产品中心", "products/"), ("解决方案", "solutions/"), ("应用行业", "industries/"), ("新闻资讯", "news/"), ("应用案例", "cases/"), ("资料下载", "downloads/"), ("关于我们", "about/"), ("联系我们", "contact/")]
        cur = path.strip("/")
        def on(u):
            c = cur.split("/")[0] if cur else ""
            return " class=\"on\"" if (u.strip("/").split("/")[0] if u else "") == c else ""
        nav = "".join(f'<a href="{r}{u}"{on(u)}>{n}</a>' for n, u in items)
        top = f'<a href="tel:{C["phone"]}">服务热线：{C["phone"]}</a><a href="mailto:{C["email"]}">{C["email"]}</a>'
        langsw = f'<a class="on" href="javascript:;" data-lang="zh">中文</a><a href="{r}en/" data-lang="en">EN</a>'
        logo = f'<a href="{home}"><img src="{r}img/logo.png" alt="科嘉电气 KEJIA"></a>'
        cta = f'<a class="btn" href="{r}contact/">获取报价</a>'
    else:
        items = [("Home", ""), ("Products", "products/"), ("About", "about/"), ("Contact", "contact/")]
        cur = path.strip("/").replace("en/", "", 1)
        def on(u):
            c = cur.split("/")[0] if cur else ""
            return " class=\"on\"" if (u.strip("/").split("/")[0] if u else "") == c else ""
        nav = "".join(f'<a href="{ah(u)}"{on(u)}>{n}</a>' for n, u in items)
        top = f'<a href="tel:{C["phone_en"]}">Tel: {C["phone_en"]}</a><a href="mailto:{C["email"]}">{C["email"]}</a>'
        langsw = f'<a href="{r}" data-lang="zh">中文</a><a class="on" href="javascript:;" data-lang="en">EN</a>'
        logo = f'<a href="{home}"><img src="{r}img/logo.png" alt="KEJIA Electric"></a>'
        cta = f'<a class="btn" href="{ah("contact/")}">Get a Quote</a>'
    return f'''<div class="topbar"><div class="wrap"><div>{top}</div><div class="lang">{langsw}</div></div></div>
<header class="hd"><div class="wrap">{logo}<button class="menu-btn" data-nav>☰</button><nav class="nav" id="nav">{nav}</nav>{cta}</div></header>'''


def footer(lang, path):
    """统一走 shhgdq 版式页脚（含数据索引、二维码客服浮窗）"""
    return tpl.footer(lang, path, C, D)


def _legacy_footer(lang, path):
    r = rel(path if lang == "zh" else ("en/" + path if not path.startswith("en") else path))
    home = r + ("" if lang == "zh" else "en/")
    if lang == "zh":
        cols = f'''<div><h4>{C["name"]}</h4><p>{C["addr"]}</p><p>电话：{C["phone"]}　微信：{C["wechat"]}</p><p>邮箱：{C["email"]}</p><p>WhatsApp：{C["whatsapp"]}</p></div>
<div><h4>产品中心</h4>{''.join(f'<div><a href="{r}products/{p["slug"]}/">{p["name"]}</a></div>' for p in D.PRODUCTS)}</div>
<div><h4>快速导航</h4><div><a href="{r}products/">产品中心</a></div><div><a href="{r}solutions/">解决方案</a></div><div><a href="{r}industries/">应用行业</a></div><div><a href="{r}news/">新闻资讯</a></div><div><a href="{r}cases/">应用案例</a></div><div><a href="{r}downloads/">资料下载</a></div><div><a href="{r}about/">关于我们</a></div><div><a href="{r}contact/">联系我们</a></div></div>
<div><h4>微信咨询</h4><img class="qr" src="{r}img/qr-wechat.png" alt="微信二维码"><p>扫码添加微信，获取选型建议与技术资料</p><p><a href="{r}assets/brochure.pdf">产品样册下载（PDF）</a></p></div>'''
        idx = f'<a href="{r}sitemap/">网站地图</a><a href="{r}sitemap.xml">sitemap.xml</a><a href="{r}llms.txt">llms.txt</a><a href="{r}ai.txt">ai.txt</a><a href="{r}geo.json">geo.json</a><a href="{r}robots.txt">robots.txt</a>'
        bot = f'© 2026 {C["name"]} 版权所有　地址：{C["addr"]}　电话：{C["phone"]}　邮箱：{C["email"]}'
    else:
        cols = f'''<div><h4>{C["name_en"]}</h4><p>{C["addr_en"]}</p><p>Tel: {C["phone_en"]}　WeChat: {C["wechat"]}</p><p>Email: {C["email"]}</p><p>WhatsApp: {C["whatsapp"]}</p></div>
<div><h4>Products</h4>{''.join(f'<div><a href="{r}en/products/{p["slug"]}/">{p["en"]}</a></div>' for p in D.PRODUCTS)}</div>
<div><h4>Quick Links</h4><div><a href="{r}en/products/">Products</a></div><div><a href="{r}en/about/">About Us</a></div><div><a href="{r}en/contact/">Contact</a></div><div><a href="{r}en/">Home</a></div></div>
<div><h4>Contact</h4><img class="qr" src="{r}img/qr-wechat.png" alt="WeChat QR"><p>Scan WeChat for selection advice</p><p><a href="{r}assets/brochure.pdf">Product Catalog (PDF)</a></p></div>'''
        idx = f'<a href="{r}sitemap/">Sitemap</a><a href="{r}sitemap.xml">sitemap.xml</a><a href="{r}en/llms.txt">llms.txt</a><a href="{r}ai.txt">ai.txt</a><a href="{r}geo.json">geo.json</a>'
        bot = f'© 2026 {C["name_en"]}　Tel: {C["phone_en"]}　Email: {C["email"]}'
    return f'''<footer class="ft"><div class="wrap"><div class="cols">{cols}</div><div class="idx"><b>数据索引：</b>{idx}</div><div class="bot">{bot}</div></div></footer>''' + FLOAT.format(r=r, phone=C["phone"], wechat=C["wechat"])


def layout(lang, path, title, desc, kws, body, banner=None, h1="", sub="", crumbs=None, jsonld=None, extra_head=""):
    r = rel(path if lang == "zh" else ("en/" + path if not path.startswith("en") else path))
    full = path.strip("/")
    if lang == "en" and not full.startswith("en"):
        full = ("en/" + full).strip("/")
    canon = BASE + "/" + (full + "/" if full else "")
    alt_zh = BASE + "/" + full.replace("en/", "", 1) if lang == "en" else canon
    alt_en = BASE + "/en/" + full.replace("en/", "", 1) if lang == "zh" else canon
    alt_zh = alt_zh if alt_zh.endswith("/") else alt_zh + "/"
    alt_en = alt_en if alt_en.endswith("/") else alt_en + "/"
    ld = json.dumps([{
        "@context": "https://schema.org", "@type": "Organization", "@id": BASE + "/#org", "name": C["name"], "alternateName": C["name_en"],
        "url": BASE + "/", "logo": BASE + "/img/logo.png", "telephone": "+86" + C["phone"], "email": C["email"],
        "address": {"@type": "PostalAddress", "streetAddress": C["addr"], "addressLocality": "济南市", "addressRegion": "山东省", "addressCountry": "CN"},
        "contactPoint": [{"@type": "ContactPoint", "telephone": "+86" + C["phone"], "contactType": "sales", "areaServed": "Worldwide", "availableLanguage": ["Chinese", "English"]}],
        "sameAs": ["https://wa.me/" + C["whatsapp"].replace("+", "")]}], ensure_ascii=False) if lang == "zh" else json.dumps([{
        "@context": "https://schema.org", "@type": "Organization", "@id": BASE + "/#org", "name": C["name_en"], "url": BASE + "/en/", "logo": BASE + "/img/logo.png",
        "telephone": C["phone_en"], "email": C["email"], "address": {"@type": "PostalAddress", "streetAddress": C["addr_en"], "addressCountry": "CN"}}], ensure_ascii=False)
    for j in (jsonld or []):
        ld += "\n" + json.dumps(j, ensure_ascii=False)
    _parts = []
    for _line in ld.split("\n"):
        _t = _line.strip().rstrip(",")
        if not _t:
            continue
        if _t.startswith("[") and _t.endswith("]"):
            _t = _t[1:-1].strip()
            if not _t:
                continue
        _t = _t.replace('"@context": "https://schema.org", ', "").replace('"@context": "https://schema.org"', "")
        _parts.append(_t)
    ld = '{"@context":"https://schema.org","@graph":[' + ",".join(_parts) + "]}"
    crumb = ""
    if crumbs:
        inner = "".join((f'<a href="/{(u or "").lstrip("/")}">{t}</a> / ' if u is not None else f"<span>{t}</span>") for t, u in crumbs)
        crumb = f'<div class="crumb">{inner}</div>'
    banner_html = ""
    preload = ""
    if banner:
        bimg = banner if banner.startswith("img/") else "img/" + banner
        _m = IMG_MAN.get(bimg.rsplit("/", 1)[-1])
        if _m:
            _ss = srcset_webp(r, bimg)
            preload = f'<link rel="preload" as="image" type="image/webp" imagesrcset="{_ss}" imagesizes="100vw" fetchpriority="high">'
            _bgimg = f'<picture><source type="image/webp" srcset="{_ss}" sizes="100vw"><img class="bg" src="{r}{bimg}" alt="" width="{_m["w"]}" height="{_m["h"]}" fetchpriority="high" decoding="async"></picture>'
        else:
            preload = f'<link rel="preload" as="image" href="{r}{bimg}" fetchpriority="high">'
            _bgimg = f'<img class="bg" src="{r}{bimg}" alt="" fetchpriority="high" decoding="async">'
        banner_html = f'''<section class="banner">{_bgimg}<div class="wrap">{crumb}<h1>{esc(h1)}</h1>{f'<p>{esc(sub)}</p>' if sub else ''}</div></section>'''
    return f'''<!doctype html><html lang="{'zh-CN' if lang == "zh" else "en"}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="keywords" content="{esc(kws)}">
<link rel="canonical" href="{canon}"><link rel="alternate" hreflang="zh-CN" href="{alt_zh}"><link rel="alternate" hreflang="en" href="{alt_en}"><link rel="alternate" hreflang="x-default" href="{alt_zh}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{BASE}/img/banner-home.jpg"><meta property="og:type" content="website">
<meta name="robots" content="index,follow">{preload}<link rel="stylesheet" href="{r}static/style.css">{extra_head}
<script type="application/ld+json">{ld}</script></head><body>
{header(lang, full)}
{banner_html}
{body}
{footer(lang, full)}
<script src="{r}static/app.js"></script></body></html>'''


def reg_write(lang, path, htmltext, lastmod=TODAY, pr="0.6", kind="page", title=""):
    full = path.strip("/")
    if lang == "en" and not full.startswith("en"):
        full = ("en/" + full).strip("/")
    write((full + "/index.html") if full else "index.html", htmltext)
    reg(lang, full, lastmod, pr, kind, title)


# ---------- 结构化数据 ----------
def ld_product(p, lang="zh"):
    al = (ALIASES if lang == "zh" else ALIASES_EN).get(p.get("slug", ""), [])
    return {"@context": "https://schema.org", "@type": "Product", "name": p["name"] if lang == "zh" else p["en"],
            **({"alternateName": al} if al else {}),
            "brand": {"@type": "Brand", "name": BRAND if lang == "zh" else "KEJIA"},
            "image": BASE + "/img/" + p["img"], "description": p["summary"] if lang == "zh" else p.get("en_summary", p["en"]),
            "category": "变频电源/频率转换电源", "manufacturer": {"@type": "Organization", "@id": BASE + "/#org"},
            "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in p.get("en_specs" if lang == "en" else "specs", p.get("specs", []))]}


def ld_faq(pairs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def ld_article(a):
    return {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "datePublished": a["date"], "dateModified": a.get("date", TODAY),
            "author": {"@type": "Organization", "name": C["name"]}, "publisher": {"@type": "Organization", "@id": BASE + "/#org", "logo": {"@type": "ImageObject", "url": BASE + "/img/logo.png"}},
            "mainEntityOfPage": BASE + "/news/" + a["slug"] + "/"}


def ld_crumb(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + "/" + (u or "")} for i, (n, u) in enumerate(items)]}


# ---------- 图片加速：读取 img/opt/manifest.json，输出 <picture> + srcset ----------
IMG_MAN = {}


def load_img_manifest():
    mp = ROOT / "img" / "opt" / "manifest.json"
    if mp.exists():
        try:
            IMG_MAN.update(json.loads(mp.read_text(encoding="utf-8")))
            tpl.pic_fn = pic
        except Exception as e:
            print("warn: img manifest unreadable:", e)


def pic(r, src, alt, sizes="(max-width:620px) 50vw, 300px", lazy=True, priority=False, cls="", extra=""):
    """src 形如 'img/p-vfp-1.jpg'。有 WebP 变体时输出 <picture>（srcset 多尺寸 + 原图回退），并带宽高防抖动。"""
    name = src.rsplit("/", 1)[-1]
    m = IMG_MAN.get(name)
    attrs = []
    if cls:
        attrs.append(f'class="{cls}"')
    if m:
        attrs.append(f'width="{m["w"]}" height="{m["h"]}"')
    attrs.append('decoding="async"')
    if extra:
        attrs.append(extra)
    if priority:
        attrs.append('fetchpriority="high"')
    elif lazy:
        attrs.append('loading="lazy"')
    img = f'<img src="{r}{src}" alt="{esc(alt)}" {" ".join(attrs)}>'
    if not m:
        return img
    d = src.rsplit("/", 1)[0]
    ss = ", ".join(f'{r}{d}/opt/{fn} {w}w' for w, fn, _b in m["v"])
    return f'<picture><source type="image/webp" srcset="{ss}" sizes="{sizes}">{img}</picture>'


def srcset_webp(r, src):
    """返回 (srcset, sizes-ready) 的 webp 候选串；无清单时返回 None"""
    name = src.rsplit("/", 1)[-1]
    m = IMG_MAN.get(name)
    if not m:
        return None
    d = src.rsplit("/", 1)[0]
    return ", ".join(f'{r}{d}/opt/{fn} {w}w' for w, fn, _b in m["v"])


def bg_style(r, src, maxw=1440):
    """CSS 背景图：优先选 WebP 变体（image-set 带 jpg 回退）"""
    name = src.rsplit("/", 1)[-1]
    m = IMG_MAN.get(name)
    if not m:
        return f"background-image:url('{r}{src}')"
    pick = m["v"][0][1]
    for w, fn, _b in m["v"]:
        if w <= maxw:
            pick = fn
    d = src.rsplit("/", 1)[0]
    return f"background-image:image-set(url('{r}{d}/opt/{pick}') type('image/webp'),url('{r}{src}') type('image/jpeg'))"


# ---------- 通用组件 ----------
def pcard(p, r=""):
    return f'''<a class="card" href="{r}products/{p["slug"]}/"><div class="ph">{pic(r, "img/" + p["img"], p["name"] + "（" + p["series"] + "）", "(max-width:620px) 50vw, (max-width:960px) 50vw, 290px")}</div><div class="bd"><div class="k">{esc(p["series"])}</div><h3>{esc(p["name"])}</h3><p>{esc(p["summary"])}</p><span class="go">查看详情 →</span></div></a>'''


def normalize_specs(p):
    """补全每款产品的 specs 表（未显式定义时用统一参数模板）"""
    base = p.get("specs")
    return base if base else []


def inquiry_form(lang="zh", product="", pid="iq"):
    if lang == "zh":
        title = "获取选型建议与报价"
        opts = "".join(f'<option value="{esc(p["name"])}"{" selected" if p["name"] == product else ""}>{esc(p["name"])}</option>' for p in D.PRODUCTS)
        return f'''<form class="iq js-iq" id="{pid}">
<input type="hidden" name="_subject" value="官网询盘：新产品咨询">
<input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false">
<input type="hidden" name="来源页面" value="">
<div><label>您的称呼 *</label><input name="称呼" required placeholder="姓名"></div>
<div><label>联系电话 *</label><input name="电话" required placeholder="手机或座机"></div>
<div><label>公司名称</label><input name="公司" placeholder="公司全称"></div>
<div><label>意向产品</label><select name="意向产品"><option value="">— 请选择 —</option>{opts}<option>其他/不确定</option></select></div>
<div class="full"><label>需求说明（负载功率、电压频率、使用场景）</label><textarea name="需求说明" placeholder="例如：出口设备测试用，220V 50Hz 转 380V 60Hz，负载 20kW 电机"></textarea></div>
<div class="full"><button class="btn b" type="submit" style="width:100%">提交询盘</button></div>
<div class="msg"></div>
</form>'''
    return f'''<form class="iq js-iq" id="{pid}">
<input type="hidden" name="_subject" value="Website Inquiry"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false">
<div><label>Name *</label><input name="Name" required></div>
<div><label>Phone / WhatsApp *</label><input name="Phone" required></div>
<div><label>Company</label><input name="Company"></div>
<div><label>Product of interest</label><select name="Product"><option value="">— Select —</option>{"".join(f'<option>{esc(p["en"])}</option>' for p in D.PRODUCTS)}<option>Other</option></select></div>
<div class="full"><label>Requirements (power, voltage, frequency, application)</label><textarea name="Message"></textarea></div>
<div class="full"><button class="btn b" type="submit" style="width:100%">Submit Inquiry</button></div>
<div class="msg"></div>
</form>'''


# ---------- 中文页面 ----------
def build_home():
    sl = [
        ("img/banner-home.jpg", "变频电源与 50Hz/60Hz 转换电源制造商",
         "山东科嘉电气有限公司 · 变频电源、变频变压器、稳频稳压电源、岸电电源、无局放试验电源、400Hz 中频电源，5kVA～2000kVA 按工况选型与定制。",
         "获取选型报价", "contact/"),
        ("img/banner-workshop-1.jpg", "8 大产品线，覆盖频率转换到中频供电",
         "50Hz/60Hz 转换电源、变频变压器、变频电源、稳频稳压电源、岸电变频电源、无局放试验变频电源、调频调压电源、400Hz 中频电源。",
         "查看 8 大产品线", "products/"),
        ("img/banner-workshop-4.jpg", "岸电、试验站与航空地面供电成套交付",
         "码头岸电集装箱式成套、变压器局放与感应耐压试验回路、航空维修 400Hz 地面电源，按现场工况出配置清单与验收标准。",
         "联系我们", "contact/"),
    ]
    slides = "".join((f'<div class="slide on" style="{bg_style("", img)}"></div>' if i == 0 else
                      f'<div class="slide" data-bg="{next((("img/opt/" + fn) for w, fn, _b in IMG_MAN.get(img.rsplit("/",1)[-1], {}).get("v", []) if w == 960), img)}"></div>')
                     for i, (img, *_rest) in enumerate(sl))
    dots = "".join(f'<i class="{"on" if i == 0 else ""}" data-slide="{i}"></i>' for i in range(len(sl)))
    first = sl[0]
    chips = "".join(f'<a href="products/{p["slug"]}/">{esc(p["name"])}</a>' for p in D.PRODUCTS[:6])
    hero = f'''<section class="slider">{slides}<div class="mask"></div>
<div class="wrap txt"><h1>{esc(first[1])}</h1><p>{esc(first[2])}</p>
<div class="btns"><a class="btn" href="{first[4]}">{esc(first[3])}</a><a class="btn gh" href="tel:{C["phone"]}">致电 {C["phone"]}</a></div>
<div class="chips">{chips}</div></div>
<div class="dots">{dots}</div></section>'''
    sec_prod = f'''<section class="sec"><div class="wrap"><div class="sh"><h2>产品中心<small>PRODUCTS</small></h2><a class="more" href="products/">全部产品 →</a></div><div class="grid g4">{"".join(pcard(p) for p in D.PRODUCTS)}</div></div></section>'''
    sec_why = '''<section class="sec alt"><div class="wrap"><div class="stats"><div><b>8</b><span>大产品线覆盖变频/变压/稳压/岸电/试验/中频</span></div><div><b>5kVA-2000kVA</b><span>单机与并机扩容能力段</span></div><div><b>±0.1%</b><span>电压精度，THD≤2% 正弦波输出</span></div><div><b>24h</b><span>支持连续运行与定制化交付</span></div></div></div></section>'''
    sec_sol = f'''<section class="sec"><div class="wrap"><div class="sh"><h2>解决方案<small>SOLUTIONS</small></h2><a class="more" href="solutions/">全部方案 →</a></div><div class="grid g3">{"".join(f'<a class="card" href="solutions/{s["slug"]}/"><div class="bd"><div class="k">应用方案</div><h3>{esc(s["name"])}</h3><p>{esc(s["intro"][:74])}…</p><span class="go">查看方案 →</span></div></a>' for s in D.SOLUTIONS)}</div></div></section>'''
    sec_ind = f'''<section class="sec alt"><div class="wrap"><div class="sh"><h2>应用行业<small>INDUSTRIES</small></h2><a class="more" href="industries/">全部行业 →</a></div><div class="grid g4">{"".join(f'<a class="card" href="industries/{i["slug"]}/"><div class="bd"><h3>{esc(i["name"])}</h3><p>{esc(i["intro"][:56])}…</p><span class="go">了解详情 →</span></div></a>' for i in D.INDUSTRIES)}</div></div></section>'''
    arts = sorted(D.ARTICLES, key=lambda a: a["date"], reverse=True)[:3]
    sec_news = f'''<section class="sec"><div class="wrap"><div class="sh"><h2>新闻资讯<small>NEWS</small></h2><a class="more" href="news/">更多资讯 →</a></div><div class="grid g3">{"".join(f'<a class="card" href="news/{a["slug"]}/"><div class="bd"><div class="k">{a["date"]} · {esc(a["cat"])}</div><h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p><span class="go">阅读全文 →</span></div></a>' for a in arts)}</div></div></section>'''
    sec_cta = f'''<section class="sec alt"><div class="wrap"><div class="cta"><div><h3>不知道选哪款电源？把负载清单发给我们</h3><p>提供功率、电压、频率、使用场景，我们按工况核算容量并给出选型建议与报价。</p></div><div class="btns"><a class="btn" href="contact/">提交询盘</a><a class="btn gh" href="tel:{C["phone"]}">致电 {C["phone"]}</a></div></div></div></section>'''
    sec_about = f'''<section class="sec"><div class="wrap"><div class="two"><div><div class="sh"><h2>关于科嘉电气<small>ABOUT US</small></h2></div><div class="prose"><p>{esc(D.ABOUT["intro"])}</p><p>{esc(D.ABOUT["p2"])}</p></div><a class="btn b" href="about/">了解更多</a></div><div class="caseimg">{pic("", "img/ws-1.jpg", "山东科嘉电气生产车间", "(max-width:960px) 100vw, 560px")}</div></div></div></section>'''
    body = hero + sec_prod + sec_why + sec_sol + sec_ind + sec_news + sec_cta + sec_about
    geo_js = '''<script>(function(){try{if(sessionStorage.getItem('geo'))return;sessionStorage.setItem('geo','1');
if(/(^|;\\s*)lang=/.test(document.cookie))return;if(location.pathname!=='/'&&location.pathname!=='/index.html')return;
fetch('https://ipapi.co/json/',{signal:AbortSignal.timeout(1800)}).then(function(r){return r.json()}).then(function(d){
if(d&&d.country_code&&d.country_code!=='CN')location.replace('/en/');}).catch(function(){if(!/^zh/i.test(navigator.language||''))location.replace('/en/');});}catch(e){}})();</script>'''
    if "banner-home.jpg" in IMG_MAN:
        _ss = srcset_webp("", "img/banner-home.jpg")
        pre = f'<link rel="preload" as="image" type="image/webp" imagesrcset="{_ss}" imagesizes="100vw" fetchpriority="high">'
        geo_js = pre + geo_js
    html_text = layout("zh", "", "变频电源_50Hz转60Hz转换电源_变频变压器厂家_山东科嘉电气", "山东科嘉电气有限公司：变频电源、50Hz/60Hz转换电源、变频变压器、交流稳频稳压电源、岸电变频电源、无局放试验变频电源、交流调频调压电源、400Hz中频电源厂家，5kVA～2000kVA按工况选型定制。",
                       "变频电源,50Hz转60Hz转换电源,变频变压器,稳频稳压电源,岸电变频电源,无局放试验变频电源,调频调压电源,400Hz中频电源", body,
                       jsonld=[ld_crumb([("首页", "")])], extra_head=geo_js)
    reg_write("zh", "", html_text, pr="1.0")


def _vtype(name):
    """按称呼词尾词归类形态：柜体/箱式/装置/设备/系统/机组/移动式/整机"""
    tails = [("电源柜", "柜体"), ("柜体", "柜体"), ("柜", "柜体"), ("电源箱", "箱式"), ("箱", "箱式"),
             ("装置", "装置"), ("设备", "设备"), ("系统", "系统"), ("机", "机组"), ("组", "机组"),
             ("桩", "移动式"), ("车", "移动式"), ("源", "整机")]
    for t, k in tails:
        if name.endswith(t):
            return k
    return "整机"


def variant_index_block(r="../"):
    """产品词/别名落地页索引：按 8 条产品线分组列出全部产品名称，可按形态筛选"""
    if not VARIANTS:
        return ""
    groups = {}
    for v in VARIANTS:
        groups.setdefault(v.get("parent", ""), []).append(v)
    parts = []
    for p in D.PRODUCTS:
        vs = groups.get(p["slug"], [])
        if not vs:
            continue
        chips = "".join(f'<a href="{r}products/{v["slug"]}/" data-t="{_vtype(v["name"])}">{esc(v["name"])}</a>' for v in vs)
        parts.append(
            f'<div style="margin:14px 0" data-g="{p["slug"]}"><div style="font-weight:600;margin-bottom:8px">'
            f'<a href="{r}products/{p["slug"]}/">{esc(p["name"])}</a>'
            f'<span style="color:#5a6b85;font-weight:400;margin-left:8px">{esc(p["series"])} · {len(vs)} 个名称</span></div>'
            f'<div class="chips">{chips}</div></div>')
    if not parts:
        return ""
    types = [("全部", ""), ("柜体", "柜体"), ("箱式", "箱式"), ("装置", "装置"), ("设备", "设备"),
             ("系统", "系统"), ("机组", "机组"), ("移动式", "移动式"), ("整机", "整机")]
    btns = "".join(f'<button type="button" class="nfil{(" on" if i == 0 else "")}" data-f="{k}">{n}</button>'
                   for i, (n, k) in enumerate(types))
    js = """<style>
.nfil{border:1px solid #cfdcee;background:#fff;color:#0b3f8f;border-radius:20px;padding:7px 16px;font-size:14px;cursor:pointer;margin:0 8px 8px 0}
.nfil.on{background:#0b3f8f;color:#fff;border-color:#0b3f8f}
#name-index .chips a[hidden]{display:none}
</style>
<script>(function(){var box=document.getElementById('name-index');if(!box)return;
box.addEventListener('click',function(e){var b=e.target.closest('.nfil');if(!b)return;
box.querySelectorAll('.nfil').forEach(function(x){x.classList.remove('on')});b.classList.add('on');
var f=b.getAttribute('data-f');
box.querySelectorAll('.chips a').forEach(function(a){a.hidden=!!f&&a.getAttribute('data-t')!==f});
box.querySelectorAll('[data-g]').forEach(function(g){
 var vis=0;g.querySelectorAll('.chips a').forEach(function(a){if(!a.hidden)vis++});
 g.style.display=vis?'':'none';});});})();</script>"""
    return ('<section class="sec" id="name-index"><div class="wrap"><div class="sh"><h2>按名称找产品<small>ALL NAMES</small></h2></div>'
            '<p class="note">同一款设备在行业和现场有多种叫法，下面按 8 条产品线把常见名称全部列出。先按形态筛（柜体 / 箱式 / 装置 / 系统 / 移动式等），再点名称进入对应产品页。</p>'
            f'<div style="margin:0 0 10px">{btns}</div>'
            + "".join(parts) + js + '</div></section>')


def build_products_index():
    r = "../"
    body = f'''<section class="sec"><div class="wrap"><div class="prose" style="max-width:900px"><p>科嘉电气共 8 大产品线：从 50Hz/60Hz 频率转换、电压变换，到稳频稳压、岸电、试验电源和中频电源。下表按“要解决什么问题”帮你快速定位机型。</p></div>
<div class="tbl-wrap"><table class="pt"><tr><th>需求</th><th>推荐产品线</th><th>典型规格</th></tr>
<tr><th>50Hz 变 60Hz / 60Hz 变 50Hz</th><td><a href="{r}products/50-60hz-converter/"><b>50Hz/60Hz转换电源</b></a></td><td>单相 5～100kVA，三相 10～2000kVA</td></tr>
<tr><th>电压等级变换 + 频率同步</th><td><a href="{r}products/frequency-transformer/"><b>变频变压器</b></a></td><td>10kVA～2000kVA，干式隔离</td></tr>
<tr><th>可调压可调频的通用交流源</th><td><a href="{r}products/variable-frequency-power/"><b>变频电源</b></a></td><td>10kVA～2000kVA，0～520V，45～65Hz</td></tr>
<tr><th>电网波动大、要稳频稳压</th><td><a href="{r}products/frequency-voltage-stabilizer/"><b>交流稳频稳压电源</b></a></td><td>单相 10～100kVA，三相 30～800kVA</td></tr>
<tr><th>码头给船舶供电</th><td><a href="{r}products/shore-power/"><b>岸电变频电源</b></a></td><td>50kVA～2000kVA，户内柜/集装箱</td></tr>
<tr><th>变压器、互感器局放与感应耐压试验</th><td><a href="{r}products/pd-free-test-power/"><b>无局放试验变频电源</b></a></td><td>30kVA～2000kVA，30～300Hz</td></tr>
<tr><th>宽频调频调压试验</th><td><a href="{r}products/adjustable-freq-voltage/"><b>交流调频调压电源</b></a></td><td>10kVA～800kVA，最高 2000Hz</td></tr>
<tr><th>航空、军工 400Hz 中频供电</th><td><a href="{r}products/400hz-medium-frequency/"><b>400Hz中频电源</b></a></td><td>5kVA～300kVA，115V/200V 400Hz</td></tr>
</table></div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>全部产品<small>ALL PRODUCTS</small></h2></div><div class="grid g4">{"".join(pcard(p, r) for p in D.PRODUCTS)}</div></div></section>{variant_index_block(r)}'''
    html_text = layout("zh", "products/", "产品中心_变频电源_转换电源_变频变压器_科嘉电气", "科嘉电气产品中心：50Hz/60Hz转换电源、变频变压器、变频电源、交流稳频稳压电源、岸电变频电源、无局放试验变频电源、交流调频调压电源、400Hz中频电源。",
                       "变频电源产品,50Hz转60Hz转换电源,变频变压器,岸电电源,无局放试验电源,400Hz中频电源", body, banner="banner-workshop-1.jpg", h1="产品中心", sub="8 大产品线，覆盖频率转换、变压、稳压、岸电、试验与中频供电",
                       crumbs=[("首页", ""), ("产品中心", None)], jsonld=[ld_crumb([("首页", ""), ("产品中心", "products/")])])
    reg_write("zh", "products/", html_text, pr="0.9")


def build_product(p):
    slug = p["slug"]; r = "../../"
    specs = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in p["specs"])
    hl = "".join(f"<div>{esc(x)}</div>" for x in p["highlights"])
    apps = "".join(f'<span style="background:#eaf1fb;color:#0b3f8f;padding:5px 14px;border-radius:20px;font-size:13.5px">{esc(a)}</span>' for a in p["apps"])
    faq = "".join(f'<details class="fq"><summary>{esc(q)}</summary><div class="a">{esc(a)}</div></details>' for q, a in p["faq"])
    al = ALIASES.get(slug, [])
    al_links = []
    for name_ in al[:5]:
        sl = ALIAS_ART.get((p["name"], name_))
        if sl:
            al_links.append(f'<a href="{r}news/{sl}/">{esc(name_)}</a>')
    al_block = ""
    if al:
        hot = "、".join(esc(x) for x in al[:4])
        al_block = f'''<section class="sec alt"><div class="wrap"><div class="sh"><h2>名称与常见叫法<small>NAMES</small></h2></div><div class="prose" style="max-width:920px"><p>这台设备在行业里还有几种叫法：{hot}。名称不同，指的都是同一类「可调压、可调频的交流电源」，采购时按现场需要的输入电压、输出频率与容量确认即可。{("相关说明：" + "、".join(al_links) + "。") if al_links else ""}</p></div></div></section>'''
    rels = [x for x in D.PRODUCTS if x["slug"] != slug][:3]
    par_block = ""
    if p.get("parent"):
        rels = ([x for x in D.PRODUCTS if x["slug"] == p["parent"]]
                + [x for x in D.PRODUCTS if x["slug"] not in (slug, p["parent"])][:2])
        par_block = f'''<section class="sec"><div class="wrap"><div class="prose" style="max-width:920px"><p class="note">名称说明：「{esc(p["name"])}」是行业里常用的叫法，对应的标准产品线是 <a href="{r}products/{p["parent"]}/">{esc(p["parent_name"])}</a>（{esc(p["series"])}），技术参数、容量配置与交付文件均按该系列执行；也可以返回 <a href="{r}products/">产品中心</a> 查看全部产品线。</p></div></div></section>'''
    intro = "".join(f"<p>{esc(x)}</p>" for x in p["intro"])
    crumb = [("首页", ""), ("产品中心", "products/"), (p["name"], None)]
    body = f'''<section class="sec"><div class="wrap"><div class="two">
<div class="gal"><div class="thumbs">{pic(r, "img/" + p["img"], p["name"] + "缩略图", "86px", priority=True, extra=f'data-big="{r}img/{p["img"]}"')}{pic(r, "img/" + p["img2"], p["name"] + "细节图", "86px", extra=f'data-big="{r}img/{p["img2"]}"')}</div>
<div class="main"><img id="mainimg" src="{r}img/{p["img"]}" alt="{esc(p["name"])} {esc(p["series"])}" width="760" height="760" fetchpriority="high" decoding="async"></div></div>
<div class="pinfo"><h2>{esc(p["name"])}</h2><p class="tag">{esc(p["series"])} · {esc(p["tagline"])}</p>
<div class="kv"><div><b>系列</b><span>{esc(p["series"])}</span></div><div><b>关键词</b><span>{esc(p["kws"][0])}</span></div><div><b>典型容量</b><span>{esc(p["specs"][0][1])}</span></div><div><b>交付方式</b><span>标准机型 / 按工况定制</span></div></div>
<div class="btns"><a class="btn" href="#{slug}-iq">获取报价</a><a class="btn b" href="tel:{C["phone"]}">致电 {C["phone"]}</a><a class="btn" style="background:#fff;border:1px solid #cfdcee;color:#0b3f8f" href="{r}assets/brochure.pdf">样册下载</a></div></div>
</div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>产品说明<small>OVERVIEW</small></h2></div><div class="prose" style="max-width:920px">{intro}</div></div></section>
{par_block}
<section class="sec"><div class="wrap"><div class="sh"><h2>产品特点<small>FEATURES</small></h2></div><div class="hl">{hl}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>技术参数<small>SPECIFICATIONS</small></h2></div><div class="tbl-wrap"><table class="pt">{specs}</table></div><p class="note">* 以上为典型参数，具体以技术协议与合同为准；电压、容量、接口可按现场定制。</p></div></section>
{al_block}
<section class="sec"><div class="wrap"><div class="sh"><h2>应用场景<small>APPLICATIONS</small></h2></div><div style="display:flex;gap:10px;flex-wrap:wrap">{apps}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>常见问题<small>FAQ</small></h2></div><div class="fq-list">{faq}</div></div></section>
<section class="sec"><div class="wrap"><div class="two" style="align-items:start"><div><div class="sh"><h2>获取选型建议与报价<small>INQUIRY</small></h2></div><p class="note">填写下方表单，或直接致电 {C["phone"]}（微信同号）。提交后自动发送至 {C["email"]}。</p>{inquiry_form("zh", p["name"], slug + "-iq")}</div><div><div class="sh"><h2>相关产品<small>RELATED</small></h2></div><div style="display:grid;gap:14px">{"".join(f'<a class="card" href="{r}products/{x["slug"]}/" style="flex-direction:row"><div class="ph" style="width:120px;flex:none">{pic(r, "img/" + x["img"], x["name"], "120px")}</div><div class="bd"><h3 style="font-size:16px">{esc(x["name"])}</h3><p>{esc(x["series"])}</p></div></a>' for x in rels)}</div></div></div></div></section>'''
    al = ALIASES.get(slug, [])
    al_kw = "（" + "、".join(al[:2]) + "）" if al else ""
    if p.get("parent"):
        title = f'{p["name"]}（{p["parent_name"]}）_{p["series"]}_科嘉电气'
    else:
        title = f'{p["kws"][0]}{al_kw}_{p["name"]}_{p["series"]}_科嘉电气'
    desc = p["summary"]
    if al:
        pre = "别名：" + "、".join(al[:3]) + "等；"
        desc = pre + desc
        if len(desc) > 196:                 # 控制在 200 字以内，避免搜索引擎截断
            desc = desc[:195].rstrip("，、；") + "。"
    kws = ",".join(p["kws"] + al)
    html_text = layout("zh", f"products/{slug}/", title, desc, kws, body, banner="banner-workshop-2.jpg" if slug[0] < "m" else "banner-workshop-3.jpg",
                       h1=p["name"], sub=p["tagline"], crumbs=crumb,
                       jsonld=[ld_product(p), ld_faq(p["faq"]), ld_crumb([("首页", ""), ("产品中心", "products/"), (p["name"], "products/" + slug + "/")])])
    reg_write("zh", f"products/{slug}/", html_text, pr="0.9")


# ---------- 频段专题（100–2000Hz）：按 band / big 汇总文章 ----------
# 所有带 band/big 的专题页（方案页数据自动生成，新增专题无需改这里）
HUB_LINKS = [(s["slug"], s["name"], s.get("band") or [], s.get("big") or [])
             for s in D.SOLUTIONS if s.get("band") or s.get("big")]


def hub_arts(bands, bigs, limit=0):
    """pick articles by big/band; newest source order first when date and pri tie"""
    out = []
    for i, a in enumerate(auto_news()):
        if bigs:
            if a.get("big") in bigs:
                out.append((i, a))
        elif bands and a.get("band") in bands:
            out.append((i, a))
    out.sort(key=lambda t: (t[1].get("date", ""), t[1].get("pri") == "P0", t[0]), reverse=True)
    res = [a for _, a in out]
    return res[:limit] if limit else res


def band_block(s, r="../"):
    """频段速查表 + 相关文章索引 + 其它频段入口（只对带 band 字段的专题页输出）"""
    hz = s.get("hz") or []
    arts = hub_arts(s.get("band") or [], s.get("big") or [], 36)
    parts = []
    if hz:
        rows = "".join(f'<tr><th><b>{esc(k)}</b></th><td>{esc(v)}</td></tr>' for k, v in hz)
        parts.append(f'<section class="sec alt"><div class="wrap"><div class="sh"><h2>频段与典型用途<small>FREQUENCY BAND</small></h2>'
                     f'<a class="more" href="{r}tools/">频率换算工具 →</a></div>'
                     f'<div class="tbl-wrap"><table class="pt"><tr><th style="width:190px">频率</th><th>对应负载与场景</th></tr>{rows}</table></div>'
                     f'<p style="margin-top:12px;color:#5d6b58">换算关系：转速 n = 120 × f ÷ p（p 为极对数）；需要反算供电频率可用 <a href="{r}tools/">频率换算工具</a>。</p>'
                     f'</div></section>')
    if arts:
        cards = "".join(f'<a class="card" href="{r}news/{a["slug"]}/"><div class="bd"><div class="k">{a["date"]} · {esc(a.get("cat",""))}</div>'
                        f'<h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p><span class="go">阅读全文 →</span></div></a>' for a in arts)
        parts.append(f'<section class="sec"><div class="wrap"><div class="sh"><h2>相关技术文章<small>ARTICLES</small></h2></div>'
                     f'<div class="grid g3">{cards}</div></div></section>')
    others = [(sl, nm) for sl, nm, b, g in HUB_LINKS if sl != s["slug"]]
    if others:
        parts.append('<section class="sec alt"><div class="wrap"><div class="sh"><h2>更多行业专题<small>MORE TOPICS</small></h2></div><div class="chips">'
                     + "".join(f'<a href="{r}solutions/{sl}/">{esc(nm)}</a>' for sl, nm in others)
                     + f'<a href="{r}tools/">频率换算工具</a></div></div></section>')
    return "".join(parts)


def build_tools():
    import band_solutions as BS
    r = "../"
    arts = hub_arts(["45-2000", "aviation"], ["通用方法", "科研实验"], 18)
    conv = [a for a in auto_news() if a.get("band") and ("多少Hz" in a["kw"] or "rpm" in a["kw"].lower())]
    cards = "".join(f'<a class="card" href="{r}news/{a["slug"]}/"><div class="bd"><div class="k">{a["date"]} · 换算</div><h3>{esc(a["title"])}</h3>'
                    f'<p>{esc(a["excerpt"])}</p><span class="go">阅读全文 →</span></div></a>' for a in (conv + arts)[:18])
    hubs = "".join(f'<a class="card" href="{r}solutions/{sl}/"><div class="bd"><div class="k">频段专题</div><h3>{esc(nm)}</h3>'
                   f'<span class="go">进入专题 →</span></div></a>' for sl, nm, b, g in HUB_LINKS)
    body = (BS.build_tools_page()
            + f'<section class="sec"><div class="wrap"><div class="sh"><h2>按频段找方案<small>BY BAND</small></h2></div><div class="grid g4">{hubs}</div></div></section>'
            + f'<section class="sec alt"><div class="wrap"><div class="sh"><h2>换算与频率相关文章<small>ARTICLES</small></h2></div><div class="grid g3">{cards}</div></div></section>')
    html_text = layout("zh", "tools/", "频率转速换算工具_Hz与RPM对照表_科嘉电气",
                       "交流电机频率与转速换算：n=120f/p 计算器、50/60/100/200/400/500/1000/2000Hz 同步转速对照表、超高速电机供电频率反算。",
                       "频率转速换算,Hz转rpm,rpm转Hz,电机极对数,同步转速计算,2000Hz对应转速",
                       body + BS.TOOLS_JS, banner="banner-workshop-4.jpg", h1="频率换算工具",
                       sub="Hz 与转速互算，含常用频段对照表",
                       crumbs=[("首页", ""), ("频率换算工具", None)],
                       jsonld=[ld_crumb([("首页", ""), ("频率换算工具", "tools/")])])
    reg_write("zh", "tools/", html_text, pr="0.8")


def build_solutions():
    r = "../"
    cards = "".join(f'<a class="card" href="{r}solutions/{s["slug"]}/"><div class="bd"><div class="k">应用方案</div><h3>{esc(s["name"])}</h3><p>{esc(s["intro"])}</p><span class="go">查看方案 →</span></div></a>' for s in D.SOLUTIONS)
    body = f'<section class="sec"><div class="wrap"><div class="grid g3">{cards}</div></div></section>'
    html_text = layout("zh", "solutions/", "解决方案_50Hz转60Hz供电_岸电改造_变压器试验_科嘉电气", "科嘉电气变频电源解决方案：50Hz转60Hz供电、60Hz转50Hz供电、船舶岸电改造、变压器局放与感应耐压试验、航空400Hz地面供电。",
                       "50Hz转60Hz供电方案,岸电改造方案,变压器局放试验方案,400Hz供电方案", body, banner="banner-workshop-4.jpg", h1="解决方案", sub="按工况组织的供电与试验配置，含选型步骤与设备清单",
                       crumbs=[("首页", ""), ("解决方案", None)], jsonld=[ld_crumb([("首页", ""), ("解决方案", "solutions/")])])
    reg_write("zh", "solutions/", html_text, pr="0.8")
    for s in D.SOLUTIONS:
        steps = "".join(f"<li>{esc(x)}</li>" for x in s["steps"])
        cfg = "".join(f"<li>{esc(x)}</li>" for x in s["config"])
        body = f'''<section class="sec"><div class="wrap"><div class="two" style="align-items:start"><div class="prose">{esc(s["intro"])}</div><div class="cta" style="display:block"><h3>需要方案与配置清单？</h3><p style="margin:8px 0 14px">留下负载清单与现场条件，我们按工况核算容量。</p><a class="btn" href="../../contact/">提交询盘</a></div></div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>实施步骤<small>STEPS</small></h2></div><ol class="steps">{steps}</ol></div></section>
<section class="sec"><div class="wrap"><div class="two" style="align-items:start"><div><div class="sh"><h2>设备与配置清单<small>CONFIGURATION</small></h2></div><ul class="ul">{cfg}</ul></div><div><div class="sh"><h2>选型提示<small>NOTE</small></h2></div><div class="prose">{esc(s["note"])}</div></div></div></div></section>'''
        if s.get("band") or s.get("big"):
            body += band_block(s, "../../")
        html_text = layout("zh", f"solutions/{s['slug']}/", f'{s["kws"][0]}_{s["name"]}_科嘉电气', s["intro"], ",".join(s["kws"]), body, banner="banner-workshop-1.jpg",
                           h1=s["name"], sub="按现场工况定制的供电与试验配置", crumbs=[("首页", ""), ("解决方案", "solutions/"), (s["name"], None)],
                           jsonld=[ld_crumb([("首页", ""), ("解决方案", "solutions/"), (s["name"], "solutions/" + s["slug"] + "/")])])
        reg_write("zh", f"solutions/{s['slug']}/", html_text, pr="0.7")


def build_industries():
    r = "../"
    cards = "".join(f'<a class="card" href="{r}industries/{i["slug"]}/"><div class="bd"><h3>{esc(i["name"])}</h3><p>{esc(i["intro"])}</p><span class="go">了解详情 →</span></div></a>' for i in D.INDUSTRIES)
    body = f'<section class="sec"><div class="wrap"><div class="grid g2">{cards}</div></div></section>'
    html_text = layout("zh", "industries/", "应用行业_设备出口_船舶港口_电力试验_航空军工_科嘉电气", "科嘉电气变频电源应用行业：设备制造与出口配套、船舶与港口、电力检测与试验、航空与军工。",
                       "变频电源应用行业,船舶港口电源,电力试验电源,航空中频电源", body, banner="banner-workshop-2.jpg", h1="应用行业", sub="不同行业的供电与试验需求，对应不同的电源配置",
                       crumbs=[("首页", ""), ("应用行业", None)], jsonld=[ld_crumb([("首页", ""), ("应用行业", "industries/")])])
    reg_write("zh", "industries/", html_text, pr="0.7")
    for i in D.INDUSTRIES:
        pts = "".join(f"<li>{esc(x)}</li>" for x in i["points"])
        prods = "".join(pcard(x, "../../") for x in D.PRODUCTS if x["slug"] in i["products"])
        body = f'''<section class="sec"><div class="wrap"><div class="two" style="align-items:start"><div class="prose">{esc(i["intro"])}</div><div><div class="sh"><h2>典型场景<small>SCENARIOS</small></h2></div><ul class="ul">{pts}</ul></div></div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>推荐产品<small>RECOMMENDED</small></h2></div><div class="grid g3">{prods}</div></div></section>'''
        html_text = layout("zh", f"industries/{i['slug']}/", f'{i["kws"][0]}_{i["name"]}_科嘉电气', i["intro"], ",".join(i["kws"]), body, banner="banner-workshop-3.jpg",
                           h1=i["name"], sub="行业供电方案与推荐机型", crumbs=[("首页", ""), ("应用行业", "industries/"), (i["name"], None)],
                           jsonld=[ld_crumb([("首页", ""), ("应用行业", "industries/"), (i["name"], "industries/" + i["slug"] + "/")])])
        reg_write("zh", f"industries/{i['slug']}/", html_text, pr="0.7")


_DUP_FIX = [("厂家怎么挑厂家", "怎么挑厂家"), ("定制定制", "定制"), ("价格报价", "报价"), ("报价报价", "报价"),
            ("供电供电", "供电"), ("岸电岸电", "岸电"), ("出口出口", "出口"), ("电源电源", "电源"),
            ("配套配套", "配套"), ("变压变压", "变压"), ("老化老化", "老化"), ("试验试验", "试验"), ("测试测试", "测试")]


def _dedup_text(t):
    if not isinstance(t, str):
        return t
    for a, b in _DUP_FIX:
        t = t.replace(a, b)
    return t


def auto_news():
    out = []
    names = ["auto_news.json", "auto_news_ext.json", "auto_news_ext2.json"]
    names += sorted(q.name for q in (ROOT / "data").glob("auto_news_ext3-*.json"))
    names += sorted(q.name for q in (ROOT / "data").glob("auto_news_ext4-*.json"))
    names += sorted(q.name for q in (ROOT / "data").glob("auto_news_ext5-*.json"))
    names += sorted(q.name for q in (ROOT / "data").glob("auto_news_ext6-*.json"))
    names += sorted(q.name for q in (ROOT / "data").glob("auto_news_ext7-*.json"))
    names += sorted(q.name for q in (ROOT / "data").glob("auto_news_ext8-*.json"))
    for fn in names:
        p = ROOT / "data" / fn
        if not p.exists():
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d, list):
                out.extend(d)
        except Exception:
            pass
    for a in out:
        if isinstance(a, dict):
            for k in ("title", "excerpt"):
                if a.get(k):
                    a[k] = _dedup_text(a[k])
    return out


def auto_news_en():
    p = ROOT / "data" / "auto_news_en.json"
    if p.exists():
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            return d if isinstance(d, list) else []
        except Exception:
            return []
    return []


def all_news():
    arts = list(D.ARTICLES) + auto_news()
    return sorted(arts, key=lambda a: a["date"], reverse=True)


# 自动归类：文章 cat → 专题页 slug
CAT_SLUG = {"术语与选型": "what", "参数解读": "spec", "工程应用": "app", "选型问答": "qa", "价格与采购": "price",
            "厂家与交付": "factory", "对比分析": "compare", "运维与故障": "trouble", "定制服务": "custom",
            "标准与认证": "cert", "行业方案": "solution", "出口与认证": "export", "选型指南": "choose",
            "技术科普": "tech", "常见误区": "mistake", "运维知识": "maint", "公司动态": "company"}
CAT_DESC = {"术语与选型": "名称、别名与产品边界", "参数解读": "容量、电压、频率与精度指标",
            "工程应用": "现场工况配置与验收", "选型问答": "选型和使用中的具体问题",
            "价格与采购": "价格构成、比价与询价资料", "厂家与交付": "供应商判断、交期与交付文件",
            "对比分析": "技术路线与相邻设备的差别", "运维与故障": "巡检、故障排查与维护",
            "定制服务": "非标需求、周期与验收", "标准与认证": "执行标准、文件与验证方法",
            "行业方案": "系统构成与配置清单", "出口与认证": "出口制式、文件与海外售后",
            "选型指南": "按步骤确定容量与型号", "技术科普": "原理、成因与处理思路",
            "常见误区": "使用环节的常见问题", "运维知识": "日常维护与排查清单", "公司动态": "公司公告与动态"}


def news_by_cat():
    groups = {}
    for a in all_news():
        groups.setdefault(a.get("cat", "技术文章"), []).append(a)
    order = sorted(groups.items(), key=lambda kv: -len(kv[1]))
    return order


def build_news():
    r = "../"
    arts = all_news()
    per = 12
    pages = [arts[i:i + per] for i in range(0, len(arts), per)] or [[]]
    for n, chunk in enumerate(pages, 1):
        r = "../" if n == 1 else "../../"
        path = "news/" if n == 1 else f"news/page-{n}/"
        cards = "".join(f'<a class="card" href="{r}news/{a["slug"]}/"><div class="bd"><div class="k">{a["date"]} · {esc(a.get("cat", "技术文章"))}</div><h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p><span class="go">阅读全文 →</span></div></a>' for a in chunk)
        pager = "".join(f'<a class="{"on" if i == n else ""}" href="{"/news/" if i == 1 else "/news/page-%d/" % i}">{i}</a>' for i in range(1, len(pages) + 1))
        chips = ""
        if n == 1:
            ch = "".join(f'<a href="{r}news/topic/{CAT_SLUG.get(c, "other")}/">{esc(c)}<b>{len(v)}</b></a>' for c, v in news_by_cat())
            chips = f'<div class="chips">{ch}</div>'
        body = f'<section class="sec"><div class="wrap">{chips}<div class="grid g3">{cards}</div><div class="pager">{pager}</div></div></section>'
        html_text = layout("zh", path, ("新闻资讯_变频电源技术文章_选型指南_科嘉电气" if n == 1 else f"新闻资讯_第{n}页_科嘉电气"), "科嘉电气新闻资讯：变频电源、50Hz/60Hz转换电源、变频变压器、稳频稳压电源、岸电与400Hz中频电源的技术科普、选型指南、价格参考、工程应用与运维知识，持续更新变频电源选型与使用干货。",
                           "变频电源技术文章,变频电源选型,50Hz转60Hz原理,岸电改造", body, banner="banner-workshop-2.jpg", h1="新闻资讯", sub="技术科普、选型指南与工程应用",
                           crumbs=[("首页", ""), ("新闻资讯", None if n > 1 else "news/")] + ([("第%d页" % n, None)] if n > 1 else []),
                           jsonld=[ld_crumb([("首页", ""), ("新闻资讯", "news/")])])
        reg_write("zh", path, html_text, pr="0.8" if n == 1 else "0.4")
    for a in arts:
        r = "../../"
        paras = "".join(a["body"])
        faqs = a.get("faq") or []
        fq = "".join(f'<details class="fq"><summary>{esc(q)}</summary><div class="a">{esc(x)}</div></details>' for q, x in faqs)
        body = f'''<section class="sec"><div class="wrap"><article class="art"><h1>{esc(a["title"])}</h1><div class="meta">{a["date"]} · {esc(a.get("cat", "技术文章"))} · 山东科嘉电气技术部</div><div class="prose">{paras}</div>
{f'<div class="sh" style="margin-top:34px"><h2>常见问题<small>FAQ</small></h2></div><div class="fq-list">{fq}</div>' if fq else ''}
<div class="cta" style="margin-top:34px"><div><h3>有选型或技术问题？</h3><p>提供负载功率、电压、频率与使用场景，我们给出选型建议与报价。</p></div><div class="btns"><a class="btn" href="{r}contact/">提交询盘</a><a class="btn gh" href="tel:{C["phone"]}">{C["phone"]}</a></div></div></article></div></section>'''
        html_text = layout("zh", f"news/{a['slug']}/", f'{a["title"]}_科嘉电气', a["excerpt"], a["title"], body, banner="banner-workshop-3.jpg",
                           h1=a.get("cat", "技术文章"), sub=a["title"],
                           crumbs=[("首页", ""), ("新闻资讯", "news/"), (a["title"], None)],
                           jsonld=[ld_article(a), ld_crumb([("首页", ""), ("新闻资讯", "news/"), (a["title"], "news/" + a["slug"] + "/")])] + ([ld_faq(faqs)] if faqs else []))
        reg_write("zh", f"news/{a['slug']}/", html_text, lastmod=a["date"], pr="0.6", kind="news", title=a["title"])


def build_news_topics():
    r = "../../"
    groups = news_by_cat()
    if not groups:
        return
    # 专题总览
    cards = "".join(f'<a class="card" href="{r}news/topic/{CAT_SLUG.get(c, "other")}/"><div class="bd"><div class="k">{len(v)} 篇</div><h3>{esc(c)}</h3><p>{esc(CAT_DESC.get(c, "相关技术文章"))}</p><span class="go">查看专题 →</span></div></a>' for c, v in groups)
    body = f'<section class="sec"><div class="wrap"><div class="grid g3">{cards}</div></div></section>'
    html_text = layout("zh", "news/topic/", "技术专题_变频电源选型与参数解读_科嘉电气",
                       "科嘉电气技术专题：术语与选型、参数解读、工程应用、选型问答、价格与采购、厂家与交付、对比分析、运维与故障、定制服务、标准与认证。",
                       "变频电源技术专题,选型指南,参数解读,工程应用", body, banner="banner-workshop-4.jpg", h1="技术专题",
                       sub="按主题归类的技术文章，便于按问题找答案",
                       crumbs=[("首页", ""), ("新闻资讯", "news/"), ("技术专题", "news/topic/")],
                       jsonld=[ld_crumb([("首页", ""), ("新闻资讯", "news/"), ("技术专题", "news/topic/")])])
    reg_write("zh", "news/topic/", html_text, pr="0.6")

    per = 12
    for cat, arts in groups:
        slug = CAT_SLUG.get(cat, "other")
        pages = [arts[i:i + per] for i in range(0, len(arts), per)] or [[]]
        for n, chunk in enumerate(pages, 1):
            r = "../../../" if n == 1 else "../../../../"
            path = f"news/topic/{slug}/" if n == 1 else f"news/topic/{slug}/page-{n}/"
            cards = "".join(f'<a class="card" href="{r}news/{a["slug"]}/"><div class="bd"><div class="k">{a["date"]} · {esc(a.get("cat", ""))}</div><h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p><span class="go">阅读全文 →</span></div></a>' for a in chunk)
            pager = "".join(f'<a class="{"on" if i == n else ""}" href="{r}{("news/topic/%s/" % slug if i == 1 else "news/topic/%s/page-%d/" % (slug, i))}">{i}</a>' for i in range(1, len(pages) + 1))
            side = "".join(f'<a class="{"on" if c == cat else ""}" href="{r}news/topic/{CAT_SLUG.get(c, "other")}/">{esc(c)}<b>{len(v)}</b></a>' for c, v in groups)
            inner = f'<div class="side"><div class="box"><h3>技术专题</h3>{side}<div class="tel">选型咨询<b>{C["phone"]}</b>微信同号</div></div><div><div class="grid g3">{cards}</div><div class="pager">{pager}</div></div></div>'
            body = f'<section class="sec"><div class="wrap">{inner}</div></section>'
            title = f"{cat}_技术专题_科嘉电气" if n == 1 else f"{cat}_技术专题_第{n}页_科嘉电气"
            html_text = layout("zh", path, title, f"{cat}：{CAT_DESC.get(cat, '相关技术文章')}，共 {len(arts)} 篇，含选型要点、参数口径与现场做法。",
                               f"{cat},{arts[0]['title']}", body, banner="banner-workshop-1.jpg", h1=cat,
                               sub=CAT_DESC.get(cat, "相关技术文章"),
                               crumbs=[("首页", ""), ("新闻资讯", "news/"), ("技术专题", "news/topic/"), (cat, None if n > 1 else f"news/topic/{slug}/")] + ([("第%d页" % n, None)] if n > 1 else []),
                               jsonld=[ld_crumb([("首页", ""), ("新闻资讯", "news/"), ("技术专题", "news/topic/"), (cat, f"news/topic/{slug}/")])])
            reg_write("zh", path, html_text, pr="0.7" if n == 1 else "0.4")


def build_en_news():
    arts = auto_news_en()
    if not arts:
        return
    r = "../"
    per = 12
    arts = sorted(arts, key=lambda a: a["date"], reverse=True)
    pages = [arts[i:i + per] for i in range(0, len(arts), per)] or [[]]
    for n, chunk in enumerate(pages, 1):
        path = "news/" if n == 1 else f"news/page-{n}/"
        cards = "".join(f'<a class="card" href="/en/news/{a["slug"]}/"><div class="bd"><div class="k">{a["date"]} · {esc(a.get("cat", "Guide"))}</div><h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p><span class="go">Read more →</span></div></a>' for a in chunk)
        pager = "".join(f'<a class="{"on" if i == n else ""}" href="{"/en/news/" if i == 1 else "/en/news/page-%d/" % i}">{i}</a>' for i in range(1, len(pages) + 1))
        body = f'<section class="sec"><div class="wrap"><div class="grid g3">{cards}</div><div class="pager">{pager}</div></div></section>'
        html_text = layout("en", path, ("Technical Articles | Frequency Converter Selection | KEJIA" if n == 1 else f"Technical Articles - Page {n} | KEJIA"),
                           "Selection guides, specifications and application notes for variable frequency power supplies, 50Hz/60Hz converters, frequency transformers, shore power and 400Hz power supplies.",
                           "frequency converter selection, variable frequency power supply guide, 50Hz to 60Hz converter application", body,
                           banner="banner-workshop-2.jpg", h1="Technical Articles" if n == 1 else f"Technical Articles · Page {n}",
                           sub="Selection guides, specifications and application notes",
                           crumbs=[("Home", "en/"), ("Articles", None if n > 1 else "en/news/")],
                           jsonld=[ld_crumb([("Home", "en/"), ("Articles", "en/news/")])])
        reg_write("en", path, html_text, pr="0.7" if n == 1 else "0.4")
    for a in arts:
        paras = "".join(a["body"])
        faqs = a.get("faq") or []
        fq = "".join(f'<details class="fq"><summary>{esc(q)}</summary><div class="a">{esc(x)}</div></details>' for q, x in faqs)
        body = f'''<section class="sec"><div class="wrap"><article class="art"><h1>{esc(a["title"])}</h1><div class="meta">{a["date"]} · {esc(a.get("cat", "Guide"))} · KEJIA Technical Team</div><div class="prose">{paras}</div>
{f'<div class="sh" style="margin-top:34px"><h2>FAQ<small>FAQ</small></h2></div><div class="fq-list">{fq}</div>' if fq else ''}
<div class="cta" style="margin-top:34px"><div><h3>Need a sized configuration?</h3><p>Send your load list and destination country, we reply with selection advice and a quotation.</p></div><div class="btns"><a class="btn" href="/en/contact/">Send Inquiry</a></div></div></article></div></section>'''
        art = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "datePublished": a["date"],
               "author": {"@type": "Organization", "name": C["name_en"]}, "publisher": {"@type": "Organization", "@id": BASE + "/#org"},
               "mainEntityOfPage": BASE + "/en/news/" + a["slug"] + "/"}
        ttl = a["title"] if len(a["title"]) <= 68 else a["title"][:66].rstrip(" ,-") + "…"
        html_text = layout("en", f"news/{a['slug']}/", f'{ttl}', a["excerpt"], a["title"], body,
                           banner="banner-workshop-3.jpg", h1=a.get("cat", "Guide"), sub=a["title"],
                           crumbs=[("Home", "en/"), ("Articles", "en/news/"), (a["title"], None)],
                           jsonld=[art, ld_crumb([("Home", "en/"), ("Articles", "en/news/"), (a["title"], "en/news/" + a["slug"] + "/")])] + ([ld_faq(faqs)] if faqs else []))
        reg_write("en", f"news/{a['slug']}/", html_text, pr="0.6", kind="news")


def build_cases():
    r = "../"
    cards = "".join(f'<div class="card"><div class="ph">{pic(r, "img/" + c["img"], c["title"], "(max-width:620px) 100vw, (max-width:960px) 50vw, 380px")}</div><div class="bd"><h3>{esc(c["title"])}</h3><p>{esc(c["desc"])}</p><div class="tags">{"".join(f"<span>{esc(t)}</span>" for t in c["tags"])}</div></div></div>' for c in D.CASES)
    body = f'<section class="sec"><div class="wrap"><div class="grid g3">{cards}</div></div></section>'
    html_text = layout("zh", "cases/", "应用案例_变频电源现场应用_岸电_试验站_科嘉电气", "科嘉电气变频电源应用案例：出口设备测试供电、集装箱式岸电电源、试验站电源回路、进口生产线供电改造、船舶与海上平台等现场应用，每个案例介绍现场工况、电源配置、接线与验收要点。",
                       "变频电源应用案例,岸电案例,试验站电源案例", body, banner="banner-workshop-4.jpg", h1="应用案例", sub="现场应用与交付场景",
                       crumbs=[("首页", ""), ("应用案例", None)], jsonld=[ld_crumb([("首页", ""), ("应用案例", "cases/")])])
    reg_write("zh", "cases/", html_text, pr="0.7")


def build_downloads():
    r = "../"
    body = f'''<section class="sec"><div class="wrap"><div class="two" style="align-items:start"><div class="prose"><p>下载科嘉电气产品样册（PDF），了解交流电源与直流电源的系列划分、技术参数与选型说明。如需英文资料或特定机型参数表，可通过下方表单或电话索取。</p>
<p><a class="btn" href="{r}assets/brochure.pdf">下载产品样册 PDF</a></p><p class="note">文件大小约 1.5MB，含 AC/DC 测试电源系列介绍。</p></div>{inquiry_form("zh")}</div></div></section>'''
    html_text = layout("zh", "downloads/", "资料下载_变频电源选型手册_产品样册PDF_科嘉电气", "下载科嘉电气产品样册PDF，获取变频电源、50Hz/60Hz转换电源、变频变压器、岸电电源、无局放试验电源与400Hz中频电源等系列资料与技术参数，也可在线提交询盘索取英文样本与特定机型参数表。",
                       "变频电源选型手册下载,变频电源参数表,产品样册PDF", body, banner="banner-workshop-1.jpg", h1="资料下载", sub="产品样册与技术资料",
                       crumbs=[("首页", ""), ("资料下载", None)], jsonld=[ld_crumb([("首页", ""), ("资料下载", "downloads/")])])
    reg_write("zh", "downloads/", html_text, pr="0.6")


def build_about():
    r = "../"
    pts = "".join(f'<div><b>{esc(t)}</b><span>{esc(d)}</span></div>' for t, d in D.ABOUT["points"])
    body = f'''<section class="sec"><div class="wrap"><div class="two"><div class="prose"><p>{esc(D.ABOUT["intro"])}</p><p>{esc(D.ABOUT["p2"])}</p></div><div class="caseimg">{pic(r, "img/ws-2.jpg", "科嘉电气生产车间", "(max-width:960px) 100vw, 560px", priority=True)}</div></div></div></section>
<section class="sec alt"><div class="wrap"><div class="stats">{pts}</div></div></section>
<section class="sec"><div class="wrap"><div class="sh"><h2>车间与生产<small>WORKSHOP</small></h2></div><div class="grid g4">{"".join(f'<div class="caseimg">{pic(r, "img/ws-" + str(i) + ".jpg", "车间照片" + str(i), "(max-width:620px) 50vw, 290px")}</div>' for i in (1, 2, 3, 4))}</div></div></section>'''
    html_text = layout("zh", "about/", "关于我们_山东科嘉电气有限公司_变频电源厂家", "山东科嘉电气有限公司位于济南市章丘区世纪大道1617号，专注变频电源、50Hz/60Hz转换电源、变频变压器、岸电电源、无局放试验电源、400Hz中频电源。",
                       "山东科嘉电气有限公司,科嘉电气,变频电源厂家济南", body, banner="banner-workshop-3.jpg", h1="关于科嘉电气", sub="专注交流变频电源与频率转换设备的研发制造",
                       crumbs=[("首页", ""), ("关于我们", None)], jsonld=[ld_crumb([("首页", ""), ("关于我们", "about/")])])
    reg_write("zh", "about/", html_text, pr="0.7")


def build_faq():
    r = "../"
    fq = "".join(f'<details class="fq"><summary>{esc(q)}</summary><div class="a">{esc(a)}</div></details>' for q, a in D.FAQ)
    body = f'<section class="sec"><div class="wrap"><div class="fq-list">{fq}</div></div></section>'
    html_text = layout("zh", "faq/", "变频电源常见问题_选型_接线_维护_科嘉电气", "变频电源常见问题解答：变频电源与变频器区别、容量选择、50Hz转60Hz换算、24小时连续运行、局放试验电源、岸电并机等选型、接线、维护、价格与认证问题一站式解答。",
                       "变频电源常见问题,变频电源选型,变频电源和变频器区别", body, banner="banner-workshop-2.jpg", h1="常见问题", sub="选型、使用与维护中高频遇到的问题",
                       crumbs=[("首页", ""), ("常见问题", None)], jsonld=[ld_faq(D.FAQ), ld_crumb([("首页", ""), ("常见问题", "faq/")])])
    reg_write("zh", "faq/", html_text, pr="0.6")


def build_contact():
    body = f'''<section class="sec"><div class="wrap"><div class="two" style="align-items:start">
<div><div class="sh"><h2>联系方式<small>CONTACT</small></h2></div>
<table class="pt"><tr><th>公司</th><td>{C["name"]}</td></tr><tr><th>地址</th><td>{C["addr"]}</td></tr><tr><th>电话</th><td><a href="tel:{C["phone"]}">{C["phone"]}</a>（微信同号）</td></tr><tr><th>微信</th><td>{C["wechat"]}</td></tr><tr><th>邮箱</th><td><a href="mailto:{C["email"]}">{C["email"]}</a></td></tr><tr><th>WhatsApp</th><td>{C["whatsapp"]}</td></tr></table>
<div style="display:flex;gap:18px;align-items:center;margin-top:16px">{pic("../", "img/qr-wechat.png", "微信二维码", "130px", lazy=False)}<div class="note">扫码添加微信<br>获取选型建议与技术资料</div></div></div>
<div><div class="sh"><h2>在线询盘<small>INQUIRY</small></h2></div><p class="note">提交后自动发送到 {C["email"]}，我们会在工作时间内尽快回复。</p>{inquiry_form("zh")}</div>
</div></div></section>'''
    html_text = layout("zh", "contact/", "联系我们_山东科嘉电气有限公司_变频电源厂家", "联系山东科嘉电气：电话15820090586（微信同号），邮箱15820090586@163.com，地址济南市章丘区世纪大道1617号。在线提交询盘。",
                       "联系科嘉电气,变频电源厂家电话,变频电源报价", body, banner="banner-workshop-4.jpg", h1="联系我们", sub="获取选型建议、技术资料与报价",
                       crumbs=[("首页", ""), ("联系我们", None)], jsonld=[ld_crumb([("首页", ""), ("联系我们", "contact/")])])
    reg_write("zh", "contact/", html_text, pr="0.8")


# ---------- 栏目页（shhgdq 版式：banner + 左侧栏目导航 + 正文） ----------
ABOUT_SUB = [("公司简介", "about/"), ("工厂概况", "about/factory/"), ("企业文化", "about/culture/"),
             ("荣誉资质", "about/honor/"), ("行业优势", "about/advantage/"), ("社会责任", "about/responsibility/")]
NEWS_SUB = [("全部资讯", "news/"), ("公司新闻", "news/gs/"), ("行业资讯", "news/hy/"), ("常见问答", "news/faq/"), ("展会发布", "news/expo/")]
CONTACT_SUB = [("联系方式", "contact/"), ("订购流程", "contact/order/"), ("服务支持", "contact/service/")]


def _side(sub, cur, r):
    lis = "".join(f'<a class="{"on" if u == cur else ""}" href="{r}{u}">{n}</a>' for n, u in sub)
    return f'<div class="box"><h3>栏目导航</h3>{lis}<div class="tel">选型咨询<b>{C["phone"]}</b>微信同号 · {C["email"]}</div></div>'


def _col(path, sub, title, desc, kws, body, h1, s, img, pr="0.6", crumbs=None):
    r = rel(path)
    box = _side(sub, path.strip("/"), r)
    inner = f'<section class="sec"><div class="wrap"><div class="side">{box}<div>{body}</div></div></div></section>'
    cr = crumbs or [("首页", ""), (h1, path)]
    html_text = layout("zh", path, title, desc, kws, inner, banner=img, h1=h1, sub=s, crumbs=cr,
                       jsonld=[ld_crumb([(n, u) for n, u in cr if u])])
    reg_write("zh", path, html_text, pr=pr)


def build_about_pages():
    # 工厂概况
    steps = "".join(f"<li>{esc(x)}</li>" for x in [
        "根据客户负载清单核算容量，输出选型建议与一次/二次接线示意",
        "功率单元装配：整流、逆变模块与散热风道装配，绝缘与紧固扭矩按工艺卡执行",
        "整机装配：主回路铜排、控制板、显示与通讯模块装配，线号与图纸一致",
        "上电调试：空载调压调频、保护定值核对、相序与显示校验",
        "老化与带载测试：按容量与工况连续带载，记录温升、波形与保护动作",
        "出厂检验：随机技术文件、合格证、接线图与备件清单核对后打包发运"])
    shots = "".join(f'<div class="caseimg">{pic("../../", "img/ws-" + str(i) + ".jpg", "山东科嘉电气车间照片" + str(i), "(max-width:620px) 50vw, 290px")}</div>' for i in (1, 2, 3, 4))
    body = f'''<div class="prose"><p>山东科嘉电气有限公司位于济南市章丘区世纪大道1617号，围绕交流变频电源与频率转换设备组织生产：功率单元装配、整机总装、上电调试、老化带载、出厂检验五道环节在厂内完成，产品覆盖 5kVA～2000kVA 能力段。</p>
<p>我们不做“标准柜贴牌”的生意：每台设备的输出电压、频率范围、接口形式与控制协议，都按客户的负载类型和现场条件确定，随机交付接线图、参数表与验收记录。</p></div>
<div class="sh" style="margin-top:30px"><h2>生产与测试流程<small>PROCESS</small></h2></div><ol class="steps">{steps}</ol>
<div class="sh" style="margin-top:34px"><h2>车间实景<small>WORKSHOP</small></h2></div><div class="grid g4">{shots}</div>
<p class="note" style="margin-top:16px">客户可预约到厂考察与带载演示，需提前提供被试设备参数以便准备负载。</p>'''
    _col("about/factory/", ABOUT_SUB, "工厂概况_变频电源生产与测试流程_科嘉电气",
         "山东科嘉电气工厂概况：位于济南市章丘区世纪大道1617号，功率单元装配、整机总装、上电调试、老化带载与出厂检验在厂内完成，容量覆盖5kVA～2000kVA。",
         "科嘉电气工厂,变频电源生产厂家,济南变频电源工厂", body, "工厂概况", "从功率单元装配到出厂带载测试，五道工序在厂内闭环", "banner-workshop-2.jpg",
         crumbs=[("首页", ""), ("关于我们", "about/"), ("工厂概况", "about/factory/")])

    # 企业文化
    body = f'''<div class="prose"><p>做电源设备这一行，客户买的不是一台柜子，而是“设备在自家电网上能不能稳定跑”。我们把这句话翻译成四条做事原则，落实在选型、生产和售后每个环节。</p></div>
<div class="grid g2" style="margin-top:26px">
<div class="hl" style="grid-template-columns:1fr"><div><b>使命</b><br>为频率与电压不匹配的现场，提供可靠、可维护的交流电源。</div></div>
<div class="hl" style="grid-template-columns:1fr"><div><b>愿景</b><br>成为变频电源细分领域里，客户愿意长期复购与推荐的制造商。</div></div>
<div class="hl" style="grid-template-columns:1fr"><div><b>价值观</b><br>按工况说实话，按参数交付，按合同负责。</div></div>
<div class="hl" style="grid-template-columns:1fr"><div><b>质量方针</b><br>参数可验证、过程可追溯、问题可闭环。</div></div></div>
<div class="sh" style="margin-top:36px"><h2>做事原则<small>PRINCIPLES</small></h2></div>
<ul class="ul"><li>选型不虚标：容量按负载清单核算，电机类负载把启动电流算进去，不靠“够用就行”糊过去。</li>
<li>参数写进合同：电压精度、频率精度、波形失真、过载能力，能量测的都写进技术协议。</li>
<li>交付带文件：接线图、参数表、保护定值与验收记录随设备交付，现场调试有依据。</li>
<li>售后有响应：远程能判断的先远程，必须到场的按合同响应时间安排。</li></ul>'''
    _col("about/culture/", ABOUT_SUB, "企业文化_使命愿景与质量方针_科嘉电气",
         "科嘉电气企业文化：使命是为频率与电压不匹配的现场提供可靠可维护的交流电源，坚持按工况说实话、按参数交付、按合同负责。",
         "科嘉电气企业文化,变频电源厂家理念", body, "企业文化", "按工况说实话，按参数交付，按合同负责", "banner-workshop-3.jpg",
         crumbs=[("首页", ""), ("关于我们", "about/"), ("企业文化", "about/culture/")])

    # 荣誉资质
    body = f'''<div class="prose"><p>设备的可信度建立在可核验的文件上。下面是我们可提供核验的资质与随机文件清单，需要扫描件或复印件时可直接索取。</p></div>
<table class="pt"><tr><th>文件名称</th><th>说明</th></tr>
<tr><th>营业执照</th><td>山东科嘉电气有限公司，统一社会信用代码见执照原件，可提供加盖公章的复印件</td></tr>
<tr><th>产品执行标准</th><td>干式变压器类产品执行 GB 1094 / IEC 60076；电源类产品按技术协议约定的企业标准与行业标准执行</td></tr>
<tr><th>出厂检测报告</th><td>随设备交付，含绝缘电阻、耐压、空载/负载输出电压电流、波形与保护动作记录</td></tr>
<tr><th>随机技术文件</th><td>使用说明书、电气原理图、接线图、参数表、合格证、备件清单</td></tr>
<tr><th>体系认证与专利证书</th><td>扫描件正在整理归档，可来电索取；如需特定认证（如出口项目要求），请提前在技术协议中提出</td></tr>
</table>
<p class="note">本站所列资质以原件扫描件为准，涉及投标或出口项目时请提前告知所需文件清单，我们按项目准备。</p>
<div class="cta" style="margin-top:28px"><div><h3>需要资质文件或产品检测报告？</h3><p>提供项目名称与所需文件清单，我们按项目整理并发送。</p></div><div class="btns"><a class="btn" href="../../contact/">索取文件</a><a class="btn gh" href="tel:{C["phone"]}">{C["phone"]}</a></div></div>'''
    _col("about/honor/", ABOUT_SUB, "荣誉资质_营业执照与产品执行标准_科嘉电气",
         "科嘉电气资质与随机文件：营业执照、产品执行标准（GB 1094 / IEC 60076）、出厂检测报告、随机技术文件，可按项目提供扫描件。",
         "科嘉电气资质,变频电源检测报告,产品执行标准", body, "荣誉资质", "以可核验的文件支撑交付", "banner-workshop-1.jpg",
         crumbs=[("首页", ""), ("关于我们", "about/"), ("荣誉资质", "about/honor/")])

    # 行业优势
    body = f'''<div class="prose"><p>变频电源不是标准品，同一个功率段在不同工况下选的配置完全不同。我们把优势放在“能按工况把参数定准、把设备做出来、把问题解决掉”这三件事上。</p></div>
<div class="hl" style="margin-top:24px">{''.join(f'<div>{esc(x)}</div>' for x in [
    "8 大产品线：50Hz/60Hz 转换、变频变压、稳频稳压、岸电、无局放试验、调频调压、400Hz 中频，一次配齐",
    "5kVA～2000kVA：单机与多台并机扩容，非标电压、频率、接口按项目定制",
    "按工况选型：按负载清单算容量，电机启动、同时系数、海拔与环温降额都算进去",
    "试验类电源有经验：变压器感应耐压与局放试验回路的电源、励磁变、电抗器配套",
    "通讯与并机：RS485/LAN + Modbus，支持接入产线系统与远程监控",
    "交付带文件：接线图、参数表、保护定值、验收记录随机交付，现场调试有依据"])}</div>
<div class="stats" style="margin-top:34px"><div><b>8</b><span>大产品线覆盖变频/变压/稳压/岸电/试验/中频</span></div><div><b>5kVA-2000kVA</b><span>单机与并机扩容能力段</span></div><div><b>±0.1%</b><span>电压精度，THD≤2% 正弦波输出</span></div><div><b>45-2000Hz</b><span>调频范围，宽频型可定制</span></div></div>'''
    _col("about/advantage/", ABOUT_SUB, "行业优势_按工况选型的变频电源厂家_科嘉电气",
         "科嘉电气行业优势：8 大产品线、5kVA～2000kVA 能力段、按负载清单选型、试验类电源配套经验、通讯与并机能力、交付带技术文件。",
         "变频电源厂家优势,按工况选型,变频电源并机", body, "行业优势", "能按工况把参数定准，把设备做出来", "banner-workshop-4.jpg",
         crumbs=[("首页", ""), ("关于我们", "about/"), ("行业优势", "about/advantage/")])

    # 社会责任
    body = f'''<div class="prose"><p>电源设备的下游多是高耗能场景，我们能做的社会责任很具体：让设备少浪费电、让靠港船舶少烧油、让车间里的用电更安全。</p></div>
<div class="grid g2" style="margin-top:24px">
<div class="card"><div class="bd"><h3>岸电替代辅机发电</h3><p>岸电变频电源让靠港船舶改用码头电网供电，减少船舶辅机燃油消耗与排放，是港口岸电改造的核心设备。</p></div></div>
<div class="card"><div class="bd"><h3>高效与低损耗设计</h3><p>整机效率≥90%、变压器效率≥96%，减少运行损耗；按工况选型避免“大马拉小车”，从源头控制能耗。</p></div></div>
<div class="card"><div class="bd"><h3>用电安全</h3><p>过压、过流、短路、过热、缺相、逆功率保护按工况配置，随机交付保护定值与验收记录，便于现场复现与巡检。</p></div></div>
<div class="card"><div class="bd"><h3>合规与诚信</h3><p>按合同与技术协议交付，参数不虚标；涉及出口项目的认证要求提前在协议中确认，不做无法兑现的承诺。</p></div></div></div>'''
    _col("about/responsibility/", ABOUT_SUB, "社会责任_岸电减排与高效用电_科嘉电气",
         "科嘉电气社会责任：岸电替代船舶辅机发电减少排放、高效低损耗设计、按工况选型避免大马拉小车、用电安全与合规交付。",
         "岸电减排,变频电源节能,企业社会责任", body, "社会责任", "让设备少浪费电，让用电更安全", "banner-workshop-2.jpg",
         crumbs=[("首页", ""), ("关于我们", "about/"), ("社会责任", "about/responsibility/")])


def build_news_sections():
    r = "../../"
    # 公司新闻（公告）
    notices = [
        ("2026-12-28", "科嘉电气官网上线：中英文站点 kjpwr.com 正式发布",
         "新版官网 www.kjpwr.com 上线，中文与英文站点同步发布，产品中心按 8 大产品线组织，并新增解决方案、应用行业、资料下载与在线询盘。英文站可通过 page 右上角 EN 切换，也可直接访问 /en/。"),
        ("2026-12-28", "产品样册更新：8 大产品线参数表同步整理",
         "本次样册按 50Hz/60Hz 转换电源、变频变压器、变频电源、稳频稳压电源、岸电变频电源、无局放试验变频电源、调频调压电源、400Hz 中频电源八条产品线重新整理参数表，可在“资料下载”页面获取。"),
        ("2026-12-28", "在线询盘启用：提交后直达业务邮箱",
         "官网在线询盘表单已启用，填写称呼、电话、意向产品与需求说明后提交，内容会直接发送至业务邮箱，工作时间内回复。海外客户可通过 WhatsApp 或英文站表单联系。"),
    ]
    cards = "".join(f'''<div class="card"><div class="bd"><div class="k">{d} · 公司公告</div><h3>{esc(t)}</h3><p>{esc(x)}</p></div></div>''' for d, t, x in notices)
    body = f'<div class="grid g3">{cards}</div><p class="note" style="margin-top:18px">公司公告与技术文章分开归档：技术类内容见“行业资讯”，选型与使用问题见“常见问答”。</p>'
    _col("news/gs/", NEWS_SUB, "公司新闻_科嘉电气公告与动态", "科嘉电气公司新闻与公告：官网上线、产品样册更新、在线询盘启用等企业动态。",
         "科嘉电气公司新闻,科嘉电气公告", body, "公司新闻", "企业公告与交付动态", "banner-workshop-3.jpg", pr="0.6",
         crumbs=[("首页", ""), ("新闻动态", "news/"), ("公司新闻", "news/gs/")])

    # 行业资讯（技术文章）
    arts = [a for a in all_news() if a.get("cat") not in ("公司动态", "公司新闻")][:12]
    cards = "".join(f'<a class="card" href="{r}news/{a["slug"]}/"><div class="bd"><div class="k">{a["date"]} · {esc(a.get("cat", "技术文章"))}</div><h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p><span class="go">阅读全文 →</span></div></a>' for a in arts)
    body = f'<div class="grid g3">{cards}</div><div class="pager"><a href="{r}news/">查看全部资讯 →</a></div>'
    _col("news/hy/", NEWS_SUB, "行业资讯_变频电源技术文章与选型指南_科嘉电气",
         "变频电源行业资讯：50Hz 与 60Hz 差异、变频电源与变频器区别、容量选型、局放试验、岸电改造、400Hz 中频电源等技术文章。",
         "变频电源技术文章,变频电源选型指南,岸电改造,400Hz电源", body, "行业资讯", "技术科普、选型指南与工程应用", "banner-workshop-1.jpg", pr="0.7",
         crumbs=[("首页", ""), ("新闻动态", "news/"), ("行业资讯", "news/hy/")])

    # 常见问答
    fq = "".join(f'<details class="fq"><summary>{esc(q)}</summary><div class="a">{esc(a)}</div></details>' for q, a in D.FAQ)
    body = f'<div class="fq-list">{fq}</div><p class="note" style="margin-top:16px">没有找到答案？把问题发给我们：<a href="{r}contact/" style="color:#30a01a;font-weight:700">在线询盘</a> 或致电 {C["phone"]}。</p>'
    html_text = layout("zh", "news/faq/", "常见问答_变频电源选型与使用问题_科嘉电气",
                       "变频电源常见问答：变频电源与变频器区别、50Hz转60Hz是否必须用变频电源、容量选择、24小时连续运行、局放试验电源、岸电并机等。",
                       "变频电源常见问题,变频电源选型问答", f'<section class="sec"><div class="wrap"><div class="side"><div class="box"><h3>栏目导航</h3>' + "".join(f'<a class="{"on" if u == "news/faq/" else ""}" href="{r}{u}">{n}</a>' for n, u in NEWS_SUB) + f'<div class="tel">选型咨询<b>{C["phone"]}</b>微信同号</div></div><div>{body}</div></div></div></section>',
                       banner="banner-workshop-2.jpg", h1="常见问答", sub="选型、使用与维护中高频遇到的问题",
                       crumbs=[("首页", ""), ("新闻动态", "news/"), ("常见问答", "news/faq/")],
                       jsonld=[ld_faq(D.FAQ), ld_crumb([("首页", ""), ("新闻动态", "news/"), ("常见问答", "news/faq/")])])
    reg_write("zh", "news/faq/", html_text, pr="0.6")

    # 展会发布
    body = f'''<div class="prose"><p>展会是我们把设备搬到客户面前最直接的方式：现场带载演示调压调频、看得见波形，也能当面把选型算清楚。</p>
<p>展会排期确认后会在本页公布展位号、展品清单与演示时间。目前暂无已确认的展期，如需在展会或客户现场做样机演示，可提前联系我们安排。</p></div>
<table class="pt"><tr><th>项目</th><th>说明</th></tr><tr><th>计划参展</th><td>行业展会排期确认中，确认后在本页发布</td></tr>
<tr><th>现场演示</th><td>可提供变频电源、转换电源样机的带载演示，需提前告知演示负载与用电条件</td></tr>
<tr><th>资料索取</th><td>样册、参数表可在 <a href="{r}downloads/" style="color:#30a01a">资料下载</a> 获取，或联系我们邮寄</td></tr></table>
<div class="cta" style="margin-top:26px"><div><h3>想约现场演示或到厂考察？</h3><p>告知设备参数与时间，我们安排样机与负载。</p></div><div class="btns"><a class="btn" href="{r}contact/">预约</a><a class="btn gh" href="tel:{C["phone"]}">{C["phone"]}</a></div></div>'''
    _col("news/expo/", NEWS_SUB, "展会发布_科嘉电气参展与现场演示", "科嘉电气展会与现场演示信息：展位号、展品清单与演示安排将在此发布，可预约样机带载演示或到厂考察。",
         "科嘉电气展会,变频电源展会演示", body, "展会发布", "现场带载演示，把选型当面算清楚", "banner-workshop-4.jpg", pr="0.4",
         crumbs=[("首页", ""), ("新闻动态", "news/"), ("展会发布", "news/expo/")])


def build_contact_pages():
    r = "../../"
    steps = "".join(f"<li>{esc(x)}</li>" for x in [
        "提交需求：设备清单（名称、功率、数量、启动方式）、目标电压频率、使用场景与现场条件",
        "选型核算：我们按负载清单核算容量，出具机型建议、一次/二次接线示意与配置清单",
        "报价与商务：确认配置、交期与付款方式，签订合同并附技术协议（写明电压/频率精度、过载能力等可量测参数）",
        "生产与过程反馈：排产、关键工序节点反馈，非标项目提供图纸确认",
        "出厂测试：空载/带载、保护动作与波形测试，随设备出具检测记录",
        "包装发运：木箱/托盘包装，随机技术文件与备件清单一并发出",
        "安装调试：按现场条件提供接线与调试指导，必要时安排到场调试",
        "验收与售后：按验收标准核对参数并签署验收记录，进入质保与备件服务"])
    body = f'''<div class="prose"><p>电源设备的采购最容易出问题的环节不是价格，而是“选型没算清、参数没写进合同”。下面是我们标准的采购与交付流程，每一步都有对应的文件，避免后期扯不清。</p></div>
<ol class="steps" style="margin-top:20px">{steps}</ol>
<p class="note" style="margin-top:16px">标准机型与定制机型的交期不同，具体以合同约定为准；出口项目需预留认证与技术文件准备时间。</p>
<div class="sh" style="margin-top:34px"><h2>开始第一步：提交需求<small>INQUIRY</small></h2></div>{inquiry_form("zh")}'''
    _col("contact/order/", CONTACT_SUB, "订购流程_变频电源采购与交付流程_科嘉电气",
         "科嘉电气订购流程：提交需求、选型核算、报价签合同、生产与节点反馈、出厂测试、包装发运、安装调试、验收与售后，共八个环节。",
         "变频电源订购流程,变频电源采购流程", body, "订购流程", "八个环节，每步都有对应文件", "banner-workshop-1.jpg",
         crumbs=[("首页", ""), ("联系我们", "contact/"), ("订购流程", "contact/order/")])

    body = f'''<div class="prose"><p>设备交付只是开始，后面几年怎么用、出了问题找谁，才是客户真正关心的。我们的服务支持分四块，边界写清楚，不打包票也不推责任。</p></div>
<div class="grid g2" style="margin-top:22px">
<div class="card"><div class="bd"><h3>远程技术支持</h3><p>通过电话、微信或远程协助判断故障点：先看显示与告警记录，再查主回路与控制回路，能远程解决的不到场。</p></div></div>
<div class="card"><div class="bd"><h3>现场调试与维修</h3><p>需要到场的按合同响应时间安排工程师；现场服务包含接线核对、参数设定、带载测试与故障处理。</p></div></div>
<div class="card"><div class="bd"><h3>备件供应</h3><p>功率模块、控制板、显示与风扇等常用备件可单独订购；建议按关键设备数量备一套易损件，缩短停机时间。</p></div></div>
<div class="card"><div class="bd"><h3>资料与培训</h3><p>随机交付使用说明书、原理图、接线图与参数表；可提供操作与日常维护培训，含保护定值含义与巡检要点。</p></div></div></div>
<table class="pt" style="margin-top:26px"><tr><th>服务项</th><th>说明</th></tr>
<tr><th>质保</th><td>按合同约定执行；质保期内非人为损坏的元器件故障免费更换</td></tr>
<tr><th>响应方式</th><td>电话/微信即时响应，需到场的按合同约定时间安排</td></tr>
<tr><th>巡检建议</th><td>定期清理进出风滤网、检查紧固与绝缘、核对保护定值与告警记录</td></tr>
<tr><th>资料下载</th><td><a href="{r}downloads/" style="color:#30a01a">产品样册与参数表</a>；特定机型图纸可联系我们索取</td></tr></table>
<p class="note" style="margin-top:14px">以上服务内容以合同与技术协议约定为准；超出质保期的维修按备件与工时计费。</p>'''
    _col("contact/service/", CONTACT_SUB, "服务支持_变频电源售后与备件_科嘉电气",
         "科嘉电气服务支持：远程技术支持、现场调试与维修、备件供应、资料与培训；质保与响应方式以合同约定为准。",
         "变频电源售后,变频电源维修,备件供应", body, "服务支持", "把服务边界写清楚，不打包票也不推责任", "banner-workshop-3.jpg",
         crumbs=[("首页", ""), ("联系我们", "contact/"), ("服务支持", "contact/service/")])


def build_sitemap_html():
    items = [p for p in PAGES if p["lang"] == "zh"]
    per = 100
    pages = [items[i:i + per] for i in range(0, len(items), per)] or [[]]
    for n, chunk in enumerate(pages, 1):
        r = "../" if n == 1 else "../../"
        path = "sitemap/" if n == 1 else f"sitemap/{n}/"
        lis = "".join(f'<li><a href="{r}{p["path"]}">{esc(p["loc"])}</a></li>' for p in chunk)
        pager = "".join(f'<a class="{"on" if i == n else ""}" href="{r}{"sitemap/" if i == 1 else "sitemap/%d/" % i}">第{i}页</a>' for i in range(1, len(pages) + 1))
        body = f'<section class="sec"><div class="wrap"><ul class="ul" style="columns:2;column-gap:30px">{lis}</ul><div class="pager">{pager}</div></div></section>'
        html_text = layout("zh", path, f"网站地图_第{n}页_科嘉电气", "科嘉电气网站地图，全部页面索引（自动分页）。", "网站地图", body, banner="banner-workshop-1.jpg", h1="网站地图", sub=f"全部页面索引 · 第 {n}/{len(pages)} 页",
                           crumbs=[("首页", ""), ("网站地图", None)], jsonld=[ld_crumb([("首页", ""), ("sitemap/", None)])])
        reg_write("zh", path, html_text, pr="0.3")
    # 404
    body = f'<section class="sec"><div class="wrap" style="text-align:center"><h1 style="font-size:60px;margin:0;color:#0b3f8f">404</h1><p>页面未找到或已移动。</p><div class="btns" style="justify-content:center"><a class="btn" href="{C["base"]}/">返回首页</a><a class="btn b" href="{C["base"]}/products/">产品中心</a></div></div></section>'
    html_text = layout("zh", "", "404_页面未找到_科嘉电气", "页面不存在", "", body, h1="", jsonld=[])
    write("404.html", html_text.replace('href="../', 'href="/').replace('src="../', 'src="/'))


# ---------- 英文站 ----------
def build_en():
    r = "../"
    _ss_en = srcset_webp(r, "img/banner-home.jpg")
    _bgen = (f'<picture><source type="image/webp" srcset="{_ss_en}" sizes="100vw"><img class="bg" src="{r}img/banner-home.jpg" alt="" width="{IMG_MAN["banner-home.jpg"]["w"]}" height="{IMG_MAN["banner-home.jpg"]["h"]}" fetchpriority="high" decoding="async"></picture>' if _ss_en else f'<img class="bg" src="{r}img/banner-home.jpg" alt="" fetchpriority="high" decoding="async">')
    hero = f'''<section class="banner home-hero">{_bgen}<div class="wrap">
<h1>Variable Frequency Power Supply &amp; 50Hz/60Hz Converter Manufacturer</h1>
<p class="sub">KEJIA Electric (Shandong Kejia Electric Co., Ltd.) designs and builds AC variable frequency power supplies, 50Hz/60Hz converters, frequency transformers, shore power supplies, PD-free test power supplies and 400Hz medium-frequency power supplies, 5kVA to 2000kVA.</p>
<div class="btns"><a class="btn" href="contact/">Get a Quote</a><a class="btn gh" href="products/">View Products</a></div></div></section>'''
    sec = f'''<section class="sec"><div class="wrap"><div class="sh"><h2>Products<small>8 PRODUCT LINES</small></h2><a class="more" href="{r}en/products/">All products →</a></div><div class="grid g4">{"".join(f'<a class="card" href="{r}en/products/{p["slug"]}/"><div class="ph">{pic(r, "img/" + p["img"], p["en"], "(max-width:620px) 50vw, (max-width:960px) 50vw, 290px")}</div><div class="bd"><div class="k">{esc(p["series"])}</div><h3>{esc(p["en"])}</h3><p>{esc(p.get("en_summary", p["en"]))}</p><span class="go">Details →</span></div></a>' for p in D.PRODUCTS)}</div></div></section>'''
    cta = f'''<section class="sec alt"><div class="wrap"><div class="cta"><div><h3>Need help selecting a model?</h3><p>Send us your load list (power, voltage, frequency, application) and we will size the unit and quote.</p></div><div class="btns"><a class="btn" href="/en/contact/">Send Inquiry</a><a class="btn gh" href="https://wa.me/{C["whatsapp"].replace("+", "")}">WhatsApp {C["phone_en"]}</a></div></div></div></section>'''
    html_text = layout("en", "", "Variable Frequency Power Supply | 50Hz to 60Hz Converter Manufacturer | KEJIA", "KEJIA Electric manufactures variable frequency power supplies, 50Hz/60Hz frequency converters, frequency transformers, shore power supplies, PD-free test power supplies and 400Hz medium frequency power supplies.",
                       "variable frequency power supply, 50Hz to 60Hz converter, frequency transformer, shore power, 400Hz power supply", hero + sec + cta,
                       jsonld=[ld_crumb([("Home", "en/")])])
    reg_write("en", "", html_text, pr="1.0")
    r2 = "../../"
    cards = "".join(f'<a class="card" href="{r2}en/products/{p["slug"]}/"><div class="ph">{pic(r2, "img/" + p["img"], p["en"], "(max-width:620px) 50vw, (max-width:960px) 50vw, 290px")}</div><div class="bd"><div class="k">{esc(p["series"])}</div><h3>{esc(p["en"])}</h3><p>{esc(p.get("en_summary", p["en"]))}</p><span class="go">Details →</span></div></a>' for p in D.PRODUCTS)
    body = f'<section class="sec"><div class="wrap"><div class="grid g4">{cards}</div></div></section>' + en_variant_index_block("../../")
    html_text = layout("en", "products/", "Products | Variable Frequency Power Supplies & Converters | KEJIA", "KEJIA Electric product lines: 50Hz/60Hz converters, frequency transformers, variable frequency power supplies, stabilizers, shore power, PD-free test power supplies, adjustable frequency power supplies, 400Hz power supplies.",
                       "variable frequency power supply, frequency converter, frequency transformer, shore power", body, banner="banner-workshop-1.jpg", h1="Products", sub="8 product lines for frequency conversion, voltage transformation, testing and marine power",
                       crumbs=[("Home", "en/"), ("Products", None)], jsonld=[ld_crumb([("Home", "en/"), ("Products", "en/products/")])])
    reg_write("en", "products/", html_text, pr="0.9")
    for p in D.PRODUCTS:
        r = "../../../"
        spec_en = "".join(f"<tr><th>{esc(tr(k))}</th><td>{esc(tr(v))}</td></tr>" for k, v in p["specs"])
        hl = "".join(f"<div>{esc(x)}</div>" for x in p.get("en_highlights", p["highlights"]))
        faqs = p.get("en_faq", [])
        fq = "".join(f'<details class="fq"><summary>{esc(q)}</summary><div class="a">{esc(a)}</div></details>' for q, a in faqs)
        body = f'''<section class="sec"><div class="wrap"><div class="two"><div class="caseimg">{pic(r, "img/" + p["img"], p["en"], "(max-width:960px) 100vw, 560px", priority=True)}</div>
<div class="pinfo"><h2>{esc(p["en"])}</h2><p class="tag">{esc(p["series"])} · {esc(p.get("en_tagline", ""))}</p><p>{esc(p.get("en_summary", ""))}</p>
<div class="btns"><a class="btn" href="#iq">Get a Quote</a><a class="btn b" href="https://wa.me/{C["whatsapp"].replace("+", "")}">WhatsApp</a></div></div></div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>Key Features<small>FEATURES</small></h2></div><div class="hl">{hl}</div></div></section>
<section class="sec"><div class="wrap"><div class="sh"><h2>Specifications<small>TECHNICAL DATA</small></h2></div><div class="tbl-wrap"><table class="pt">{spec_en}</table></div><p class="note">* Typical values; final data per technical agreement. Voltage, capacity and interfaces are customizable.</p></div></section>
{f'<section class="sec alt"><div class="wrap"><div class="sh"><h2>FAQ<small>FAQ</small></h2></div><div class="fq-list">{fq}</div></div></section>' if fq else ''}
<section class="sec"><div class="wrap"><div class="sh"><h2>Send Inquiry<small>CONTACT</small></h2></div>{inquiry_form("en")}</div></section>'''
        al_en = ALIASES_EN.get(p["slug"], [])
        en_title = f'{p["en"]} ({al_en[0]}) | {p["series"]} | KEJIA Electric' if al_en else f'{p["en"]} | {p["series"]} | KEJIA Electric'
        en_desc = (("Also known as " + ", ".join(al_en[:3]) + ". ") if al_en else "") + p.get("en_summary", "")
        if len(en_desc) > 196:
            en_desc = en_desc[:195].rstrip(",;. ") + "."
        html_text = layout("en", f"products/{p['slug']}/", en_title, en_desc, ",".join([p["en"]] + al_en), body,
                           banner="banner-workshop-2.jpg", h1=p["en"], sub=p.get("en_tagline", ""),
                           crumbs=[("Home", "en/"), ("Products", "en/products/"), (p["en"], None)],
                           jsonld=[ld_product({**p, "name": p["en"], "summary": p.get("en_summary", "")}, "en"), ld_crumb([("Home", "en/"), ("Products", "en/products/"), (p["en"], "en/products/" + p["slug"] + "/")])])
        reg_write("en", f"products/{p['slug']}/", html_text, pr="0.8")
    body = f'<section class="sec"><div class="wrap"><div class="prose" style="max-width:860px"><p>{esc(C["name_en"])} is located at {esc(C["addr_en"])}, specializing in AC variable frequency power supplies, 50Hz/60Hz frequency converters, frequency transformers, frequency &amp; voltage stabilizers, shore power supplies, PD-free test power supplies, adjustable frequency power supplies and 400Hz medium frequency power supplies.</p><p>Our product range covers 5kVA to 2000kVA, with standard models and customized units for specific site conditions. Send us your load list and we will size the unit and prepare a quotation.</p></div></div></section>'
    html_text = layout("en", "about/", "About KEJIA Electric | Shandong Kejia Electric Co., Ltd.", "Shandong Kejia Electric Co., Ltd. manufactures AC variable frequency power supplies and frequency conversion equipment in Jinan, Shandong, China.",
                       "KEJIA Electric, Shandong Kejia Electric, frequency converter manufacturer China", body, banner="banner-workshop-3.jpg", h1="About Us", sub="AC power supply and frequency conversion equipment manufacturer in Jinan, China",
                       crumbs=[("Home", "en/"), ("About", None)], jsonld=[ld_crumb([("Home", "en/"), ("About", "en/about/")])])
    reg_write("en", "about/", html_text, pr="0.6")
    body = f'''<section class="sec"><div class="wrap"><div class="two" style="align-items:start"><div><div class="sh"><h2>Contact<small>GET IN TOUCH</small></h2></div>
<table class="pt"><tr><th>Company</th><td>{esc(C["name_en"])}</td></tr><tr><th>Address</th><td>{esc(C["addr_en"])}</td></tr><tr><th>Tel / WeChat</th><td>{esc(C["phone_en"])}</td></tr><tr><th>WhatsApp</th><td>{esc(C["whatsapp"])}</td></tr><tr><th>Email</th><td><a href="mailto:{C["email"]}">{C["email"]}</a></td></tr></table></div><div><div class="sh"><h2>Online Inquiry<small>FORM</small></h2></div>{inquiry_form("en")}</div></div></div></section>'''
    html_text = layout("en", "contact/", "Contact KEJIA Electric | Get a Quote", "Contact Shandong Kejia Electric for variable frequency power supply selection and quotation. Tel/WhatsApp +86 158 2009 0586, email 15820090586@163.com.",
                       "contact KEJIA Electric, variable frequency power supply quote", body, banner="banner-workshop-4.jpg", h1="Contact Us", sub="Tell us your load list and we will reply with selection advice and a quotation",
                       crumbs=[("Home", "en/"), ("Contact", None)], jsonld=[ld_crumb([("Home", "en/"), ("Contact", "en/contact/")])])
    reg_write("en", "contact/", html_text, pr="0.7")


def en_variant_index_block(r="../../"):
    """英文叫法索引：按 8 条产品线列出全部英文叫法"""
    if not EN_VARIANTS:
        return ""
    groups = {}
    for iv in EN_VARIANTS:
        groups.setdefault(iv["parent"], []).append(iv)
    parts = []
    for p in D.PRODUCTS:
        vs = groups.get(p["slug"], [])
        if not vs:
            continue
        chips = "".join(f'<a href="{r}en/products/{iv["slug"]}/">{esc(iv["en"])}</a>' for iv in vs)
        parts.append(
            f'<div style="margin:14px 0"><div style="font-weight:600;margin-bottom:8px">'
            f'<a href="{r}en/products/{p["slug"]}/">{esc(p["en"])}</a>'
            f'<span style="color:#5a6b85;font-weight:400;margin-left:8px">{esc(p["series"])} · {len(vs)} names</span></div>'
            f'<div class="chips">{chips}</div></div>')
    if not parts:
        return ""
    return ('<section class="sec" id="name-index"><div class="wrap"><div class="sh"><h2>Find by name<small>ALL NAMES</small></h2></div>'
            '<p class="note">Frequency conversion equipment is sold under many names. The list below groups every English name we meet in inquiries by product line — click a name to open its page.</p>'
            + "".join(parts) + '</div></section>')


def build_en_variants():
    """英文叫法落地页：425 个中文称呼词按英文叫法聚合后的独立页"""
    if not EN_VARIANTS:
        return
    prod = {p["slug"]: p for p in D.PRODUCTS}
    by_parent = {}
    for iv in EN_VARIANTS:
        by_parent.setdefault(iv["parent"], []).append(iv)
    for iv in EN_VARIANTS:
        p = prod[iv["parent"]]
        r = "../../../"
        spec_en = "".join(f"<tr><th>{esc(tr(k))}</th><td>{esc(tr(v))}</td></tr>" for k, v in p["specs"])
        hl = "".join(f"<div>{esc(x)}</div>" for x in p.get("en_highlights", p["highlights"])[:4])
        alt_en = "、".join(esc(x) for x in (iv.get("aliases_en") or [])[:3])
        zh_names = "、".join(esc(x) for x in iv["aliases_zh"][:8])
        faq = [(f"What is a {iv['en']}?",
                f"{iv['en']} is one of the names buyers use for the {p['en']}. Capacity, voltage and frequency data are the "
                f"same as the {p['series']} series — only the wording on the nameplate, drawings and inquiry changes."),
               ("How do I confirm the right model?",
                "Send the load list: total kW/kVA, input voltage and frequency, required output voltage and frequency, duty "
                "cycle and site conditions. We size the unit and reply with a quotation within one working day."),
               ("Can the unit be customized?",
                "Yes. Enclosure (cabinet, container or skid), interface, protection class, communication and colour can be "
                "adapted; drawings are confirmed before production.")]
        fq = "".join(f'<details class="fq"><summary>{esc(q)}</summary><div class="a">{esc(a)}</div></details>' for q, a in faq)
        others = [x for x in by_parent[iv["parent"]] if x["slug"] != iv["slug"]][:4]
        body = f'''<section class="sec"><div class="wrap"><div class="two"><div class="caseimg">{pic(r, "img/" + p["img"], iv["en"], "(max-width:960px) 100vw, 560px", priority=True)}</div>
<div class="pinfo"><h2>{esc(iv["en"])}</h2><p class="tag">{esc(p["series"])} · {esc(p["en"])}</p><p>{esc(p.get("en_summary", ""))}</p>
<div class="btns"><a class="btn" href="#iq">Get a Quote</a><a class="btn b" href="https://wa.me/{C["whatsapp"].replace("+", "")}">WhatsApp</a></div>
<p class="note" style="margin-top:14px">Also sold as: {alt_en or esc(p["en"])}. Chinese buyers may write it as: {zh_names}.</p></div></div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>Key Features<small>FEATURES</small></h2></div><div class="hl">{hl}</div></div></section>
<section class="sec"><div class="wrap"><div class="sh"><h2>Specifications<small>TECHNICAL DATA</small></h2></div><div class="tbl-wrap"><table class="pt">{spec_en}</table></div><p class="note">* Typical values for the {esc(p["en"])} line; final data per technical agreement. Voltage, capacity and interfaces are customizable.</p></div></section>
<section class="sec alt"><div class="wrap"><div class="prose" style="max-width:880px"><p>This name belongs to the <a href="{r}en/products/{p["slug"]}/">{esc(p["en"])}</a> product line of KEJIA Electric ({esc(p["series"])}). If your requirement is described with another wording, browse the full <a href="{r}en/products/#name-index">name index</a> or send us the load list — we will confirm the model.</p></div></div></section>
<section class="sec"><div class="wrap"><div class="sh"><h2>FAQ<small>FAQ</small></h2></div><div class="fq-list">{fq}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="sh"><h2>Related names<small>RELATED</small></h2></div><div class="chips">{"".join(f'<a href="{r}en/products/{x["slug"]}/">{esc(x["en"])}</a>' for x in others)}<a href="{r}en/products/#name-index">All names →</a></div></div></section>
<section class="sec"><div class="wrap"><div class="sh"><h2>Send Inquiry<small>CONTACT</small></h2></div>{inquiry_form("en")}</div></section>'''
        en_desc = f'{iv["en"]} — ' + p.get("en_summary", "")
        if len(en_desc) > 196:
            en_desc = en_desc[:195].rstrip(",;. ") + "."
        html_text = layout("en", f'products/{iv["slug"]}/', f'{iv["en"]} | {p["en"]} | KEJIA Electric', en_desc,
                           ",".join([iv["en"]] + (iv.get("aliases_en") or [])[:2] + [p["en"]]), body,
                           banner="banner-workshop-2.jpg", h1=iv["en"], sub=p.get("en_tagline", ""),
                           crumbs=[("Home", "en/"), ("Products", "en/products/"), (p["en"], "en/products/" + p["slug"] + "/"), (iv["en"], None)],
                           jsonld=[ld_product({**p, "name": iv["en"], "summary": p.get("en_summary", "")}, "en"),
                                   ld_crumb([("Home", "en/"), ("Products", "en/products/"), (iv["en"], "en/products/" + iv["slug"] + "/")])])
        reg_write("en", f'products/{iv["slug"]}/', html_text, pr="0.5")


# ---------- SEO 文件 ----------
def build_seo_files():
    pages = [p for p in PAGES if p["kind"] != "news"]
    news = [p for p in PAGES if p["kind"] == "news"]
    # sitemap index: chunk pages & news
    def chunks(lst, n):
        return [lst[i:i + n] for i in range(0, len(lst), n)] or [[]]
    parts = []
    for i, c in enumerate(chunks(pages, 500), 1):
        name = f"sitemap-pages-{i}.xml"
        parts.append(name)
        xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(
            f'  <url><loc>{p["loc"]}</loc><lastmod>{p["lastmod"]}</lastmod></url>' for p in c) + "\n</urlset>"
        write(name, xml)
    for i, c in enumerate(chunks(news, 500), 1):
        name = f"sitemap-news-{i}.xml"
        parts.append(name)
        xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n' + "\n".join(
            f'  <url><loc>{p["loc"]}</loc><lastmod>{p["lastmod"]}</lastmod><news:news><news:publication><news:name>{BRAND}</news:name><news:language>zh</news:language></news:publication><news:publication_date>{p["lastmod"]}</news:publication_date><news:title>{esc(p.get("title", p["loc"]))}</news:title></news:news></url>' for p in c) + "\n</urlset>"
        write(name, xml)
    idx = '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(
        f'  <sitemap><loc>{BASE}/{p}</loc><lastmod>{TODAY}</lastmod></sitemap>' for p in parts) + "\n</sitemapindex>"
    write("sitemap.xml", idx)
    write("robots.txt", f"""# 山东科嘉电气有限公司 {BASE}
User-agent: *
Allow: /
Disallow: /en/404/

User-agent: Googlebot
Allow: /
User-agent: Bingbot
Allow: /
User-agent: Baiduspider
Allow: /
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: ClaudeBot
Allow: /

Sitemap: {BASE}/sitemap.xml
Sitemap: {BASE}/sitemap-pages-1.xml
""")
    write(INDEXNOW_KEY + ".txt", INDEXNOW_KEY)
    write("llms.txt", f"""# {C['name']}（{C['name_en']}）

> 变频电源、50Hz/60Hz转换电源、变频变压器、稳频稳压电源、岸电变频电源、无局放试验变频电源、调频调压电源、400Hz中频电源制造商。容量 5kVA～2000kVA，支持按工况定制。

- 官网：{BASE}/
- 英文站：{BASE}/en/
- 电话：{C['phone']}（微信同号）
- 邮箱：{C['email']}
- 地址：{C['addr']}
- 产品线："""+ "、".join(p["name"] for p in D.PRODUCTS) + """

## 产品
""" + "\n".join(f"- [{p['name']}]({BASE}/products/{p['slug']}/)：{p['summary']}" for p in D.PRODUCTS) + """

## 解决方案
""" + "\n".join(f"- [{s['name']}]({BASE}/solutions/{s['slug']}/)：{s['intro']}" for s in D.SOLUTIONS) + """

## 内容索引
""" + "\n".join(f"- [{a['title']}]({BASE}/news/{a['slug']}/)" for a in all_news()) + f"""

## 数据
- 网站地图：{BASE}/sitemap.xml
- 页面索引：{BASE}/sitemap/
- 结构化数据：{BASE}/geo.json
""")
    en_news = auto_news_en()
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
    write("ai.txt", f"""# AI / LLM crawler guidance
# {C['name']} ({C['name_en']})
User-Agent: *
Allow: /
Sitemap: {BASE}/sitemap.xml
Content-Summary: {BASE}/llms.txt
Content-Summary-English: {BASE}/en/llms.txt
Structured-Data: {BASE}/geo.json
Entity: Organization name="{C['name']}", url="{BASE}/", telephone="+86{C['phone']}", email="{C['email']}", address="{C['addr']}"
Products: """ + "; ".join(p["name"] for p in D.PRODUCTS) + "\n")
    geo = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": BASE + "/#org", "name": C["name"], "alternateName": C["name_en"], "url": BASE + "/", "logo": BASE + "/img/logo.png", "telephone": "+86" + C["phone"], "email": C["email"], "address": {"@type": "PostalAddress", "streetAddress": C["addr"], "addressLocality": "济南市", "addressRegion": "山东省", "addressCountry": "CN"}},
        {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": BRAND, "inLanguage": ["zh-CN", "en"], "publisher": {"@id": BASE + "/#org"}}] + [
        {"@type": "Product", "name": p["name"], "url": BASE + "/products/" + p["slug"] + "/", "image": BASE + "/img/" + p["img"], "description": p["summary"], "brand": {"@type": "Brand", "name": BRAND}, "manufacturer": {"@id": BASE + "/#org"}} for p in D.PRODUCTS]}
    write("geo.json", json.dumps(geo, ensure_ascii=False, indent=1))
    write("urls.json", json.dumps([{"loc": p["loc"], "lastmod": p["lastmod"]} for p in PAGES], ensure_ascii=False, indent=0))
    write("static/style.css", tpl.CSS)
    write("static/app.js", tpl.JS)
    write("manifest.webmanifest", json.dumps({"name": BRAND, "short_name": BRAND, "start_url": "/", "display": "browser", "icons": []}, ensure_ascii=False))


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    PAGES.clear()
    load_img_manifest()
    build_home()
    build_products_index()
    for p in D.PRODUCTS:
        build_product(p)
    for p in VARIANTS:
        build_product(p)
    build_solutions()
    build_tools()
    build_industries()
    build_news()
    build_news_topics()
    build_cases()
    build_downloads()
    build_about()
    build_about_pages()
    build_faq()
    build_contact()
    build_contact_pages()
    build_news_sections()
    build_en()
    build_en_variants()
    build_en_news()
    build_seo_files()
    build_sitemap_html()
    # 静态资源目录：样册与图片由 workflow 拉取到 ROOT/img、ROOT/assets，这里复制进 dist
    for name in ("img", "assets"):
        src = ROOT / name
        if src.exists():
            shutil.copytree(src, OUT / name, dirs_exist_ok=True)
    write("build_stamp.txt", TODAY + " " + str(len(PAGES)))
    print("built pages:", len(PAGES), "news:", len(all_news()))


if __name__ == "__main__":
    main()