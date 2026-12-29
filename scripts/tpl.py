# -*- coding: utf-8 -*-
"""shhgdq 版式模板：绿色主色 + 1200 栅格 + 六大板块下拉导航 + 固定头部"""

CSS = """
:root{--b:#30a01a;--b2:#26890f;--bd:#1f6b10;--acc:#f39800;--ink:#333;--mut:#666;--line:#e5e5e5;--bg:#f5f5f5}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:15px/1.75 "Microsoft YaHei","PingFang SC","Noto Sans CJK SC",Arial,sans-serif;color:var(--ink);background:#fff;min-width:0}
a{color:inherit;text-decoration:none}img{max-width:100%;height:auto;display:block}
.wrap{width:1200px;max-width:100%;margin:0 auto;padding:0 20px}
.topbar{background:#f5f5f5;border-bottom:1px solid #ececec;color:#777;font-size:13px;padding:7px 0}
.topbar .wrap{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
.topbar a{color:#666;margin-left:14px}.topbar a:hover{color:var(--b)}
.topbar .tel{color:var(--b);font-weight:700;margin-left:0}
.topbar .lang a{color:#666;margin-left:8px}.topbar .lang a.on{color:var(--b);font-weight:700}
header.hd{position:sticky;top:0;z-index:50;background:#fff;border-bottom:1px solid #ececec;box-shadow:0 2px 12px rgba(0,0,0,.06)}
.hd .wrap{display:flex;align-items:center;height:78px;gap:14px}
.logo{flex:none}.logo img{height:44px;width:auto}
.nav{margin-left:auto;display:flex}
.nav .item{position:relative}
.nav .item>a{display:block;padding:0 22px;line-height:78px;font-size:17px;color:#242424}
.nav .item>a:hover,.nav .item.on>a{background:var(--b);color:#fff}
.nav .sub{display:none;position:absolute;left:0;top:78px;min-width:176px;background:#fff;border-top:3px solid var(--b);box-shadow:0 10px 26px rgba(0,0,0,.13);z-index:30;padding:4px 0}
.nav .item:hover .sub{display:block}
.nav .sub a{display:block;padding:11px 20px;font-size:15px;color:#444;border-bottom:1px solid #f2f2f2;white-space:nowrap}
.nav .sub a:last-child{border-bottom:0}
.nav .sub a:hover{background:#f4faf1;color:var(--b)}
.menu-btn{display:none;margin-left:auto;width:44px;height:38px;line-height:1;font-size:22px;background:none;border:1px solid var(--line);color:var(--b);cursor:pointer}
.hd .btn{margin-left:18px;padding:10px 20px}
.btn{display:inline-block;padding:11px 26px;border-radius:2px;background:var(--b);color:#fff;font-weight:700;border:0;cursor:pointer;font-size:15px;text-align:center}
.btn:hover{background:var(--b2)}
.btn.o{background:var(--acc)}.btn.o:hover{background:#e08900}
.btn.gh{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.75)}
.btn.gh:hover{background:rgba(255,255,255,.14)}
.banner{position:relative;background:#12300a center/cover no-repeat;color:#fff;padding:66px 0 56px}
.banner:before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(12,40,6,.92) 0%,rgba(20,64,10,.8) 55%,rgba(26,80,14,.42) 100%)}
.banner .wrap{position:relative;z-index:2}
.banner>picture,.banner>img.bg{position:absolute;inset:0;display:block;width:100%;height:100%}
.banner>picture>img,.banner>img.bg{width:100%;height:100%;object-fit:cover}
.banner:before{z-index:1}
picture{display:block}
.ph picture,.caseimg picture{width:100%;height:100%}
.logo picture{display:flex;align-items:center}
.slider .slide{background-size:cover;background-position:center}
.banner .crumb{font-size:13px;color:#c6e3b9;margin-bottom:10px}
.banner .crumb a{color:#c6e3b9}.banner .crumb a:hover{color:#fff}
.banner h1{margin:0 0 10px;font-size:33px;line-height:1.35;font-weight:700}
.banner p{margin:0;color:#d9eed1;max-width:800px}
.slider{position:relative;height:470px;overflow:hidden;background:#12300a}
.slider .slide{position:absolute;inset:0;opacity:0;transition:opacity .8s;background:center/cover no-repeat}
.slider .slide.on{opacity:1}
.slider .mask{position:absolute;inset:0;background:linear-gradient(90deg,rgba(12,40,6,.88) 0%,rgba(20,64,10,.7) 52%,rgba(26,80,14,.25) 100%)}
.slider .txt{position:relative;z-index:2;color:#fff;padding:96px 20px 0}
.slider .txt h1{margin:0 0 14px;font-size:42px;line-height:1.25;font-weight:700}
.slider .txt p{margin:0 0 26px;font-size:17px;color:#e2f2db;max-width:760px}
.slider .dots{position:absolute;left:50%;bottom:22px;transform:translateX(-50%);z-index:3;display:flex;gap:10px}
.slider .dots i{width:34px;height:4px;background:rgba(255,255,255,.45);cursor:pointer;display:block}
.slider .dots i.on{background:#fff}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}
.chips a{background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.32);color:#fff;padding:5px 14px;border-radius:2px;font-size:13.5px}
.chips a:hover{background:var(--b);border-color:var(--b)}
.sec{padding:62px 0}.sec.alt{background:var(--bg)}
.sh{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;margin-bottom:30px;flex-wrap:wrap}
.sh h2{margin:0;font-size:27px;color:#222;padding-left:15px;border-left:5px solid var(--b);line-height:1.25}
.sh h2 small{display:block;font-size:12.5px;color:#999;font-weight:400;letter-spacing:1.5px;text-transform:uppercase;margin-top:2px}
.sh a.more{color:var(--b);font-weight:700}
.sh a.more:hover{color:var(--b2)}
.grid{display:grid;gap:22px}.g4{grid-template-columns:repeat(4,1fr)}.g3{grid-template-columns:repeat(3,1fr)}.g2{grid-template-columns:repeat(2,1fr)}
.card{border:1px solid #e9e9e9;border-radius:2px;background:#fff;overflow:hidden;display:flex;flex-direction:column;transition:.22s}
.card:hover{box-shadow:0 8px 22px rgba(48,160,26,.16);border-color:var(--b);transform:translateY(-3px)}
.card .ph{background:#f7f7f7;aspect-ratio:4/3;display:flex;align-items:center;justify-content:center;overflow:hidden}
.card .ph img{width:100%;height:100%;object-fit:cover;transition:.3s}
.card:hover .ph img{transform:scale(1.04)}
.card .bd{padding:18px 18px 20px;flex:1;display:flex;flex-direction:column;border-top:1px solid #f2f2f2}
.card h3{margin:0 0 8px;font-size:17px;color:#222;line-height:1.45}
.card:hover h3{color:var(--b)}
.card p{margin:0 0 12px;color:#777;font-size:13.5px;flex:1}
.card .k{font-size:12px;color:#a0a0a0;margin-bottom:6px}
.card .go{color:#aaa;font-weight:700;font-size:13.5px}.card:hover .go{color:var(--b)}
.prose p{margin:0 0 17px;font-size:15.5px;color:#444;line-height:1.95}
.prose h3{margin:26px 0 10px;font-size:19px;color:#1f6b10}
.two{display:grid;grid-template-columns:1.05fr 1fr;gap:38px;align-items:center}
.pt{width:100%;border-collapse:collapse;font-size:14px;margin:14px 0 8px;background:#fff}
.pt th,.pt td{border:1px solid #e2e2e2;padding:11px 13px;text-align:left;vertical-align:top}
.pt th{background:#f4faf1;color:#1f6b10;width:26%;font-weight:700}
.pt tr:nth-child(even) td{background:#fbfbfb}
.note{font-size:13px;color:#888}
.gal{display:grid;grid-template-columns:86px 1fr;gap:12px}
.gal .thumbs{display:flex;flex-direction:column;gap:10px}
.gal .thumbs img{border:1px solid #e9e9e9;border-radius:2px;cursor:pointer;background:#f7f7f7}
.gal .thumbs img:hover{border-color:var(--b)}
.gal .main img{border:1px solid #e9e9e9;width:100%}
.pinfo h2{margin:0 0 8px;font-size:26px;color:#222}
.pinfo .tag{color:#888;margin:0 0 16px}
.kv{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:16px 0}
.kv div{background:#f6f9f4;border-left:3px solid var(--b);padding:10px 14px}
.kv b{display:block;color:#1f6b10;font-size:13px}.kv span{font-size:14px}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.hl{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.hl div{background:#f6f9f4;border-left:3px solid var(--b);padding:14px 16px;font-size:14px;color:#444}
details.fq{border:1px solid #e9e9e9;margin-bottom:10px;background:#fff}
details.fq summary{cursor:pointer;padding:15px 44px 15px 18px;font-weight:700;color:#242424;list-style:none;position:relative}
details.fq summary:after{content:"+";position:absolute;right:16px;top:12px;color:var(--b);font-size:20px}
details.fq[open] summary{color:var(--b);border-bottom:1px solid #f0f0f0}
details.fq[open] summary:after{content:"–"}
details.fq .a{padding:14px 18px;color:#555}
.fq-list{max-width:960px}
.steps{counter-reset:s;list-style:none;padding:0;margin:0}
.steps li{counter-increment:s;position:relative;padding:14px 0 14px 56px;border-bottom:1px dashed #e5e5e5;color:#444}
.steps li:before{content:counter(s);position:absolute;left:0;top:13px;width:34px;height:34px;border-radius:50%;background:var(--b);color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:14px}
.ul{list-style:none;padding:0;margin:0}
.ul li{padding:10px 0 10px 24px;position:relative;border-bottom:1px dashed #e5e5e5;color:#444}
.ul li:before{content:"";position:absolute;left:2px;top:20px;width:8px;height:8px;background:var(--b);transform:rotate(45deg)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;text-align:center}
.stats div{background:#fff;border:1px solid #ececec;padding:26px 12px;border-top:3px solid var(--b)}
.stats b{display:block;font-size:27px;color:var(--b);line-height:1.3}
.stats span{font-size:13.5px;color:#777}
.cta{background:linear-gradient(100deg,#26890f,#30a01a);color:#fff;padding:34px 38px;display:flex;justify-content:space-between;align-items:center;gap:22px;flex-wrap:wrap}
.cta h3{margin:0 0 6px;font-size:22px}.cta p{margin:0;color:#e3f3dc}
form.iq{display:grid;grid-template-columns:1fr 1fr;gap:12px;background:#fff;border:1px solid #e9e9e9;padding:24px}
form.iq .full{grid-column:1/-1}
form.iq label{font-size:13px;color:#555;display:block;margin-bottom:5px}
form.iq input,form.iq select,form.iq textarea{width:100%;border:1px solid #dcdcdc;padding:10px 12px;font:inherit;background:#fbfbfb}
form.iq textarea{min-height:98px}
form.iq .msg{grid-column:1/-1;font-size:14px;color:#2a8c16;min-height:20px}
.art{max-width:840px;margin:0 auto}.art h1{font-size:30px;margin:0 0 12px;color:#222;line-height:1.4}
.meta{color:#999;font-size:13px;margin-bottom:24px;padding-bottom:14px;border-bottom:1px solid #eee}
.tags{display:flex;gap:8px;flex-wrap:wrap}.tags span{background:#f4faf1;border:1px solid #d6ecd0;color:#1f6b10;padding:4px 12px;font-size:12.5px}
.caseimg{border-radius:2px;overflow:hidden;border:1px solid #e9e9e9}
.caseimg img{width:100%;height:100%;object-fit:cover;aspect-ratio:16/10}
.card .ph.ratio{aspect-ratio:16/10}
footer.ft{background:#2b2b2b;color:#adadad;font-size:13.5px;margin-top:0}
.ft .cols{display:grid;grid-template-columns:1.5fr 1fr 1fr 1.15fr;gap:30px;padding:48px 0 32px}
.ft h4{color:#fff;margin:0 0 14px;font-size:15px;padding-left:10px;border-left:3px solid var(--b);line-height:1.2}
.ft a{color:#adadad}.ft a:hover{color:#fff}
.ft .qr{width:104px;background:#fff;padding:4px}
.ft .idx{display:flex;flex-wrap:wrap;gap:6px 16px;padding:16px 0;border-top:1px solid #3c3c3c;color:#8d8d8d}
.ft .idx b{color:#adadad}
.ft .bot{border-top:1px solid #3c3c3c;padding:14px 0 22px;color:#8d8d8d;font-size:12.5px}
.pager{display:flex;gap:8px;flex-wrap:wrap;margin-top:22px}
.pager a{padding:7px 14px;border:1px solid #ddd;color:#555}
.pager a.on{background:var(--b);color:#fff;border-color:var(--b)}
.kf{position:fixed;right:16px;bottom:24px;z-index:60;display:flex;flex-direction:column;gap:8px;align-items:flex-end}
.kf button,.kf a.k{width:50px;height:50px;border-radius:50%;background:var(--b);color:#fff;border:0;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;box-shadow:0 6px 16px rgba(48,160,26,.34);line-height:1.15;text-align:center}
.kf a.k.acc{background:var(--acc)}
.kf .panel{display:none;background:#fff;border:1px solid #e9e9e9;padding:14px;box-shadow:0 10px 28px rgba(0,0,0,.16);width:212px;text-align:center}
.kf .panel.on{display:block}
.kf .panel b{color:var(--b)}.kf .panel img{width:160px;margin:8px auto}
.crumb2{font-size:13px;color:#999;margin:0 0 16px}
.tbl-wrap{overflow-x:auto}
.subnav{background:#f7f7f7;border-bottom:1px solid #ececec}
.subnav .wrap{display:flex;gap:2px;flex-wrap:wrap}
.subnav a{display:block;padding:13px 22px;font-size:14.5px;color:#555}
.subnav a.on,.subnav a:hover{background:var(--b);color:#fff}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 26px}
.chips a{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border:1px solid #e2e8dc;border-radius:3px;font-size:14px;color:#3d4a34;background:#fff}
.chips a:hover{border-color:var(--b);color:var(--b);background:#f6fbf3}
.chips a b{font-size:12px;color:#8c9a84;font-weight:400}
.side{display:grid;grid-template-columns:260px 1fr;gap:34px;align-items:start}
.side .box{border:1px solid #e9e9e9}
.side .box h3{margin:0;padding:14px 18px;background:var(--b);color:#fff;font-size:16px;font-weight:700}
.side .box a b{margin-left:6px;color:#8c9a84;font-size:12px;font-weight:400}
.side .box a{display:block;padding:12px 18px;border-bottom:1px solid #f0f0f0;font-size:14.5px;color:#444}
.side .box a:hover,.side .box a.on{background:#f4faf1;color:var(--b)}
.side .box .tel{padding:16px 18px;background:#f7fbf4;font-size:13px;color:#666}
.side .box .tel b{display:block;color:var(--b);font-size:20px}
@media(max-width:1200px){.wrap{width:100%}}
@media(max-width:980px){.g4{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}
.side{grid-template-columns:1fr}
.ft .cols{grid-template-columns:1fr 1fr}.stats{grid-template-columns:repeat(2,1fr)}.hl{grid-template-columns:1fr}
.hd .wrap{height:66px}.logo img{height:36px}.menu-btn{display:block}
.nav{display:none;position:absolute;top:66px;left:0;right:0;background:#fff;border-top:1px solid #ececec;box-shadow:0 12px 20px rgba(0,0,0,.1);flex-direction:column}
.nav.on{display:flex}
.nav .item>a{line-height:1.6;padding:14px 18px;border-bottom:1px solid #f2f2f2;font-size:16px}
.nav .sub{position:static;display:block;border-top:0;box-shadow:none;padding:0 0 0 18px;min-width:0}
.nav .sub a{padding:10px 18px;border-bottom:1px solid #f7f7f7;font-size:14px;color:#666;white-space:normal}
.hd .btn{display:none}
.slider{height:400px}.slider .txt{padding:70px 20px 0}.slider .txt h1{font-size:30px}.banner h1{font-size:25px}
.subnav a{padding:11px 14px;font-size:13.5px}}
@media(max-width:620px){.g4,.g3,.g2{grid-template-columns:1fr}.ft .cols{grid-template-columns:1fr}form.iq{grid-template-columns:1fr}
.gal{grid-template-columns:1fr}.gal .thumbs{flex-direction:row}
.topbar{font-size:12px}.topbar .wrap{display:block}.topbar .lang{display:none}
.slider{height:360px}.slider .txt{padding:56px 20px 0}.slider .txt h1{font-size:24px}.slider .txt p{font-size:15px}
.banner{padding:44px 0 36px}.sec{padding:40px 0}.sh h2{font-size:22px}.stats{grid-template-columns:1fr 1fr}}
"""

