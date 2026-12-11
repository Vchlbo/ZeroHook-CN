# 离线渲染主窗口 XAML 到 PNG，用于中文化验收（不启动工具、不做任何系统改动）。
# 前置：先运行 python zh\tools\compose_xaml.py 生成 zh\build\ui.xaml
param(
    [string]$XamlFile = "D:\DEV\ZeroHook\zh\build\ui.xaml",
    [string]$Out = "D:\DEV\ZeroHook\zh\build\ui-zh.png",
    [int]$TabIndex = -1
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase

$text = [System.IO.File]::ReadAllText($XamlFile, [System.Text.Encoding]::UTF8)
$win = [System.Windows.Markup.XamlReader]::Parse($text)
$win.WindowStartupLocation = 'Manual'
$win.Left = -40000
$win.Top = -40000
$win.ShowInTaskbar = $false
$win.Show()
$win.UpdateLayout()

# 可选：切到指定标签页再截图，用于验收各页面文案
if ($TabIndex -ge 0) {
    $tabs = $win.FindName('MainTabs')
    if ($tabs) { $tabs.SelectedIndex = $TabIndex }
    $win.UpdateLayout()
}
[System.Windows.Threading.Dispatcher]::CurrentDispatcher.Invoke(
    [System.Windows.Threading.DispatcherPriority]::ApplicationIdle, [action]{}) | Out-Null

$w = [int][Math]::Ceiling($win.ActualWidth)
$h = [int][Math]::Ceiling($win.ActualHeight)
if ($w -le 0 -or $h -le 0) { $w = 1320; $h = 920 }

$bmp = New-Object System.Windows.Media.Imaging.RenderTargetBitmap($w, $h, 96, 96, [System.Windows.Media.PixelFormats]::Pbgra32)
$bmp.Render($win)
$enc = New-Object System.Windows.Media.Imaging.PngBitmapEncoder
$enc.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($bmp))
$fs = [System.IO.File]::Create($Out)
try { $enc.Save($fs) } finally { $fs.Close() }
$win.Close()
"已渲染: $Out ($w x $h)"
