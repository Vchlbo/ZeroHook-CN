# ZeroHook 中文版一键构建
#   1. 应用词表，生成 zh\build\ZeroHook.zh.ps1
#   2. 结构校验（语法 0 错误 + token 数量偏差在阈值内）
#   3. 组装 XAML 供离线渲染
#   4. 用上游构建脚本编译中文版 exe
#
# 用法：powershell -NoProfile -ExecutionPolicy Bypass -File zh\build-zh.ps1
#       -SkipExe    只生成源码与截图，不编译
param(
    [switch]$SkipExe,
    [switch]$SkipRender,
    [string]$OutputExe = ""
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$build = Join-Path $repo "zh\build"
$stage = Join-Path $build "stage"

function Step($msg) { Write-Host "==> $msg" -ForegroundColor Cyan }

# ---------- 1. 生成中文源码 ----------
Step "应用中文词表"
python (Join-Path $repo "zh\tools\apply_zh.py") --apply
if ($LASTEXITCODE -ne 0) { throw "apply_zh.py 失败" }

$zh = Join-Path $build "ZeroHook.zh.ps1"
$src = Join-Path $repo "ZeroHook.ps1"

# ---------- 2. 结构校验 ----------
Step "结构校验"
$e1 = $null; $t1 = $null
[System.Management.Automation.Language.Parser]::ParseFile($zh, [ref]$t1, [ref]$e1) | Out-Null
$e0 = $null; $t0 = $null
[System.Management.Automation.Language.Parser]::ParseFile($src, [ref]$t0, [ref]$e0) | Out-Null

if ($e1.Count -gt 0) {
    $e1 | Select-Object -First 5 | ForEach-Object { Write-Host ("  行 {0}: {1}" -f $_.Extent.StartLineNumber, $_.Message) -ForegroundColor Red }
    throw "中文版语法错误 $($e1.Count) 个，已中止"
}
$delta = [Math]::Abs($t1.Count - $t0.Count)
if ($delta -gt 200) { throw "token 数量偏差过大 ($delta)，疑似结构被破坏，已中止" }
Write-Host ("  语法 0 错误；token {0} vs 原文 {1}（偏差 {2}）" -f $t1.Count, $t0.Count, $delta) -ForegroundColor Green

# ---------- 3. 组装 XAML ----------
Step "组装 XAML"
python (Join-Path $repo "zh\tools\compose_xaml.py")
if ($LASTEXITCODE -ne 0) { throw "compose_xaml.py 失败" }

# ---------- 4. 渲染截图 ----------
if (-not $SkipRender) {
    Step "渲染主界面截图"
    & powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File (Join-Path $repo "zh\tools\render-ui.ps1") |
        ForEach-Object { Write-Host "  $_" }
}

# ---------- 5. 编译 exe ----------
if ($SkipExe) { Step "已跳过编译"; return }

Step "准备编译目录"
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage -Force | Out-Null
Copy-Item $zh (Join-Path $stage "ZeroHook.ps1")
Copy-Item (Join-Path $repo "Build-ZeroHook.ps1") $stage
Copy-Item (Join-Path $repo "Build-ZeroHook.cmd") $stage
Copy-Item (Join-Path $repo "launcher") $stage -Recurse
New-Item -ItemType Directory -Path (Join-Path $stage "assets") -Force | Out-Null
# 用中文版专属图标（蓝色盾牌 CN）替换官方绿色斜杠零
Copy-Item (Join-Path $repo "zh\assets\ZeroHook-CN.ico") (Join-Path $stage "assets\ZeroHook.ico")

# 品牌化注入：内嵌图标 base64 + 对外显示名 → ZeroHook-CN
# 内部标识符（服务名/路径/产品校验/函数名）保持不变
Step "注入 ZeroHook-CN 品牌"
python (Join-Path $repo "zh\tools\brand_zh.py")
if ($LASTEXITCODE -ne 0) { throw "brand_zh.py 失败" }

if (-not $OutputExe) { $OutputExe = Join-Path $build "ZeroHook.zh.exe" }

Step "编译 exe"
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $stage "Build-ZeroHook.ps1") -OutputFile $OutputExe |
    ForEach-Object { Write-Host "  $_" }
if ($LASTEXITCODE -ne 0) { throw "编译失败" }

Step "完成"
Write-Host ("  中文版 exe: {0} ({1:N0} KB)" -f $OutputExe, ((Get-Item $OutputExe).Length / 1KB)) -ForegroundColor Green
