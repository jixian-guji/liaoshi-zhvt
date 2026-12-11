# -*- coding: utf-8 -*-
"""《辽史》维基文库批量抓取。URL 格式：辽史/卷N（阿拉伯数字）。"""
import os
import time
import ssl
import urllib.parse
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "wiki")
os.makedirs(OUT, exist_ok=True)

TOTAL = 116          # 辽史 116 卷
DELAY = 0.4
RETRIES = 5

ctx = ssl._create_unverified_context()
opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))


def fetch(title):
    url = "https://zh.wikisource.org/w/index.php?title=%s&action=raw" % urllib.parse.quote(title)
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "zhvt-fetch/1.0"})
            with opener.open(req, timeout=60) as r:
                return r.read().decode("utf-8", errors="replace")
        except Exception as e:
            if attempt < RETRIES - 1:
                print("  重试 %d: %s" % (attempt + 1, e), flush=True)
                time.sleep(2 * (attempt + 1))
            else:
                raise
    return None


made = 0
for i in range(1, TOTAL + 1):
    title = "辽史/卷%d" % i
    path = os.path.join(OUT, "%03d.txt" % i)
    if os.path.exists(path) and os.path.getsize(path) > 100:
        print("跳过 %s" % title, flush=True)
        continue
    s = fetch(title)
    open(path, "w", encoding="utf-8").write(s)
    made += 1
    print("%s %d字节" % (title, len(s)), flush=True)
    time.sleep(DELAY)

print("完成 %d 卷" % made, flush=True)
