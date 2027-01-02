# -*- coding: utf-8 -*-
"""构建后置修复（CI 每次构建后执行）
1) hreflang：只保留中英互链目标真实存在的页面，避免 alternate 指向 404
2) 文章页 banner 的分类标题 <h1> 改为 <div class="b-h1">，保证每页只有 1 个 H1
3) 清理 sitemap 分片内重复的 <loc>
4) llms.txt 的文章索引超过 500 条时自动分页为 llms-news-N.txt（中英文各自按语言）
5) 英文页脚上的 llms.txt 链接指向 /en/llms.txt
6) 打开速度：把 style.css / app.js 内联进每个 HTML（去掉首屏渲染阻塞的 2 个请求），
   把首页的 ipapi.co 外部地理接口换成纯本地语言/时区判断（不发起第三方请求），
   产品页主图与缩略图切换源由原图 JPG 改为 img/opt 的 760px WebP 变体
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
BASE = "https://www.kjpwr.com"
LLMS_PAGE_SIZE = 500


def collect_existing():
    existing = set()
    for f in DIST.rglob("*.html"):
        rel = f.relative_to(DIST).as_posix()
        if rel.endswith("index.html"):
            existing.add(BASE + "/" + rel[: -len("index.html")])
        else:
            existing.add(BASE + "/" + rel)
    return existing


HL = re.compile(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">')


def fix_hreflang(existing):
    changed = kept = 0
    for f in DIST.rglob("*.html"):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        tags = HL.findall(txt)
        if not tags:
            continue
        hrefs = [re.search(r'href="([^"]+)"', t).group(1) for t in tags]
        if all(h in existing for h in hrefs):
            kept += 1
            continue
        f.write_text(HL.sub("", txt), encoding="utf-8")
        changed += 1
    return kept, changed


BANNER_H1 = re.compile(r'(<section class="banner">.*?)<h1>(.*?)</h1>', re.S)
ART_H1 = '<article class="art"><h1>'


def fix_single_h1():
    changed = 0
    for f in list(DIST.glob("news/*/index.html")) + list(DIST.glob("en/news/*/index.html")):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if ART_H1 not in txt:
            continue
        new = BANNER_H1.sub(lambda m: m.group(1) + '<div class="b-h1">' + m.group(2) + "</div>", txt, count=1)
        if new != txt:
            f.write_text(new, encoding="utf-8")
            changed += 1
    if changed:
        css = DIST / "static" / "style.css"
        if css.exists():
            c = css.read_text(encoding="utf-8", errors="ignore")
            if ".banner .b-h1" not in c:
                c += ".banner .b-h1{margin:0 0 8px;font-size:32px;line-height:1.35;font-weight:700}"
                css.write_text(c, encoding="utf-8")
    return changed


URL_BLOCK = re.compile(r"\s*<url>.*?</url>", re.S)


def dedupe_sitemaps():
    removed = 0
    for f in sorted(DIST.glob("sitemap-*.xml")):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        seen = set()

        def repl(m):
            nonlocal removed
            blk = m.group(0)
            lm = re.search(r"<loc>(.*?)</loc>", blk)
            if not lm:
                return blk
            loc = lm.group(1)
            if loc in seen:
                removed += 1
                return ""
            seen.add(loc)
            return blk

        new = URL_BLOCK.sub(repl, txt)
        if new != txt:
            f.write_text(new, encoding="utf-8")
    return removed


def _paginate_llms(path, heading, lang):
    """heading：文章列表段落标题（zh: '## 内容索引'；en: '## Articles'）。
    超过 LLMS_PAGE_SIZE 条时，把列表拆到 llms-news-N.txt，并在主文件保留分页链接。"""
    if not path.exists():
        return 0
    lines = path.read_text(encoding="utf-8", errors="ignore").split("\n")
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == heading)
    except StopIteration:
        return 0
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    items = [l for l in lines[start + 1:end] if l.startswith("- [")]
    if len(items) <= LLMS_PAGE_SIZE:
        return 0
    pages = [items[i:i + LLMS_PAGE_SIZE] for i in range(0, len(items), LLMS_PAGE_SIZE)]
    n = len(pages)
    base_dir = path.parent  # dist 或 dist/en
    rel_base = BASE + ("/en" if lang == "en" else "")
    seq = "\n".join(
        f"- [{('文章索引' if lang == 'zh' else 'Article index')} {('第 %d 页 / 共 %d 页' % (i, n)) if lang == 'zh' else ('page %d of %d' % (i, n))}]({rel_base}/llms-news-{i}.txt)"
        for i in range(1, n + 1)
    )
    for i, chunk in enumerate(pages, 1):
        if lang == "zh":
            head = f"# 山东科嘉电气有限公司 — 文章索引（第 {i} 页 / 共 {n} 页）\n\n> 主文件：{rel_base}/llms.txt\n"
            prev = f"[← 上一页]({rel_base}/llms-news-{i-1}.txt)" if i > 1 else ""
            nxt = f"[下一页 →]({rel_base}/llms-news-{i+1}.txt)" if i < n else ""
        else:
            head = f"# Shandong Kejia Electric Co., Ltd. — Article index (page {i} of {n})\n\n> Main file: {rel_base}/llms.txt\n"
            prev = f"[← Previous]({rel_base}/llms-news-{i-1}.txt)" if i > 1 else ""
            nxt = f"[Next →]({rel_base}/llms-news-{i+1}.txt)" if i < n else ""
        foot = (" ".join(x for x in (prev, nxt) if x) + "\n").strip()
        body = head + "\n" + "\n".join(chunk) + "\n" + ("\n" + foot + "\n" if foot else "")
        (base_dir / f"llms-news-{i}.txt").write_text(body, encoding="utf-8")
    new_section = [heading, seq]
    new_lines = lines[:start] + new_section + lines[end:]
    path.write_text("\n".join(new_lines), encoding="utf-8")
    return n


def paginate_llms():
    return _paginate_llms(DIST / "llms.txt", "## 内容索引", "zh") + _paginate_llms(DIST / "en" / "llms.txt", "## Articles", "en")


LLMS_HREF = re.compile(r'href="([^"]*?)llms\.txt"')


def fix_en_footer_llms():
    en_dir = DIST / "en"
    if not en_dir.exists():
        return 0
    changed = 0
    for f in en_dir.rglob("*.html"):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if "llms.txt" not in txt:
            continue
        new = LLMS_HREF.sub(lambda m: m.group(0) if "en/llms.txt" in m.group(0) else f'href="{m.group(1)}en/llms.txt"', txt)
        if new != txt:
            f.write_text(new, encoding="utf-8")
            changed += 1
    return changed


# ---------- 打开速度优化 ----------
GEO_OLD = re.compile(r"<script>\(function\(\)\{try\{if\(sessionStorage\.getItem\('geo'\)\).*?</script>", re.S)
GEO_NEW = (
    "<script>(function(){try{if(sessionStorage.getItem('geo'))return;sessionStorage.setItem('geo','1');"
    "if(/(^|;\\s*)lang=/.test(document.cookie))return;"
    "if(location.pathname!=='/'&&location.pathname!=='/index.html')return;"
    "var l=(navigator.language||'').toLowerCase();var z='';"
    "try{z=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}"
    "if(l&&!/^zh/.test(l)&&!/^Asia\\/(Shanghai|Chongqing|Harbin|Urumqi|Kashgar|Hong_Kong|Taipei)$/.test(z))"
    "location.replace('/en/');}catch(e){}})();</script>"
)
STYLE_LINK = re.compile(r'<link rel="stylesheet" href="[^"]*static/style\.css">')
APP_SCRIPT = re.compile(r'<script src="[^"]*static/app\.js"></script>')
MAINIMG = re.compile(r'(<img id="mainimg"[^>]*?src=")([^"]+)(")')
DATABIG = re.compile(r'data-big="([^"]+)"')


def _minify_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return "\n".join(line.strip() for line in css.splitlines() if line.strip())


def fix_mainimg_webp():
    """产品详情页首屏主图（原 34–70KB JPG）改用 img/opt 下的 760px WebP；缩略图切换源同步改 WebP。"""
    changed = 0
    for f in DIST.glob("products/*/index.html"):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if 'id="mainimg"' not in txt:
            continue

        def to_opt(url):
            if not url or url.startswith(("http", "data:")):
                return url
            prefix, _, name = url.rpartition("/")
            stem = name.rsplit(".", 1)[0]
            opt = (f.parent / prefix / "opt" / (stem + "-760.webp")).resolve()
            if not opt.is_file():
                return url
            return prefix + "/opt/" + stem + "-760.webp"

        new = MAINIMG.sub(lambda m: m.group(1) + to_opt(m.group(2)) + m.group(3), txt)
        new = DATABIG.sub(lambda m: 'data-big="' + to_opt(m.group(1)) + '"', new)
        if new != txt:
            f.write_text(new, encoding="utf-8")
            changed += 1
    return changed


def inline_assets():
    """style.css / app.js 内联进每个 HTML（首屏只需 1 个 HTML 请求），并替换首页的 ipapi.co 调用。"""
    css_path = DIST / "static" / "style.css"
    js_path = DIST / "static" / "app.js"
    if not css_path.exists() or not js_path.exists():
        return 0, 0, 0
    css = _minify_css(css_path.read_text(encoding="utf-8", errors="ignore"))
    js = js_path.read_text(encoding="utf-8", errors="ignore")
    if not css or not js or "</style>" in css or "</script>" in js:
        return 0, 0, 0
    style_tag = "<style>" + css + "</style>"
    script_tag = "<script>" + js + "</script>"
    n_css = n_js = n_geo = 0
    for f in DIST.rglob("*.html"):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        new = txt
        if STYLE_LINK.search(new):
            new = STYLE_LINK.sub(lambda m: style_tag, new)
            n_css += 1
        if APP_SCRIPT.search(new):
            new = APP_SCRIPT.sub(lambda m: script_tag, new)
            n_js += 1
        if "ipapi.co" in new:
            new2 = GEO_OLD.sub(lambda m: GEO_NEW, new)
            if new2 != new:
                n_geo += 1
                new = new2
        if new != txt:
            f.write_text(new, encoding="utf-8")
    return n_css, n_js, n_geo



# ---------- 站内内链：相关阅读 + 上一篇 / 下一篇 ----------
REL_ANCHOR = '<div class="cta"'
REL_CSS = (
    ".rel{margin:28px 0 4px;border-top:1px solid #e3e9f2;padding-top:16px}"
    ".rel h2{font-size:19px;margin:0 0 10px}"
    ".rel ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}"
    ".rel li a{display:block;padding:9px 12px;border:1px solid #e3e9f2;border-radius:8px;font-size:15px;line-height:1.5}"
    ".rel .pn{display:flex;flex-wrap:wrap;gap:16px;margin-top:12px;font-size:14px;color:#5a6472}"
)


def inject_related():
    """给每篇新闻页注入 6 条相关阅读 + 上一篇/下一篇，把 5 万多篇孤岛串成网。
    相关度：同 slug 词根（同一产品线+栏目）内按关键词双字组重合度取前 4，再按 id 就近补 2。"""
    import hashlib, html as _html, json

    arts = {}
    for p in sorted((ROOT / "data").glob("auto_news*.json")):
        if p.name == "auto_news_en.json":
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict):
            d = d.get("items") or d.get("articles") or []
        for a in d:
            if a.get("slug"):
                arts[a["slug"]] = a
    groups = {}
    for s in arts:
        groups.setdefault(s.rsplit("-", 1)[0], []).append(s)

    def tailnum(x):
        t = x.rsplit("-", 1)[-1]
        return int(t) if t.isdigit() else 0

    rel_map = {}
    for root, lst in groups.items():
        lst.sort(key=tailnum)
        n = len(lst)
        pos = {s: i for i, s in enumerate(lst)}
        bg, inv = {}, {}
        if n >= 8:
            for s in lst:
                k = arts[s].get("kw") or arts[s].get("title") or ""
                b = set(k[i:i + 2] for i in range(max(0, len(k) - 1)))
                bg[s] = b
                for g in b:
                    inv.setdefault(g, []).append(s)
        for i, s in enumerate(lst):
            picks = []
            if n >= 8:
                rare = sorted(bg[s], key=lambda g: len(inv[g]))[:3]
                cand = set()
                for g in rare:
                    cand.update(inv[g])
                cand.discard(s)
                scored = sorted(
                    ((len(bg[s] & bg[c]), -abs(pos[c] - i), c) for c in cand), reverse=True
                )
                picks = [c for _, _, c in scored[:4]]
            for dlt in (1, -1, 2, -2):
                if len(picks) >= 6:
                    break
                j = i + dlt
                if 0 <= j < n and lst[j] not in picks:
                    picks.append(lst[j])
            if len(picks) < 6:
                cat = arts[s].get("cat")
                pool = [x for x in lst if x != s and x not in picks and arts[x].get("cat") == cat]
                if pool:
                    h = int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
                    for k in range(60):
                        if len(picks) >= 6:
                            break
                        cand2 = pool[(h + k * 37) % len(pool)]
                        if cand2 not in picks:
                            picks.append(cand2)
            prev_s = lst[i - 1] if i > 0 else ""
            next_s = lst[i + 1] if i + 1 < n else ""
            rel_map[s] = (picks[:6], prev_s, next_s)

    changed = 0
    for s, (picks, prev_s, next_s) in rel_map.items():
        f = DIST / "news" / s / "index.html"
        if not f.is_file():
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if 'class="rel"' in txt or REL_ANCHOR not in txt:
            continue
        lis = "".join(
            f'<li><a href="../{o}/">{_html.escape(arts[o]["title"])}</a></li>'
            for o in picks if o in arts
        )
        if not lis:
            continue
        pn = ""
        if prev_s:
            pn += f'<span>上一篇：<a href="../{prev_s}/">{_html.escape(arts[prev_s]["title"])}</a></span>'
        if next_s:
            pn += f'<span>下一篇：<a href="../{next_s}/">{_html.escape(arts[next_s]["title"])}</a></span>'
        block = f'<div class="rel"><h2>相关阅读</h2><ul>{lis}</ul>' + (f'<div class="pn">{pn}</div>' if pn else "") + "</div>"
        new = txt.replace(REL_ANCHOR, block + REL_ANCHOR, 1)
        if new != txt:
            f.write_text(new, encoding="utf-8")
            changed += 1

    css = DIST / "static" / "style.css"
    if changed and css.exists():
        c = css.read_text(encoding="utf-8", errors="ignore")
        if ".rel{" not in c:
            css.write_text(c + REL_CSS, encoding="utf-8")
    return changed


def main():
    if not DIST.exists():
        print("dist not found, skip postfix")
        return
    existing = collect_existing()
    kept, changed = fix_hreflang(existing)
    h1 = fix_single_h1()
    dup = dedupe_sitemaps()
    pg = paginate_llms()
    fe = fix_en_footer_llms()
    mim = fix_mainimg_webp()
    rel = inject_related()
    icss, ijs, igeo = inline_assets()
    print(f"postfix: existing={len(existing)} hreflang_kept={kept} hreflang_removed_pages={changed} h1_fixed={h1} sitemap_dups_removed={dup} llms_pages={pg} en_llms_links_fixed={fe} mainimg_webp_pages={mim} css_inlined={icss} js_inlined={ijs} geo_localized={igeo} related_linked={rel}")


if __name__ == "__main__":
    main()