JS = """
document.addEventListener('click',function(e){
 var t=e.target.closest('[data-nav]');if(t){document.getElementById('nav').classList.toggle('on');}
 var sw=e.target.closest('[data-lang]');if(sw){document.cookie='lang='+sw.dataset.lang+';path=/;max-age=31536000';}
 var pv=e.target.closest('[data-panel]');if(pv){document.getElementById('kfpanel').classList.toggle('on');}
 var up=e.target.closest('[data-top]');if(up){window.scrollTo({top:0,behavior:'smooth'});}
 var th=e.target.closest('.thumbs img');if(th){var m=document.getElementById('mainimg');if(m)m.src=th.dataset.big||th.src;}
 var dt=e.target.closest('[data-slide]');if(dt){show(+dt.dataset.slide);}
});
var sIdx=0,sEls=document.querySelectorAll('.slider .slide'),sDots=document.querySelectorAll('.slider .dots i');
function _bg(s){if(s&&s.dataset.bg){s.style.backgroundImage="url('"+s.dataset.bg+"')";delete s.dataset.bg;}}
function show(i){if(!sEls.length)return;sIdx=i%sEls.length;sEls.forEach(function(s,k){if(k===sIdx)_bg(s);s.classList.toggle('on',k===sIdx)});sDots.forEach(function(d,k){d.classList.toggle('on',k===sIdx)});}
if(sEls.length){show(0);setTimeout(function(){for(var k=1;k<sEls.length;k++)_bg(sEls[k]);},1500);setInterval(function(){show(sIdx+1)},5000);}
document.querySelectorAll('form.js-iq').forEach(function(f){
 f.addEventListener('submit',function(ev){
  ev.preventDefault();var m=f.querySelector('.msg');m.textContent='正在提交…';
  var sp=f.querySelector('[name=来源页面]');if(sp)sp.value=location.href;
  var data=new FormData(f);
  fetch('https://formsubmit.co/ajax/15820090586@163.com',{method:'POST',headers:{'Accept':'application/json'},body:data})
   .then(function(r){return r.json()}).then(function(r){m.style.color='#2a8c16';m.textContent='提交成功，我们会尽快与您联系。';f.reset();})
   .catch(function(){m.style.color='#b42318';m.textContent='在线提交失败，请直接致电 15820090586 或发邮件 15820090586@163.com。';});
 });
});
"""

