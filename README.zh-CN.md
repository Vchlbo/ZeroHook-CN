# ZeroHook 中文版

[下载最新版本](https://github.com/GS-ZeroHook/ZeroHook/releases/latest) · [Discord](https://discord.gg/ultraplace) · [技术文档](docs/ZeroHook-Documentation.pdf) · [基准测试](#基准测试)

**阻止覆盖层和后台膨胀软件钩进你的游戏。无常驻后台、无托盘图标、100% 可逆。**

> 本仓库是 [GS-ZeroHook/ZeroHook](https://github.com/GS-ZeroHook/ZeroHook) 的**简体中文本地化版本**（GPL v3 允许的分支）。
> 上游英文原文见 [README.md](README.md)。中文版的构建方式、更新策略见文末 [关于中文版](#关于中文版)。

![ZeroHook 中文版主界面](zh/build/ui-zh.png)

<details>
<summary><b>实时 DLL 钩子</b>（点击展开截图）</summary>

![实时 DLL 钩子](zh/build/ui-tab1.png)

</details>

<details>
<summary><b>Defender 排除项</b>（点击展开截图）</summary>

![Defender 排除项](zh/build/ui-tab2.png)

</details>

<details>
<summary><b>电脑诊断</b>（点击展开截图）</summary>

![电脑诊断](zh/build/ui-tab3.png)

</details>

---

## 快速开始

ZeroHook 是一个免费开源的 Windows 10/11 工具，用于找出并屏蔽第三方覆盖层 DLL、Vulkan 隐式层、Xbox Game Bar 捕获、遥测，以及在你游戏时仍在后台运行的 RGB、主板等厂商软件（是的，**RGB 守护**设置能让你保留灯效）。它还会实时显示运行中的游戏里究竟加载了哪些钩子 DLL，在只读的**电脑诊断**里检查你的游戏电脑配置、DPC/ISR 中断延迟和 MSI 模式，用通俗语言解释崩溃和驱动错误，并可以把游戏加入 Windows Defender 排除项。

### 方式一：运行中文版 exe

```powershell
# 在本仓库目录下
.\zh\build\ZeroHook.zh.exe
```

它会请求管理员权限（一次 UAC 提示）。首次启动后建议在窗口底部勾选 **开始菜单快捷方式**，这样即使临时文件被清理也能继续打开。

### 方式二：直接运行中文版脚本

```powershell
# 以管理员身份打开 PowerShell
powershell -NoProfile -ExecutionPolicy Bypass -File .\zh\build\ZeroHook.zh.ps1
```

> **注意**：`.ps1` 的启动速度、诊断页打开速度都明显慢于 exe（尤其装了第三方实时杀毒时）——exe 里预编译了 Win32 辅助函数，脚本版则需按需编译。
>
> **编码提醒**：中文版脚本必须是 **UTF-8 with BOM**。若你用编辑器另存，请务必保留 BOM，否则 Windows PowerShell 5.1 会按 GBK 解码导致乱码和解析失败。

### 自己从源码构建

```powershell
# 一条命令：应用词表 → 结构校验 → 组装 XAML → 渲染截图 → 编译 exe
powershell -NoProfile -ExecutionPolicy Bypass -File .\zh\build-zh.ps1
```

产物在 `zh\build\ZeroHook.zh.exe`。

---

## 首次使用

1. 勾选按钮下方 **屏蔽** 行里的各个选项，然后点击 **一键全部屏蔽**（推荐）。它会一次性屏蔽覆盖层钩子、厂商服务、启动项和后台任务，以及所有选项覆盖的内容。第一次运行时它会询问你想保留哪些覆盖层和应用（Steam 和 Discord 覆盖层、NVIDIA 应用、RivaTuner（RTSS）、RGB 软件等；同一组里有多个应用时，只勾你实际在用的）——在该窗口或 **排除清单...** 里点击 **FPS 开销**（或主界面左下角的 **覆盖层与后台应用 FPS 开销**），可以查看 **覆盖层与钩子** 和 **主板与后台** 两类中每一项的典型 FPS、帧时间和内存开销。首次启动时 ZeroHook 会用一个小欢迎窗口提示这些，第一次「一键全部屏蔽」完成后会礼貌地询问 **稍后重启 / 立即重启**。
2. **自动运行** 会随之开启，之后每次登录都会自动重新应用你的屏蔽；当检测到 Steam、Epic、GOG Galaxy、EA app、Ubisoft Connect 或 Discord 时，还会注册一个伴随任务，在它们启动 20 秒后重新应用其覆盖层与 Vulkan 层屏蔽。
3. **重启 Windows**，然后确认一切正常：RGB 灯效、鼠标键盘软件、手柄。
4. 有东西不工作了？用 **恢复选中项...** 只把那一项恢复，并加入 **排除清单** 让它保持不屏蔽。或者点 **全部恢复** 撤销全部。任何文件都不会被删除，试错没有代价。

用 RGB 灯效？打开 **RGB 守护**：第一次「一键全部屏蔽」在屏蔽你的 RGB 应用时会询问一次。你的 RGB 应用保持被屏蔽，在登录时设置好灯效后自动关闭，因此游戏时它不会轮询硬件，有助于 1% low。设置好之后你可以关掉 ZeroHook：它不需要常驻后台。

想更温和？**仅屏蔽覆盖层钩子** 只屏蔽覆盖层、Vulkan 层和 Game Bar，不动服务、启动项和任务，它开启的自动运行也是如此。

---

## 基准测试

每个测试都在「未装 ZeroHook」和「装了 ZeroHook」两种状态下各跑一遍：内置游戏基准、CapFrameX 采集、空闲时的任务管理器，来自作者本人的电脑和 ZeroHook 用户。

**CPU 瓶颈 vs GPU 瓶颈**：ZeroHook 去掉的是每帧的覆盖层钩子、后台传感器轮询和多余进程——这些开销压在 CPU、呈现线程、帧生成节奏、内存和显存上，而不是 GPU 的原始着色速度。当游戏受 CPU 限制或运行在高帧率（1080p/1440p、竞技射击、繁忙开放世界）时，削减这些开销能同时提升平均 FPS 和 1% / 0.1% low。当游戏严重受 GPU 限制（例如 4K 全光追的《黑神话：悟空》）时，平均 FPS 不变——但更少的后台 CPU 唤醒卡顿、没有钩子干扰呈现线程，仍能改善 1% / 0.1% low 和帧生成节奏；同时把覆盖层捕获缓冲和后台 GPU/WebView2 应用移出内存可以释放显存（悟空测试中释放 1.3 GB），这能让贴着显存上限的游戏不再持续卡顿。

### 作者测试（Ryzen 7 9800X3D + RTX 5080）

| 测试项 | 结果 |
|---|---|
| Windows 空闲（64 GB） | 内存 −7.2 GB（−62.6%），进程 −127 |
| 《刺客信条：英灵殿》4K | 平均 FPS +7.2%，1% low +8.2%，0.1% low +7.2% |
| 《古墓丽影：暗影》1080p | 平均 FPS +7.8%，GPU 95% 场景 +9.5% |
| 《古墓丽影：暗影》4K | 平均 FPS +5.6% |
| 《Avowed》4K（CapFrameX） | 平均 FPS +4.6%，1% low +8.3%，0.1% low +15.6% |
| 《黑神话：悟空》4K 全光追 | 显存 −1.3 GB（−11.6%），FPS 持平（GPU 瓶颈） |
| Windows 空闲（16 GB 笔记本） | 内存 −2.4 GB（−23.8%） |

### 用户测试

| 测试项 | 结果 |
|---|---|
| 《刺客信条：影》（Ryzen 7 5800X3D + RTX 4080） | 平均 FPS +8.3% |
| Windows 空闲（32 GB） | 内存 −5.2 GB |

完整的截图、时间线 GIF 与逐项数据表见英文原版 [README.md](README.md#benchmarks)。

---

## 为什么选 ZeroHook？

### 「已关闭」的覆盖层仍会加载进游戏

在 Steam 里关闭「游戏内覆盖」只是让覆盖层不显示，`GameOverlayRenderer64.dll` 依然会注入游戏。同理 Discord、NVIDIA、AMD、Epic、EA、Ubisoft、GOG、Overwolf、OBS、Medal、RTSS 等都有类似行为。ZeroHook 在**文件层面**屏蔽这些 DLL，即使它们在各自设置里处于关闭状态。

### DLSS 会带入 NVIDIA 遥测和用不到的 AI 插件

DLSS 会加载 `NvTelemetryAPI64.dll` 以及 RTX 动态鲜艳度（DeepDVC）插件——即使效果本身没开。ZeroHook 可以只屏蔽遥测和该插件，DLSS、帧生成和 Reflex 仍正常工作。

### Steam Fossilize 可能拖慢每一帧

Steam 的着色器录制插件在某些启动情况下会每帧运行数千次。ZeroHook 可以关闭它（默认开启），显著改善 1% low。

### RGB、风扇和监控软件损害 1% low

这些应用每秒轮询 GPU、CPU、主板 SMBus/EC 传感器 1–2 次，每次轮询可能造成 10–30 ms 以上的 GPU/SMBus 停顿，表现为反复的微卡顿和更低的 1% / 0.1% low。

### 隐藏的 Web 应用和后台套件消耗内存、CPU 和 GPU

Microsoft Edge WebView2 常驻在后台占用 GPU；各种启动器、小组件、Copilot 也在抢资源。

### 减少 OLED/VA 显示器上的 VRR 闪烁

更稳定的帧时间可以减少可变刷新率下的亮度闪烁。

### 设置一次，长期有效

**自动运行**会在每次登录后重新应用屏蔽，应对启动器更新把 DLL 放回来的情况。

---

## 功能

### 膨胀与覆盖层屏蔽

| 机制 | 做法 |
|---|---|
| 覆盖层 / 捕获 DLL | 用「拒绝读取和执行」权限（Deny Read & Execute）阻止加载，不删除文件 |
| Vulkan 隐式层 | 通过注册表禁用层 |
| Xbox Game Bar / Game DVR | 关闭后台录制与启动弹窗 |
| 厂商服务 | 把服务启动类型改为手动并停止 |
| 启动项 / 计划任务 | 禁用对应启动项与任务 |
| Windows / 浏览器设置 | 通过策略键设置，可精确回滚 |

### 选项（按钮下方那一行）

| 选项 | 默认 | 作用 |
|---|---|---|
| Steam Fossilize | 开 | 屏蔽 Steam 着色器录制插件 |
| Steam 网页助手 | 开 | 关闭 Steam 内嵌网页的 GPU 加速 |
| AI 服务 | 开 | 把 Claude/ChatGPT 后台服务与 Windows AI 服务设为手动 |
| 遥测 | 开 | 关闭只发送使用数据的组件 |
| Windows 附加项 | 开 | 关闭 DiagTrack、小组件、电话连接等 |
| 后台更新程序 | 关 | 关闭各类自动更新程序 |
| 浏览器 AI 模型 | 关 | 阻止 Chrome/Edge 下载设备端 AI 模型 |
| 隐私 | 关 | 关闭 Windows/Edge 上报的诊断与广告数据 |
| Game Bar 后台 | 关 | 阻止 Game Bar 后台常驻 |

其余功能：**实时 DLL 钩子**、**Defender 排除项**、**电脑诊断**（健康检查 / DPC 与延迟 / MSI 模式与中断）、**Windows 错误**、**游戏模式列表**、**游戏启动器**、**控制器**、**Windows 调整**、**超频/降压与显卡工具**、**RGB 守护**。

### 实时 DLL 钩子

选择目标游戏后可以「扫描一次」或「开始监视」，实时列出加载/卸载的外部钩子 DLL，并显示图形 API、DLSS/FSR/Reflex 状态、游戏模式、FTH 状态和反作弊信息。支持自动挂接到已检测商店的游戏。

### Defender 排除项

把游戏文件夹或可执行文件加入 Windows Defender 排除项，减少扫描造成的卡顿。**安全提醒**：Defender 不会检查被排除的文件夹（包括其中的模组和下载内容），请只排除你当前在玩的、信任的游戏。

### 电脑诊断（只读）

- **电脑健康检查**：内存频率（XMP/EXPO）、显示器刷新率、ReBAR、HAGS、窗口化/VRR、电源计划、游戏模式、内核隔离、FTH、WerSvc、页面文件、硬盘健康。
- **DPC 与延迟检查**：用 Windows 内置内核跟踪（无需第三方驱动）测量定时器唤醒延迟、每 CPU 中断/DPC 负载、每驱动 DPC/ISR 耗时。
- **MSI 模式与中断**：PCI 设备的 MSI 与传统共享线路 IRQ、CPU 亲和性。

---

## 屏蔽了哪些内容

**一键全部屏蔽**会处理：来自 12 个应用的 64 个覆盖层/捕获 DLL、10 个覆盖层的 Vulkan 层、Steam Fossilize 与 Steam 网页助手、Xbox Game Bar/Game DVR、40 多家厂商的后台软件、11 个游戏启动器、103 项 Windows/浏览器/Steam 设置。

> 逐项清单（每个 DLL 文件名、每个服务名、每个注册表项）非常长，且都是英文技术标识符，**请查阅英文原版 [What ZeroHook Blocks](README.md#what-zerohook-blocks)**，或安装后在 **使用指南** 中查看中文说明。

---

## 如何全部撤销

1. 以管理员身份打开 ZeroHook。
2. 点击 **全部恢复**（右侧红色按钮）。弹窗会告诉你有多少项会被恢复。
3. ZeroHook 屏蔽过的所有内容都恢复原状（DLL、Vulkan 层、Game Bar/DVR、服务、启动项、任务、Windows 与浏览器设置），`ZeroHook_AutoBlock` 和 `ZeroHook_LauncherReapply` 计划任务被移除，Windows 的进程创建审核策略也恢复原样。

**ZeroHook 怎么知道原状？** 在第一次屏蔽某一项之前，它会记录该项原本的状态：服务的启动类型、当时是否在运行、Game DVR 与 Game Bar 的取值、某项 Windows 或浏览器设置的旧值。恢复时按记录还原——所以原本是 *手动* 的服务会回到 *手动*，而不是 *自动*。

**本来就关着的保持关闭。** 在 ZeroHook 第一次看到它之前就已关闭的项，ZeroHook 从未改动，恢复时不会碰它。如果希望这些也一并开启，在「全部恢复」窗口中勾选相应选项。

**全部恢复** 会保留开始菜单快捷方式；取消勾选 **开始菜单快捷方式** 可将其移除。

Windows Defender 排除项是独立的：默认「全部恢复」不会动它们，除非你在 **Defender 排除项** 页勾选 **「全部恢复」也会移除 ZeroHook 添加的排除项**。该页的 **移除 ZeroHook 排除项** 可随时移除通过 ZeroHook 添加的排除项。

只想撤销几项？用 **恢复选中项...**。它会把在 ZeroHook 之前就已关闭的项标记为 **原本关闭**：快速选择会跳过它们，你自己勾选则会开启。若自动运行已开启，请把恢复的项加入排除清单，否则下次登录会被再次屏蔽。

---

## 系统要求

- **Windows 10 或 11**
- **Windows PowerShell 5.1**（系统内置）
- **管理员权限**：ZeroHook 会自动请求。修改文件权限、服务、计划任务、注册表键和 Defender 排除项都需要它。
- **你的账户不必是管理员**：若不是，Windows 会要求输入管理员账户密码，并以该管理员身份运行 ZeroHook。ZeroHook 会识别并针对你当前登录的账户工作——你的启动项、商店应用启动任务、Game DVR、按账户保存的设置、以及你自己用户目录里的覆盖层（例如 Discord 的）才会被屏蔽和恢复。**RGB 守护**以你的账户启动 RGB 应用，因此需要管理员权限的应用（如 MSI Mystic Light）会被跳过。
- **一台电脑上有多个 Windows 账户也没问题**：服务、计划任务、Program Files 里的覆盖层和 Windows 策略对所有账户一致；启动项、Game DVR、按账户保存的设置和用户目录里的覆盖层属于单个账户。**自动运行**也是按账户的，每个使用 ZeroHook 的账户各有一份。

---

## 命令行

```powershell
# 打开界面（需管理员权限的 PowerShell）
.\ZeroHook.ps1

# 无窗口重新应用已保存的屏蔽（自动运行任务执行的就是这个）
.\ZeroHook.ps1 -AutoBlock

# 仅本次会话开启调试日志
.\ZeroHook.ps1 -DebugLog
```

---

## 文件与日志

| 路径 | 内容 |
|---|---|
| `%LOCALAPPDATA%\ZeroHook\exclusions.json` | 你的排除清单 |
| `%LOCALAPPDATA%\ZeroHook\settings.json` | 你的选项与设置，以及哪些 Defender 排除项和游戏模式列表条目是通过 ZeroHook 添加的 |
| `%LOCALAPPDATA%\ZeroHook\store-games.json` | 记住的游戏库，加快启动 |
| `%LOCALAPPDATA%\ZeroHook\Logs\zerohook-current.log` | 应用日志 |
| `%LOCALAPPDATA%\ZeroHook\Logs\zerohook-autoblock.log` | 自动运行日志 |
| `%LOCALAPPDATA%\ZeroHook\Logs\zerohook-changes.log` | ZeroHook 做过的每一次更改（保留 90 天） |
| `%LOCALAPPDATA%\ZeroHook\Logs\zerohook-report-*.txt` | 已保存的错误报告 |
| `%ProgramData%\ZeroHook\` | 自动运行启动的 ZeroHook 副本（仅管理员可改） |
| `%ProgramData%\ZeroHook\Temp\` | 管理员保护的临时文件夹（DPC 跟踪、系统扫描暂存、更新下载） |
| `%ProgramData%\ZeroHook\autorun.lock` | 自动运行工作时持有的锁文件，避免两个账户的自动运行冲突 |
| `%ProgramData%\ZeroHook\undo-record.txt` | 撤销记录：每一项在首次被屏蔽前的原状 |
| `%ProgramData%\ZeroHook_StartupBackup\` | ZeroHook 移出的启动快捷方式 |
| `%APPDATA%\Microsoft\Windows\Start Menu\Programs\ZeroHook.lnk` | 开始菜单快捷方式（若你勾选过） |

---

## 报告问题

1.（可选）打开 **诊断 > 调试模式**，然后复现问题。
2. 点击 **诊断 > 保存报告**，资源管理器会定位到报告文件。
3. 把文件附加到 GitHub issue 或发送到 Discord。

报告除日志外还包含你的选项、CPU/GPU/驱动、内存、主板、杀毒软件、Defender 状态、通过 ZeroHook 添加的排除项、ZeroHook 做过的更改和近期错误。报告中的用户名和计算机名已脱敏。公开分享前请自行检查内容。

---

## 注意事项

- **反作弊与启动器**：修改启动器或覆盖层 DLL 的权限，极少数情况下可能触发启动器完整性检查、反作弊警告或部分网游崩溃。若游戏异常，用 **恢复选中项...** 恢复该应用的 DLL 并加入排除清单。
- **Steam 游戏中的手柄**：PlayStation、Switch、Valve Steam Controller 等非 Xbox 手柄在只支持 Xbox 手柄的 Steam 游戏中依赖 Steam Input，而它需要 Steam 覆盖层。若手柄在游戏中失效，点击 **控制器** 一键保留 Steam 覆盖层，或用 **排除清单... > Steam 覆盖层**。ZeroHook 从不改动 Windows 的控制器服务（`XboxGipSvc`、`GameInputSvc`）。
- **服务副作用**：停止厂商服务可能暂停 RGB 同步、风扇/水泵曲线、外设宏或云同步（OneDrive、Dropbox），直到恢复为止。可用排除清单里的快速选择保留它们，或尝试 **RGB 守护**。
- **杀毒软件警告**：部分杀毒软件会对会修改服务和文件权限的新的、未签名工具报警。请只从本仓库或上游 Releases 下载，源码完全公开。
- **完全可审计**：ZeroHook 的全部逻辑在 `ZeroHook.ps1` 中，`ZeroHook.exe` 只额外加了很小的 C# 启动器（`launcher/ZeroHookLauncher.cs`）和预编译的 Win32 辅助函数（`launcher/ZeroHookNative.cs`）。

---

## 代码签名策略

上游的 Windows 发布版由 GitHub Actions 从带标签的源码构建，因此 exe 始终与可读代码一致。每个版本还附带 `ZeroHook.ps1` 和 `SHA256SUMS.txt`，并公布两者的 SHA-256。

上游发布目前**未做代码签名**，因此 Windows SmartScreen 和部分杀毒软件首次运行 `ZeroHook.exe` 时可能报警。核对下载是否为正版：用 PowerShell 执行 `Get-FileHash .\ZeroHook.exe`，与发布页公布的 SHA-256 比对。

### 隐私

ZeroHook 不收集、不发送个人数据。上游版本打开时会向 GitHub（`api.github.com`）查询是否有新版本，不发送任何关于你或你电脑的信息。

**中文版默认完全不联网检查更新**（见下节），因此不会产生任何与 GitHub 的通信。

---

## 许可证

ZeroHook 是自由软件，采用 [GNU 通用公共许可证 v3.0](LICENSE)。你可以使用、修改和再分发；任何分发修改版本的人都必须以相同条款公开其源码。本软件不提供任何担保。

`ZeroHook.exe` 通过 `Build-ZeroHook.ps1` 使用 Roslyn（.NET SDK 的 C# 编译器，或 Windows 内置的 `csc.exe` 作为后备）构建，把 `ZeroHook.ps1` 嵌入到小型 C# 启动器中。以上均以 GPL v3 授权。

Copyright (C) 2026 GS-ZeroHook and contributors.

---

## 关于中文版

### 构建管线

中文化**不逐句改源码**，而是采用「构建期白名单替换」：

```
ZeroHook.ps1（上游英文，保持原样，可随时 git pull 同步）
        │
        ├─ zh/lang/*.json      中文词表（界面文案 → 译文）
        │                       · 全局词条：整句/长词，出现即替换
        │                       · .contextual：短词（Add/Blocked/ACTIVE…）只在界面位置替换
        │                       · rules：带变量的模板串，用正则保留 $变量
        │
        ├─ zh/tools/apply_zh.py    替换引擎（状态机分词，保护注释/转义/插值/逻辑串）
        ├─ zh/tools/check_remaining.py  残留检测：列出仍是英文的界面文字
        ├─ zh/tools/generate-icon.ps1   绘制中文版专属图标（蓝色盾牌 + CN 字标，9 尺寸）
        ├─ zh/tools/brand_zh.py    品牌化注入：内嵌图标 base64 + 对外显示名 → ZeroHook-CN
        └─ zh/build-zh.ps1         一键构建 + 结构校验
                │
                └─ zh/build/ZeroHook.zh.ps1 → ZeroHook.zh.exe
```

**中文版品牌**：图标与对外显示名均区别于官方（蓝色盾牌 CN / `ZeroHook-CN`），避免被误认为官方版本。
但**内部标识符保持不变**——服务名 `ZeroHook_AutoBlock`、计划任务 `ZeroHook_LauncherReapply`、
配置目录 `%LOCALAPPDATA%\ZeroHook`、产品名校验、函数名等一律不动，否则会破坏自动运行、配置读取与回滚。
`brand_zh.py` 用逐条精确匹配 + 命中数校验（幂等）实现这一点，绝不做全局字符串替换。

**为什么不用「直接改源码」？**

1. 这工具自带自动更新，会从上游 Releases 换掉自己的 exe——硬改源码会被英文版覆盖。
2. 4 万行里大量英文串是**逻辑用的**（服务名、注册表值、路径比较），误翻会直接坏功能。白名单机制保证只动确认是界面文字的字面量。

**安全校验**：构建时用 PowerShell 解析器校验语法必须 0 错误，且 token 数量与原文偏差不超过阈值，否则中止——这能第一时间发现「译文破坏了语法结构」。

### 更新策略（重要）

中文版**已关闭指向上游的自动更新**（脚本内 `$Script:ZhBuild` 标记）：

- `Get-NewestZeroHookRelease` 直接返回空 → 界面不再提示更新；
- `Get-AutoInstallUpdates` 恒为 `$false` → 永远不会自动安装。

原因见上游 README 的 Forks 一节：**如果指向官方仓库，分支会在下次更新时把自己替换成英文官方版**。

要跟进上游新版本，用这条流程（而不是在程序里点更新）：

```powershell
git fetch origin && git merge origin/main   # 同步上游
powershell -File .\zh\build-zh.ps1          # 重新构建中文版
python .\zh\tools\check_remaining.py        # 查看新增的未翻译界面文字
```

上游新增的界面文案会以英文显示，把它加进 `zh/lang/*.json` 再重新构建即可。

### 当前翻译覆盖

| 范围 | 状态 |
|---|---|
| 主窗口、6 张卡片、按钮、选项行、底部栏 | 已翻译 |
| 5 个标签页标题与主要控件 | 已翻译 |
| 各弹窗标题、说明、按钮（引导、更新日志、覆盖层状态、FPS 开销、游戏模式列表、启动器、控制器、Windows 调整、超频工具、RGB 守护、Defender 各弹窗、欢迎、重启提示） | 已翻译 |
| 选项的长段 ToolTip 说明 | 已翻译 |
| 状态与计数文案（已屏蔽/已保留/生效中等） | 已翻译 |
| 活动日志里的诊断/调试行 | 部分保留英文（属于技术日志，含大量服务名与路径） |

`python zh/tools/check_remaining.py` 会输出当前仍为英文的界面文字清单（`zh/build/remaining.txt`），便于持续补充。

### 与上游的关系

- 本分支遵循 GPL v3，保留原版权与许可声明，并明确标注为**非官方中文版**。
- 建议上游的 Forks 指引：分支应使用**不同的名称和图标**，并指向**自己的更新仓库**。本分支已按此处理：仓库名 `ZeroHook-CN`、专属蓝色盾牌 CN 图标、对外显示名 `ZeroHook-CN`，且已阻断指向上游的自更新——不会在更新时把自己替换回官方英文版。
