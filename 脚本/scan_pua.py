# -*- coding: utf-8 -*-
"""扫描《辽史》PUA 与扩展区字分布。"""
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
vols = json.load(open(os.path.join(HERE, "vols.json"), encoding="utf-8"))

pua_re = re.compile(r"[\ue000-\uf8ff]")
ext_re = re.compile(r"[\U00020000-\U0002FFFF\U00030000-\U0003FFFF]")

pua_chars = Counter()
ext_chars = Counter()
pua_vols = {}
ext_vols = {}

for v in vols:
    for p in v["paras"]:
        for ch in pua_re.findall(p):
            pua_chars[ch] += 1
            pua_vols.setdefault(v["no"], Counter())[ch] += 1
        for ch in ext_re.findall(p):
            ext_chars[ch] += 1
            ext_vols.setdefault(v["no"], Counter())[ch] += 1

print("=== PUA ===")
print("种数 %d, 总处数 %d" % (len(pua_chars), sum(pua_chars.values())))
for ch, cnt in pua_chars.most_common():
    print("  U+%04X %s x%d  卷%s" % (ord(ch), ch, cnt,
          ", ".join(str(n) for n, c in sorted(pua_vols.items()) if ch in c)))

print("\n=== 扩展区 ===")
print("种数 %d, 总处数 %d" % (len(ext_chars), sum(ext_chars.values())))
for ch, cnt in ext_chars.most_common(30):
    print("  U+%05X %s x%d  卷%s" % (ord(ch), ch, cnt,
          ", ".join(str(n) for n, c in sorted(ext_vols.items()) if ch in c)))

json.dump({"pua": {hex(ord(k)): v for k, v in pua_chars.items()},
           "ext": {hex(ord(k)): v for k, v in ext_chars.items()}},
          open(os.path.join(HERE, "pua_scan.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\n输出 pua_scan.json")
