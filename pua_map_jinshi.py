# -*- coding: utf-8 -*-
"""《辽史》PUA 定字（维基文库 {{PUA|X}} 模板的 PUA 码位）。

⚠ 码位不跨书照搬（辽史维基 PUA 为维基系统自定码位）。
定字依据：辽史上下文语义，据维基文库原文与四库本/国学大师版对齐确认。
"""
import re

LAT_MAP = {}          # PUA → 字（纯代字，后接无分流）
NEXT_MAP = {}         # PUA + 后部件 → 字（同码异字按后接分流）
PRE_RULES = []        # (前置偏旁, PUA) → 字（合体字拆字）
PRE_PHRASE_MAP = {}  # (前置短语, PUA) → 字（多字前缀分流）
SPLIT_MAP = {}        # 拆字注释清理
RULES = []            # (正则, 替换) 兜底

PUA_RE = re.compile(r"[\ue000-\uf8ff]")


def _add(ch, char):
    LAT_MAP[ch] = char


def resolve(text):
    """应用定字映射（先 NEXT/PRE 规则，再 LAT）。"""
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        is_pua = PUA_RE.match(ch) is not None
        in_lat = ch in LAT_MAP
        in_pre = any(p[1] == ch for p in PRE_RULES)
        in_next = any(p[0] == ch for (p, _) in NEXT_MAP)
        in_pre_phrase = any(p[1] == ch for p in PRE_PHRASE_MAP)
        if is_pua and (in_lat or in_pre or in_next or in_pre_phrase):
            matched = False
            # NEXT：PUA + 后接部件 → 字
            for (pua, nxt), char in NEXT_MAP.items():
                if pua == ch and text.startswith(nxt, i + 1):
                    out.append(char)
                    i += 1 + len(nxt)
                    matched = True
                    break
            if not matched:
                # PRE_PHRASE：前置多字短语 + PUA → 字（保留短语，替换 PUA 为字）
                for (phrase, pua), char in PRE_PHRASE_MAP.items():
                    if pua == ch and len(out) >= len(phrase) and "".join(out[-len(phrase):]) == phrase:
                        out.append(char)
                        i += 1
                        matched = True
                        break
            if not matched:
                # PRE：前置偏旁 + PUA → 合体字
                for pre, pua, char in PRE_RULES:
                    if pua == ch and out and out[-1] == pre:
                        out[-1] = char
                        i += 1
                        matched = True
                        break
            if not matched:
                if ch in LAT_MAP:
                    out.append(LAT_MAP[ch])
                else:
                    out.append(ch)
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def map_pua(s):
    """PUA 定字入口（供 build_quanben.py 调用）。"""
    return resolve(s)


if __name__ == "__main__":
    import json
    import os
    HERE = os.path.dirname(os.path.abspath(__file__))
    vols = json.load(open(os.path.join(HERE, "vols.json"), encoding="utf-8"))
    total = 0
    unresolved = {}
    for v in vols:
        new_paras = []
        for p in v["paras"]:
            if PUA_RE.search(p):
                before = len(PUA_RE.findall(p))
                p2 = resolve(p)
                after = len(PUA_RE.findall(p2))
                total += before - after
                for ch in PUA_RE.findall(p):
                    unresolved[ch] = unresolved.get(ch, 0) + 1
                p = p2
            new_paras.append(p)
        v["paras"] = new_paras
    json.dump(vols, open(os.path.join(HERE, "vols.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("定字 %d 处，剩余 PUA：" % total, {hex(ord(k)): v for k, v in unresolved.items()})