# 六大板块导航（含二级栏目），与 www.shhgdq.com 版式一致
NAV_ZH = [
 ("首页", "", []),
 ("关于我们", "about/", [("工厂概况", "about/factory/"), ("企业文化", "about/culture/"), ("荣誉资质", "about/honor/"),
                          ("行业优势", "about/advantage/"), ("社会责任", "about/responsibility/")]),
 ("产品中心", "products/", []),  # 产品二级由数据自动生成
 ("解决方案", "solutions/", []),  # 方案二级由数据自动生成
 ("新闻动态", "news/", [("公司新闻", "news/gs/"), ("行业资讯", "news/hy/"), ("常见问答", "news/faq/"), ("展会发布", "news/expo/")]),
 ("联系我们", "contact/", [("联系方式", "contact/"), ("订购流程", "contact/order/"), ("服务支持", "contact/service/")]),
]
NAV_EN = [("Home", "", []), ("About Us", "about/", []),
          ("Products", "products/", []), ("Contact", "contact/", [])]


pic_fn = None


def _pic(r, src, alt, sizes, lazy=True, extra=""):
    """由 build.py 注入的 pic()；未注入时退化为普通 <img>"""
    if pic_fn:
        return pic_fn(r, src, alt, sizes, lazy=lazy, extra=extra)
    return f'<img src="{r}{src}" alt="{alt}"' + (' loading="lazy"' if lazy else '') + ' decoding="async">'


