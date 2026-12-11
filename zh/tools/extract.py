#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抽取高置信度界面字符串，按类别输出 JSON 供翻译。"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apply_zh import tokenize, XAML_ATTR, looks_like_xaml, is_translatable_key, ROOT, SRC

src = open(SRC, encoding="utf-8").read()
lines = src.split("\n")

# A: XAML 属性文本
A = []
for kind, s, e, q, content in tokenize(src):
    if kind == "here" and looks_like_xaml(content):
        for m in XAML_ATTR.finditer(content):
            val = m.group(2)
            if is_translatable_key(val) and re.search(r"[A-Za-z]{2}", val):
                A.append((m.group(1), val))

# B: 属性赋值
B = []
for i, line in enumerate(lines, 1):
    for m in re.finditer(r'\.(Text|Content|Header|ToolTip)\s*=\s*"([^"]{2,})"', line):
        if is_translatable_key(m.group(2)) and re.search(r"[A-Za-z]{2}", m.group(2)):
            B.append((i, m.group(1), m.group(2)))

# C: UI helper 调用
HELPERS = ["New-UiText", "Add-GuideLine", "Add-GuideTerms", "Add-GuideCard", "Add-UiCard",
           "New-UiPill", "Add-Log", "Add-HookLog", "New-DefenderCompactPill"]
C = []
for i, line in enumerate(lines, 1):
    for h in HELPERS:
        if h in line:
            for m in re.finditer(r'"([^"]{4,300})"', line):
                v = m.group(1)
                if is_translatable_key(v) and re.search(r"[A-Za-z]{3}", v) and "$" not in v:
                    C.append((i, h, v))
            break

def uniq(seq, key):
    seen, out = set(), []
    for item in seq:
        k = key(item)
        if k not in seen:
            seen.add(k); out.append(item)
    return out

A = uniq(A, lambda x: x[1]); B = uniq(B, lambda x: x[2]); C = uniq(C, lambda x: x[2])
print(f"A(XAML属性)={len(A)}  B(属性赋值)={len(B)}  C(helper)={len(C)}")

out = os.path.join(ROOT, "zh", "build")
os.makedirs(out, exist_ok=True)
json.dump({"A": A, "B": B, "C": C}, open(os.path.join(out, "candidates.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=0)

with open(os.path.join(out, "A.txt"), "w", encoding="utf-8") as f:
    for attr, val in A:
        f.write(f"{val}\n")
with open(os.path.join(out, "B.txt"), "w", encoding="utf-8") as f:
    for ln, attr, val in B:
        f.write(f"{ln}\t{val}\n")
with open(os.path.join(out, "C.txt"), "w", encoding="utf-8") as f:
    for ln, h, val in C:
        f.write(f"{ln}\t{h}\t{val}\n")
print("已输出 A.txt / B.txt / C.txt")
