# -*- coding: utf-8 -*-
"""构建后置修复（CI 每次构建后执行）
1) hreflang：只保留中英互链目标真实存在的页面，避免 alternate 指向 404
2) 文章页 banner 的分类标题 <h1> 改为 <div class="b-h1">，保证每页只有 1 个 H1
3) 清理 sitemap 分片内重复的 <loc>
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
BASE = "https://www.kjpwr.com"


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


def main():
    if not DIST.exists():
        print("dist not found, skip postfix")
        return
    existing = collect_existing()
    kept, changed = fix_hreflang(existing)
    h1 = fix_single_h1()
    dup = dedupe_sitemaps()
    print(f"postfix: existing={len(existing)} hreflang_kept={kept} hreflang_removed_pages={changed} h1_fixed={h1} sitemap_dups_removed={dup}")


if __name__ == "__main__":
    main()