def _rel(path):
    return "../" * len([x for x in path.strip("/").split("/") if x])


def _on(cur, u):
    c = cur.split("/")[0] if cur else ""
    return ' class="on"' if (u.strip("/").split("/")[0] if u else "") == c else ""


def header(lang, path, C, D):
    r = _rel(path if lang == "zh" else path)
    home = r + ("" if lang == "zh" else "en/")
    ah = (lambda p: r + "en/" + p) if lang == "en" else (lambda p: r + p)
    cur = path.strip("/")
    if lang == "en" and cur.startswith("en/"):
        cur = cur[3:]
    items = []
    base = NAV_ZH if lang == "zh" else NAV_EN
    for name, url, subs in base:
        if url == "products/":
            subs = ([(p["name"], "products/" + p["slug"] + "/") for p in D.PRODUCTS] if lang == "zh"
                    else [(p["en"], "products/" + p["slug"] + "/") for p in D.PRODUCTS])
            subs = ([("按叫法找产品（425 种叫法）", "products/#name-index")] if lang == "zh"
                    else [("Find by Name", "products/#name-index")]) + subs
        elif url == "solutions/":
            subs = [(s["name"], "solutions/" + s["slug"] + "/") for s in D.SOLUTIONS] if lang == "zh" else []
        hsub = ""
        if subs:
            hsub = '<div class="sub">' + "".join(f'<a href="{ah(u)}">{n}</a>' for n, u in subs) + "</div>"
        act = " on" if _on(cur, url) else ""
        items.append(f'<div class="item{act}"><a href="{ah(url)}">{name}</a>{hsub}</div>')
    nav = "".join(items)
    if lang == "zh":
        top = f'<a class="tel" href="tel:{C["phone"]}">服务热线：{C["phone"]}</a><a href="mailto:{C["email"]}">{C["email"]}</a>'
        aux = f'<a href="{r}cases/">应用案例</a><a href="{r}downloads/">资料下载</a><a href="{r}tools/">频率工具</a><a href="{r}sitemap/">网站地图</a>'
        langsw = f'<a class="on" href="javascript:;" data-lang="zh">中文</a><a href="{r}en/" data-lang="en">EN</a>'
        logo = f'<a class="logo" href="{home}">{_pic(r, "img/logo.png", "山东科嘉电气有限公司 KEJIA", "218px", lazy=False)}</a>'
        cta = f'<a class="btn" href="{r}contact/">获取报价</a>'
    else:
        top = f'<a class="tel" href="tel:{C["phone_en"]}">Tel: {C["phone_en"]}</a><a href="mailto:{C["email"]}">{C["email"]}</a>'
        aux = ""
        langsw = f'<a href="{r}" data-lang="zh">中文</a><a class="on" href="javascript:;" data-lang="en">EN</a>'
        logo = f'<a class="logo" href="{home}">{_pic(r, "img/logo.png", "Shandong Kejia Electric Co., Ltd.", "218px", lazy=False)}</a>'
        cta = f'<a class="btn" href="{r}en/contact/">Get a Quote</a>'
    return f'''<div class="topbar"><div class="wrap"><div>{top}</div><div>{aux}<span class="lang">{langsw}</span></div></div></div>
<header class="hd"><div class="wrap">{logo}<button class="menu-btn" data-nav>☰</button><nav class="nav" id="nav">{nav}</nav>{cta}</div></header>'''


