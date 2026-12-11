#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZeroHook-CN 品牌化注入器。

设计原则：
  在 apply_zh.py 生成中文源码之后、编译之前运行，只做两类改动：
    A. 把内嵌图标 base64 换成 zh/assets/ZeroHook-CN.ico
    B. 把「对外显示名」从 ZeroHook 换成 ZeroHook-CN

  绝不碰「内部标识符」：服务名 ZeroHook_AutoBlock、计划任务名、
  配置路径 %LOCALAPPDATA%\\ZeroHook、产品名校验、函数名 Show-ZeroHookMessage、
  TaskbarAppId 等。这些改了会破坏自动运行、配置读取与回滚。
  因此采用逐条精确匹配（带上下文），不做全局字符串替换。

用法：
  python zh/tools/brand_zh.py            # 注入到 zh/build 与 zh/build/stage
  python zh/tools/brand_zh.py --check    # 只检查改动点是否命中，不写文件
"""

import argparse
import base64
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "zh", "build")
STAGE = os.path.join(BUILD, "stage")
ICON = os.path.join(ROOT, "zh", "assets", "ZeroHook-CN.ico")

PS_GEN = os.path.join(BUILD, "ZeroHook.zh.ps1")
PS_STAGE = os.path.join(STAGE, "ZeroHook.ps1")
LAUNCHER_GEN = os.path.join(STAGE, "launcher", "ZeroHookLauncher.cs")
MANIFEST_GEN = os.path.join(STAGE, "launcher", "ZeroHook.manifest")
BUILD_SCRIPT_GEN = os.path.join(STAGE, "Build-ZeroHook.ps1")

# ---- 显示名改动点：每条都是「完整上下文 → 精确替换」，命中数必须恰好为 expected ----
DISPLAY_EDITS = [
    # (文件类别, 正则, 替换文本, 期望命中数, 说明)
    ("ps", r'(\[string\]\$Title = )"ZeroHook"', r'\1"ZeroHook-CN"', 1,
     "Show-ZeroHookMessage 默认弹窗标题"),
    ("ps", r'(SetWindow\(\$hwnd, \$Script:TaskbarAppId, [^\n]*?, )"ZeroHook"(, "\$TaskbarIconPath,0"\))',
     r'\1"ZeroHook-CN"\2', 1, "任务栏右键跳转菜单显示名"),
    ("cs", r'(?m)^(\s*Title = )"ZeroHook"', r'\1"ZeroHook-CN"', 1, "splash 窗口标题"),
    ("cs", r'(_windowTitle = )"ZeroHook"', r'\1"ZeroHook-CN"', 1, "控制台宿主窗口标题"),
    ("manifest", r'(<assemblyIdentity [^>]*\bname=")ZeroHook(")', r'\1ZeroHook-CN\2', 1,
     "程序集清单名称"),
    ("build", r'(\[assembly: AssemblyTitle\(")ZeroHook("\)\])', r'\1ZeroHook-CN\2', 1,
     "AssemblyTitle"),
    ("build", r'(\[assembly: AssemblyProduct\(")ZeroHook("\)\])', r'\1ZeroHook-CN\2', 1,
     "AssemblyProduct"),
]


def fail(msg):
    print("错误: " + msg, file=sys.stderr)
    sys.exit(1)


def replace_icon_b64(text, b64):
    """替换 $ZeroHookIconBase64 here-string 的内容。"""
    pat = re.compile(r"(\$ZeroHookIconBase64\s*=\s*@'\n)(.*?)(\n'@)", re.S)
    matches = list(pat.finditer(text))
    if len(matches) != 1:
        fail(f"内嵌图标 base64 块命中 {len(matches)} 处，期望 1 处，已中止")
    m = matches[0]
    return text[:m.start()] + m.group(1) + b64 + m.group(3) + text[m.end():]


def branded_pattern(pattern):
    """把匹配 ZeroHook 的正则改成匹配 ZeroHook-CN，用于幂等检测。
    规则里 ZeroHook 出现在三种形式：'"ZeroHook"'、'ZeroHook("'、'ZeroHook\\)'。
    统一用「后面不跟 -CN」的负向断言思路：直接把裸 token 替换为 ZeroHook-CN。
    """
    return pattern.replace("ZeroHook", "ZeroHook-CN")


def inject(text, category, check_only, report, label):
    hits = 0
    for cat, pattern, repl, expected, desc in DISPLAY_EDITS:
        if cat != category:
            continue
        found = len(re.findall(pattern, text))
        already = len(re.findall(branded_pattern(pattern), text))
        # 幂等：已是 ZeroHook-CN 视为达标；但不允许新旧混杂
        if found + already != expected:
            fail(f"{label}: 「{desc}」未品牌化 {found} 处 + 已品牌化 {already} 处，"
                 f"合计应为 {expected} 处，已中止")
        hits += found
        if found and not check_only:
            text = re.sub(pattern, repl, text)
        state = "已品牌化(跳过)" if found == 0 else f"x{found}"
        report.append(f"  {label}: {desc} {state}")
    return text, hits


def process_text_file(path, category, check_only, report, b64=None, do_icon=False):
    if not os.path.exists(path):
        fail(f"文件不存在: {path}")
    with open(path, "r", encoding="utf-8-sig") as f:
        text = f.read()
    original = text
    if do_icon:
        text = replace_icon_b64(text, b64)
        report.append(f"  {os.path.basename(path)}: 内嵌图标 base64 已替换")
    text, _ = inject(text, category, check_only, report, os.path.basename(path))
    if text != original and not check_only:
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            f.write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只检查，不写文件")
    args = ap.parse_args()

    if not os.path.exists(ICON):
        fail(f"新图标不存在: {ICON}（请先运行 zh/tools/generate-icon.ps1）")
    with open(ICON, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    report = []
    print("== 品牌化注入检查 ==" if args.check else "== 品牌化注入 ==")

    # 只有 stage 里的文件才被真正编译；zh/build/ZeroHook.zh.ps1 是中间产物，也一起改保持一致。
    # --check 模式下允许 stage 尚未准备（例如构建前的静态检查），只检查已存在的文件；
    # 实际注入（非 --check）则要求全部文件就位，缺一即中止。
    targets = [
        (PS_GEN, "ps", b64, True),
        (PS_STAGE, "ps", b64, True),
        (LAUNCHER_GEN, "cs", None, False),
        (MANIFEST_GEN, "manifest", None, False),
        (BUILD_SCRIPT_GEN, "build", None, False),
    ]
    for path, category, icon_b64, do_icon in targets:
        if args.check and not os.path.exists(path):
            print(f"  跳过（尚未生成）: {os.path.basename(path)}")
            continue
        process_text_file(path, category, args.check, report,
                          b64=icon_b64, do_icon=do_icon)

    for line in report:
        print(line)
    print("检查通过，未写文件。" if args.check else "注入完成。")


if __name__ == "__main__":
    main()
