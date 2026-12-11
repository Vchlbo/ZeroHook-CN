#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描生成后的中文版，列出仍为英文的「界面文字」。
只报界面位置（XAML 属性/内文、界面赋值、UI 函数参数），不报逻辑串，避免噪音。"""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apply_zh import tokenize, XAML_ATTR, XAML_INNER, looks_like_xaml, UI_CONTEXT, ROOT

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "zh", "build", "ZeroHook.zh.ps1")
text = open(path, encoding="utf-8-sig").read()

CJK = re.compile(r"[\u4e00-\u9fff]")
# 允许保留的英文：品牌/技术名词
ALLOW = re.compile(
    r"(?i)\b(ZeroHook|Steam|Discord|NVIDIA|AMD|Intel|OBS|Epic|GOG|EA|Ubisoft|Battle\.net|Rockstar|Xbox|"
    r"Windows|Defender|Vulkan|DLL|FPS|GPU|CPU|RAM|VRAM|DPC|ISR|MSI|FTH|HAGS|ReBAR|VRR|XMP|EXPO|"
    r"DLSS|FSR|Reflex|RGB|AI|API|USB|PCIe|ASPM|LPM|NIC|SysMain|MMCSS|ETW|WMI|SID|PID|KB|MB|GB|ms|us|"
    r"Game Bar|Game Mode|Game DVR|Steam Input|Fossilize|Bonjour|Armoury Crate|iCUE|Mystic Light|"
    r"SignalRGB|OpenRGB|Aura|Playnite|Riot Client|Afterburner|Precision|Tweak|Ryzen|Threadripper|"
    r"Copilot|Claude|ChatGPT|Gemini|Edge|Chrome|Firefox|Brave|Opera|Vivaldi|Zoom|Java|Office|OneDrive|"
    r"DiagTrack|WerSvc|Recall|Click to Do|HWiNFO|FanControl|ThrottleStop|XTU|mVolt|NV-UV|"
    r"VBS|HVCI|TPM|UAC|SSD|HDD|NVMe|SATA|LAN|WAN|DNS|DHCP|IPv4|IPv6|OK|EXE|PS|HDR|OLED|VA|LCD|"
    r"On|Off|Add|Remove|Copy|Select|Blocked|Kept|ACTIVE|STOPPED|CLEARED|Excluded|Unavailable)\b"
)


ENGLISH_RUN = re.compile(r"[A-Za-z][A-Za-z0-9 ,.'’()/\-]{28,}")


def english_left(s):
    """纯英文：至少 2 个非专有名词单词；中英混排：存在 ≥28 字符的连续英文片段才算未翻译。"""
    if not re.search(r"[A-Za-z]{3}", s):
        return False
    if CJK.search(s):
        for run in ENGLISH_RUN.findall(s):
            stripped = ALLOW.sub("", run)
            if len(re.findall(r"[A-Za-z]{3,}", stripped)) >= 4:
                return True
        return False
    stripped = ALLOW.sub("", s)
    return len(re.findall(r"[A-Za-z]{3,}", stripped)) >= 2


rows = []
for kind, s, e, q, content in tokenize(text):
    if kind == "here" and looks_like_xaml(content):
        for m in XAML_ATTR.finditer(content):
            if english_left(m.group(2)):
                rows.append(("XAML属性", m.group(1), m.group(2)))
        for m in XAML_INNER.finditer(content):
            v = m.group(1).strip()
            if v and english_left(v):
                rows.append(("XAML内文", "", v))
    elif kind == "lit":
        if english_left(content) and UI_CONTEXT.search(text[max(0, s - 160):s]):
            rows.append(("界面赋值", "", content))

seen = set()
uniq = []
for r in rows:
    k = r[2]
    if k in seen:
        continue
    seen.add(k)
    uniq.append(r)

out = os.path.join(ROOT, "zh", "build", "remaining.txt")
with open(out, "w", encoding="utf-8") as f:
    for kind, attr, val in sorted(uniq, key=lambda x: -len(x[2])):
        f.write(f"[{kind}{('/' + attr) if attr else ''}] {val}\n")
print(f"仍为英文的界面文字: {len(uniq)} 条 -> {out}")