FLOAT = """
<div class="kf">
 <div class="panel" id="kfpanel"><b>微信咨询</b>{qr}<div>电话 {phone}</div><div>微信 {wechat}</div></div>
 <button data-panel title="微信咨询">微信</button>
 <a class="k acc" href="tel:{phone}" title="拨打电话">电话</a>
 <a class="k" href="{r}assets/brochure.pdf" title="样册下载" style="font-size:12px">样册</a>
 <button data-top title="回到顶部">顶部</button>
</div>"""


def footer(lang, path, C, D):
    r = _rel(path if lang == "zh" else path)
    if lang == "zh":
        cols = f'''<div><h4>{C["name"]}</h4><p>地址：{C["addr"]}</p><p>电话：{C["phone"]}（微信同号）</p><p>邮箱：{C["email"]}</p><p>WhatsApp：{C["whatsapp"]}</p></div>
<div><h4>产品中心</h4>{''.join(f'<div><a href="{r}products/{p["slug"]}/">{p["name"]}</a></div>' for p in D.PRODUCTS)}</div>
<div><h4>关于与支持</h4><div><a href="{r}about/">公司简介</a></div><div><a href="{r}about/factory/">工厂概况</a></div><div><a href="{r}about/honor/">荣誉资质</a></div><div><a href="{r}news/gs/">公司新闻</a></div><div><a href="{r}news/faq/">常见问答</a></div><div><a href="{r}contact/order/">订购流程</a></div><div><a href="{r}contact/service/">服务支持</a></div><div><a href="{r}cases/">应用案例</a></div><div><a href="{r}downloads/">资料下载</a></div><div><a href="{r}tools/">频率换算工具</a></div></div>
<div><h4>微信咨询</h4>{_pic(r, "img/qr-wechat.png", "微信二维码", "160px")}<p>扫码添加微信，获取选型建议与技术资料</p><p><a href="{r}assets/brochure.pdf">产品样册下载（PDF）</a></p></div>'''
        idx = f'<a href="{r}sitemap/">网站地图</a><a href="{r}sitemap.xml">sitemap.xml</a><a href="{r}llms.txt">llms.txt</a><a href="{r}ai.txt">ai.txt</a><a href="{r}geo.json">geo.json</a><a href="{r}robots.txt">robots.txt</a>'
        bot = f'© 2026 {C["name"]} 版权所有　地址：{C["addr"]}　电话：{C["phone"]}　邮箱：{C["email"]}'
    else:
        cols = f'''<div><h4>{C["name_en"]}</h4><p>{C["addr_en"]}</p><p>Tel: {C["phone_en"]}　WeChat: {C["wechat"]}</p><p>Email: {C["email"]}</p><p>WhatsApp: {C["whatsapp"]}</p></div>
<div><h4>Products</h4>{''.join(f'<div><a href="{r}en/products/{p["slug"]}/">{p["en"]}</a></div>' for p in D.PRODUCTS)}</div>
<div><h4>Quick Links</h4><div><a href="{r}en/products/">Products</a></div><div><a href="{r}en/about/">About Us</a></div><div><a href="{r}en/contact/">Contact</a></div><div><a href="{r}en/">Home</a></div></div>
<div><h4>Contact</h4>{_pic(r, "img/qr-wechat.png", "WeChat QR", "160px")}<p>Scan WeChat for selection advice</p><p><a href="{r}assets/brochure.pdf">Product Catalog (PDF)</a></p></div>'''
        idx = f'<a href="{r}sitemap/">Sitemap</a><a href="{r}sitemap.xml">sitemap.xml</a><a href="{r}llms.txt">llms.txt</a><a href="{r}ai.txt">ai.txt</a><a href="{r}geo.json">geo.json</a>'
        bot = f'© 2026 {C["name_en"]}　Tel: {C["phone_en"]}　Email: {C["email"]}'
    return f'''<footer class="ft"><div class="wrap"><div class="cols">{cols}</div><div class="idx"><b>数据索引：</b>{idx}</div><div class="bot">{bot}</div></div></footer>''' + FLOAT.format(r=r, phone=C["phone"], wechat=C["wechat"], qr=_pic(r, "img/qr-wechat.png", "科嘉电气微信二维码", "160px"))
