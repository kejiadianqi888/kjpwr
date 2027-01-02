#!/usr/bin/env python3
"""站点 SEO / GEO 自检：canonical、hreflang、JSON-LD、标题描述长度、内链断链、sitemap 覆盖、重复标题。

性能口径（2027-01 优化）：先一次性建立“合法路径集合”，内链检查改为集合查表，
不再对每条链接做 Path.resolve()/exists() 系统调用；全站 5 万+ 页面从 40 分钟级降到分钟级。
"""
import json
import posixpath
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
BASE = "https://www.kjpwr.com"

TITLE_RE = re.compile(r"<title>([^<]*)</title>")
DESC_RE = re.compile(r'<meta name="description" content="([^"]*)"')
LINK_RE = re.compile(r'href="([^"#?]+\.html|[^"#?]+/)"')
LOC_RE = re.compile(r"<loc>([^<]+)</loc>")


def build_valid_paths(pages):
    """把 dist 下所有 HTML 转成合法 URL 路径集合：/a/（index.html）与 /a/b.html 两种形态。"""
    valid = {"/", ""}
    for f in pages:
        rel = f.relative_to(DIST).as_posix()
        if rel == "index.html":
            valid.add("/")
            continue
        if rel.endswith("/index.html"):
            d = "/" + rel[: -len("index.html")]
            valid.add(d)
            valid.add(d.rstrip("/"))
            continue
        valid.add("/" + rel)
    return valid


def main():
    if not DIST.exists():
        print("dist 不存在，先运行 python3 scripts/build.py")
        return 1
    pages = sorted(p for p in DIST.rglob("*.html"))
    errors, warns = [], []
    titles = Counter()
    ids = set()
    for sf in sorted(DIST.glob("sitemap*.xml")):
        ids |= set(LOC_RE.findall(sf.read_text(encoding="utf-8")))
    valid = build_valid_paths(pages)

    for f in pages:
        rel = f.relative_to(DIST).as_posix()
        base = rel[:-10].rstrip("/")
        url = BASE + "/" + (base + "/" if base else "")
        if rel != "index.html" and url not in ids and not rel.startswith("en/"):
            warns.append(f"sitemap 未收录: {rel}")
        h = f.read_text(encoding="utf-8", errors="ignore")
        if 'rel="canonical"' not in h:
            errors.append(f"缺 canonical: {rel}")
        if 'hreflang="en"' not in h and 'hreflang="zh' not in h:
            warns.append(f"缺 hreflang: {rel}")
        if "application/ld+json" not in h:
            errors.append(f"缺 JSON-LD: {rel}")
        if "localhost" in h or "__CONTENT_PLACEHOLDER__" in h:
            errors.append(f"占位内容: {rel}")
        t = TITLE_RE.search(h)
        if t:
            txt = t.group(1)
            n = len(txt)
            titles[txt] += 1
            if n < 10:
                warns.append(f"标题过短({n}): {rel}")
        else:
            errors.append(f"缺 title: {rel}")
        d = DESC_RE.search(h)
        if d:
            n = len(d.group(1))
            if n < 50 or n > 200:
                warns.append(f"描述长度异常({n}): {rel}")
        else:
            errors.append(f"缺 description: {rel}")
        # 内链：只做集合查表，不再落盘 stat
        for link in set(LINK_RE.findall(h)):
            if link.startswith(("http", "//", "mailto:", "tel:", "javascript:", "data:")):
                continue
            if link.startswith("/"):
                norm = posixpath.normpath(link)
            else:
                # 相对链接按当前页面目录归一（posixpath.normpath 处理 ../ 与 ./）
                norm = posixpath.normpath(posixpath.join("/", posixpath.dirname(rel), link))
            if norm in valid:
                continue
            if norm.rstrip("/") in valid or norm + "/" in valid:
                continue
            # 形如 /a/b 无扩展名但与 /a/b/index.html 对应的情况已由 valid 覆盖
            warns.append(f"疑似断链 {link} ← {rel}")

    dup = [(t, c) for t, c in titles.items() if c > 1]
    print(f"pages={len(pages)} sitemap={len(ids)} errors={len(errors)} warns={len(warns)} dup_titles={len(dup)}")
    for e in errors[:30]:
        print("ERR ", e)
    for w in warns[:20]:
        print("WARN", w)
    for t, c in dup[:10]:
        print(f"DUP  x{c} {t[:60]}")
    out = ROOT / "data" / "seo_audit.json"
    out.write_text(json.dumps({"pages": len(pages), "sitemap": len(ids), "errors": errors[:500], "warns": warns[:2000],
                               "dup_titles": [{"title": t, "n": c} for t, c in dup]}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
