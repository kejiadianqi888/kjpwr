# -*- coding: utf-8 -*-
"""推送 dist/urls.json 中全部 URL 到 IndexNow（Bing / Yandex / Seznam 等共用）"""
import json, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
import data as D  # noqa

BASE = D.COMPANY["base"]
KEY = "7f3a9c2e5b1d4e6f8a0c2d4e6f8a1b3c"  # 32 位十六进制 key，文件在 assets/ 下，keyLocation 指向 /assets/<key>.txt
ENDPOINTS = ["https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"]
BATCH = 500


def post(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json; charset=utf-8",
                                                          "User-Agent": "kjpwr-indexnow/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:  # noqa
        return repr(e)


def main():
    p = ROOT / "dist" / "urls.json"
    if not p.exists():
        print("urls.json not found; run build first")
        sys.exit(0)
    urls = [x["loc"] for x in json.loads(p.read_text(encoding="utf-8")) if x.get("loc")]
    print("urls:", len(urls))
    total = ok = 0
    for i in range(0, len(urls), BATCH):
        chunk = urls[i:i + BATCH]
        payload = {"host": BASE.split("//")[1], "key": KEY, "keyLocation": f"{BASE}/assets/{KEY}.txt", "urlList": chunk}
        for ep in ENDPOINTS:
            st = post(ep, payload)
            total += 1
            if st in (200, 202):
                ok += 1
            print(ep, len(chunk), "->", st)
    print(f"indexnow done ok={ok}/{total}")


if __name__ == "__main__":
    main()
