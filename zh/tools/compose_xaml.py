#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 ZeroHook 源码中取出 ThemeResources + Xaml，还原插值后写出独立 XAML 文件，供离线渲染。"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "zh", "build", "ZeroHook.zh.ps1")
out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "zh", "build", "ui.xaml")

text = open(src_path, encoding="utf-8-sig").read()

m_theme = re.search(r"\$ThemeResources\s*=\s*@'\r?\n(.*?)\r?\n'@", text, re.S)
m_xaml = re.search(r'\$Xaml\s*=\s*@"\r?\n(.*?)\r?\n"@', text, re.S)
if not m_theme or not m_xaml:
    raise SystemExit("提取失败")
theme, xaml = m_theme.group(1), m_xaml.group(1)

ver = re.search(r'\$AppVersion\s*=\s*"([^"]+)"', text).group(1)
xaml = xaml.replace("$ThemeResources", theme).replace("$AppBuildLabel", "v" + ver)

# 剩下的 $ 插值（若有）会破坏 XAML，直接报出来
left = sorted(set(re.findall(r"\$[A-Za-z_][A-Za-z0-9_]*", xaml)))
open(out_path, "w", encoding="utf-8").write(xaml)
print(f"已写出 {out_path}  行数={xaml.count(chr(10))+1}  剩余插值={left}")
