#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZeroHook 中文化构建期替换引擎。

设计原则（安全第一）：
  1. 只替换「词典里明确登记」的完整字面量，其余一律不动。
     逻辑用的字符串（服务名 / 注册表值 / 路径比较）不进词典 → 永不被改。
  2. 用状态机分词，正确处理注释、单引号、双引号、反引号转义、$( ) 子表达式、
     here-string，避免正则误伤。
  3. 含 $ 插值的字符串默认跳过（留待规则层处理），保证变量不被破坏。
  4. XAML here-string 走属性替换（Text=/Content=/Header=/ToolTip=），
     属性值里的 &amp; / &#x25BE; 等实体原样保留。

用法：
  python zh/tools/apply_zh.py --check     # 覆盖率报告，不写文件
  python zh/tools/apply_zh.py --apply     # 生成 zh/build/ZeroHook.zh.ps1
"""

import argparse
import json
import os
import re
import sys
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "ZeroHook.ps1")
DICT_FILE = os.path.join(ROOT, "zh", "lang", "zh-CN.json")
OUT = os.path.join(ROOT, "zh", "build", "ZeroHook.zh.ps1")

# 出现在这些上下文里的字面量视为「逻辑串」，即使词典误收也拒绝替换
LOGIC_HINTS = re.compile(
    r"(?i)(-eq|-ne|-like|-notlike|-match|-notmatch|-contains|-in)\s*[\"']?$"
)
# 绝不翻译的内容特征
PROTECTED = re.compile(
    r"(?i)(HKLM:|HKCU:|HKEY_|\\\\|\.dll\b|\.exe\b|\.sys\b|\.ps1\b|https?://|"
    r"SOFTWARE\\|SYSTEM\\|AppData|ProgramData|%[A-Za-z]+%|\{[0-9A-Za-z]+\})"
)


# ---------------------------------------------------------------- 分词器
def tokenize(text):
    """产出 (kind, start, end, quote, content)。
    kind: 'lit' 普通字符串字面量 | 'here' here-string 块 | 'code' 其它
    """
    i, n = 0, len(text)
    line_start = 0
    while i < n:
        c = text[i]

        # 注释
        if c == "#":
            j = text.find("\n", i)
            i = n if j < 0 else j + 1
            continue

        # here-string 开始： @' 或 @" 后必须紧跟换行
        if c == "@" and i + 1 < n and text[i + 1] in "\"'":
            q = text[i + 1]
            k = i + 2
            while k < n and text[k] in " \t\r":
                k += 1
            if k < n and text[k] == "\n":
                term = "\n" + q + "@"
                j = text.find(term, k)
                if j < 0:
                    j = n
                    end = n
                else:
                    end = j + len(term)
                yield ("here", i, end, q, text[i:end])
                i = end
                continue

        # 双引号字符串
        if c == '"':
            j = i + 1
            depth = 0
            while j < n:
                ch = text[j]
                if ch == "`" and j + 1 < n:
                    j += 2
                    continue
                if depth == 0 and ch == '"':
                    break
                if ch == "$" and j + 1 < n and text[j + 1] == "(":
                    depth += 1
                    j += 2
                    continue
                if depth > 0:
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                j += 1
            yield ("lit", i, j + 1, '"', text[i + 1:j])
            i = j + 1
            continue

        # 单引号字符串
        if c == "'":
            j = i + 1
            while j < n:
                if text[j] == "'":
                    if j + 1 < n and text[j + 1] == "'":
                        j += 2
                        continue
                    break
                j += 1
            yield ("lit", i, j + 1, "'", text[i + 1:j])
            i = j + 1
            continue

        i += 1


def looks_like_xaml(block):
    return "<" in block and re.search(r"<(Window|StackPanel|Grid|TextBlock|Button|Border|UserControl)\b", block)


XAML_ATTR = re.compile(r'(?<![\w.:])(Text|Content|Header|ToolTip|Title)="([^"]*)"')
# 元素内文本，例如 <Hyperlink>Check for updates</Hyperlink>
XAML_INNER = re.compile(r'>([^<>{}]+?)</')


def is_translatable_key(s):
    if not s or len(s) < 2:
        return False
    if not re.search(r"[A-Za-z]", s):
        return False
    if PROTECTED.search(s):
        return False
    return True


# 界面上下文：只有出现在这些位置的短词才替换（避免误伤逻辑常量）
UI_CONTEXT = re.compile(
    r"(?:\.(?:Text|Content|Header|ToolTip)\s*=\s*"
    r"|-(?:Text|Heading|Message|Title|Tip|Label|OkText|CancelText|CheckText|Detail|Extra|Badge|Caption)\s+"
    r"|\b(?:New-UiText|Add-Log|Add-HookLog|Add-GuideLine|Add-GuideTerms|Add-UiCard|New-UiPill"
    r"|New-DefenderCompactPill|New-GuideStatePill|Set-UpdateLinkText|Set-RunningCardText)\b[^;\r\n]*)$"
)


def load_dict():
    """合并 zh/lang 下所有 *.json（便于分批维护与多人协作）。
    返回 (全局词表, 模板规则, 上下文词表)。
    - 全局词表：整句、长词，出现即替换
    - 上下文词表：短词/状态词（Add、Blocked、ACTIVE 等），只在界面位置替换
    """
    import glob
    flat = OrderedDict()
    contextual = OrderedDict()
    rules = []
    for path in sorted(glob.glob(os.path.join(os.path.dirname(DICT_FILE), "*.json"))):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for section, items in data.items():
            if section.startswith("_"):
                continue
            if section == "rules" and isinstance(items, list):
                for pair in items:
                    if isinstance(pair, list) and len(pair) == 2:
                        rules.append((re.compile(pair[0]), pair[1]))
                continue
            if not isinstance(items, dict):
                continue
            target = contextual if section.endswith(".contextual") else flat
            for k, v in items.items():
                if k in target and target[k] != v:
                    print(f"  [警告] 词条冲突: {os.path.basename(path)} -> {k!r}", file=sys.stderr)
                target[k] = v
    return flat, rules, contextual


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--report", default=os.path.join(ROOT, "zh", "build", "report.txt"))
    args = ap.parse_args()

    src = open(SRC, encoding="utf-8").read()
    d, rules, ctx = load_dict()
    print(f"词典词条: {len(d)}  上下文词条: {len(ctx)}  模板规则: {len(rules)}")

    pieces = []          # (start, end, replacement)
    stats = Counter()
    missed = Counter()   # 未命中的界面候选串
    skipped_interp = Counter()

    for kind, s, e, q, content in tokenize(src):
        if kind == "lit":
            target = None
            if content in d:
                target = d[content]
            elif content in ctx:
                # 短词：必须处于界面上下文才替换
                if UI_CONTEXT.search(src[max(0, s - 160):s]):
                    target = ctx[content]
                else:
                    stats["skip_not_ui_context"] += 1
            elif rules:
                newc = content
                for rx, rep in rules:
                    newc = rx.sub(rep, newc)
                if newc != content:
                    target = newc
                    stats["rule_replaced"] += 1

            if target is not None:
                # 逻辑上下文保护：看字面量前 40 字符
                before = src[max(0, s - 40):s]
                if LOGIC_HINTS.search(before):
                    stats["skip_logic"] += 1
                    continue
                quote = q if q == "'" else '"'
                body = target.replace('"', '`"') if quote == '"' else target.replace("'", "''")
                pieces.append((s, e, quote + body + quote))
                if content in d:
                    stats["lit_replaced"] += 1
                else:
                    stats["ctx_replaced"] += 1
                continue

            if q == '"' and "$" in content:
                if is_translatable_key(content) and len(content) > 6:
                    skipped_interp[content] += 1
                stats["skip_interp"] += 1
                continue

            if is_translatable_key(content) and re.search(r"[A-Za-z]{2}", content) and len(content) >= 4:
                missed[content] += 1
        elif kind == "here":
            block = content
            if not looks_like_xaml(block):
                continue
            # here-string 内是纯文本，直接对属性做替换（保留原文长度以外的一切）
            newblock = block

            def repl_attr(m):
                attr, val = m.group(1), m.group(2)
                hit = d.get(val) or ctx.get(val)
                if hit:
                    stats["xaml_attr"] += 1
                    return f'{attr}="{hit}"'
                if is_translatable_key(val) and len(val) >= 4:
                    missed[val] += 1
                return m.group(0)

            newblock = XAML_ATTR.sub(repl_attr, block)

            def repl_inner(m):
                val = m.group(1).strip()
                hit = d.get(val) or ctx.get(val)
                if val and hit:
                    stats["xaml_inner"] += 1
                    # 保留原有前后空白，避免破坏缩进
                    lead = m.group(1)[:len(m.group(1)) - len(m.group(1).lstrip())]
                    tail = m.group(1)[len(m.group(1).rstrip()):]
                    return f'>{lead}{hit}{tail}</'
                return m.group(0)

            newblock = XAML_INNER.sub(repl_inner, newblock)

            if newblock != block:
                pieces.append((s, e, newblock))

    # 应用替换（从后往前，避免偏移失效）
    out = src
    for s, e, r in sorted(pieces, key=lambda x: x[0], reverse=True):
        out = out[:s] + r + out[e:]

    # 结构性规则（不涉及文案，改动明确、可审计）
    STRUCT_RULES = [
        # 中文界面统一用微软雅黑，避免 Segoe UI 缺字时中英混排字重不一致
        (r'FontFamily="Segoe UI"', 'FontFamily="Microsoft YaHei UI"', "字体 -> 微软雅黑"),
        # 原文给 "More:" 固定 46px 宽，中文"更多："更宽会挤到后面按钮，改为最小宽度自适应
        (r'Text="更多：" Width="46"', 'Text="更多：" MinWidth="46"', "更多标签自适应宽度"),

        # --- 禁止向上游自更新：中文版若自动更新，会被英文原版 exe 覆盖 ---
        # 1) 打上中文版标记（放在 $UpdateRepo 定义之后，确保后续函数可见）
        (r'(\$UpdateRepo\s*=\s*"GS-ZeroHook/ZeroHook")',
         r'\1\n$Script:ZhBuild       = $true   # 中文版标记：见 zh/README-zh.md',
         "标记中文版"),
        # 2) 任何"发现新版本"都返回空，界面不会再提示更新
        (r'function Get-NewestZeroHookRelease \{',
         'function Get-NewestZeroHookRelease { if ($Script:ZhBuild) { return $null }',
         "关闭新版本发现"),
        # 3) 双保险：永不自动安装
        (r'return \[bool\]\$DefaultAutoInstallUpdates',
         'return $false   # 中文版：永不自动安装，避免被英文原版覆盖',
         "关闭自动安装"),
    ]
    for pat, rep, label in STRUCT_RULES:
        out, n = re.subn(pat, rep, out)
        if n:
            print(f"结构规则[{label}]: {n} 处")
            stats["struct_" + label] = n

    print(f"字面量替换: {stats['lit_replaced']}   上下文替换: {stats['ctx_replaced']}   规则替换: {stats['rule_replaced']}")
    print(f"XAML 属性替换: {stats['xaml_attr']}   XAML 内文替换: {stats['xaml_inner']}")
    print(f"跳过(含插值): {stats['skip_interp']}  跳过(逻辑上下文): {stats['skip_logic']}  跳过(非界面位置): {stats['skip_not_ui_context']}")
    print(f"未命中候选(唯一): {len(missed)}")

    if args.apply:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        # 必须写 UTF-8 BOM：Windows PowerShell 5.1 读取无 BOM 的 UTF-8 会按系统代码页(GBK)解码，
        # 中文变乱码并导致解析失败。上游是纯 ASCII 所以原本不需要 BOM。
        with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
            f.write(out)
        print(f"已写出: {OUT}")

    if args.report:
        os.makedirs(os.path.dirname(args.report), exist_ok=True)
        with open(args.report, "w", encoding="utf-8") as f:
            f.write("== 未命中界面候选（按出现次数）==\n")
            for k, v in missed.most_common():
                f.write(f"{v:4d}  {k}\n")
            f.write("\n== 跳过：含 $ 插值 ==\n")
            for k, v in skipped_interp.most_common():
                f.write(f"{v:4d}  {k}\n")
        print(f"报告: {args.report}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
