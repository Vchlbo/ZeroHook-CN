# ZeroHook-CN 图标生成器
#   用 .NET System.Drawing 绘制「蓝色圆角方块 + 白色盾牌 + CN 字标」，
#   输出 9 尺寸多帧 ICO（16/20/24/32/40/48/64/128/256），并附一张 PNG 预览。
#
# 用法：powershell -NoProfile -File zh\tools\generate-icon.ps1
#       -Output       指定 ico 输出路径（默认 zh\assets\ZeroHook-CN.ico）
#       -Preview      指定 png 预览路径（默认 zh\assets\ZeroHook-CN-preview.png）
#
# 设计说明：
#   - 与官方「绿色斜杠零」彻底区隔：改用蓝色系 + 盾牌 + CN 字标
#   - 16/20/24 小尺寸省略文字，只保留盾牌轮廓，保证任务栏可辨
param(
    [string]$Output = "",
    [string]$Preview = ""
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

$toolDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = Split-Path -Parent (Split-Path -Parent $toolDir)
if (-not $Output)  { $Output  = Join-Path $repo "zh\assets\ZeroHook-CN.ico" }
if (-not $Preview) { $Preview = Join-Path $repo "zh\assets\ZeroHook-CN-preview.png" }

$outDir = Split-Path -Parent $Output
if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir -Force | Out-Null }

Add-Type -ReferencedAssemblies @(
    "System.Drawing",
    "System"
) @'
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;

public static class CnIconGenerator
{
    static GraphicsPath RoundedRect(float x, float y, float w, float h, float r)
    {
        GraphicsPath p = new GraphicsPath();
        p.AddArc(x, y, r, r, 180, 90);
        p.AddArc(x + w - r, y, r, r, 270, 90);
        p.AddArc(x + w - r, y + h - r, r, r, 0, 90);
        p.AddArc(x, y + h - r, r, r, 90, 90);
        p.CloseFigure();
        return p;
    }

    static GraphicsPath Shield(float x, float y, float w, float h)
    {
        GraphicsPath p = new GraphicsPath();
        float cx = x + w / 2f;
        p.StartFigure();
        p.AddLine(cx, y, x + w, y + h * 0.16f);
        p.AddLine(x + w, y + h * 0.52f, cx, y + h);
        p.AddLine(x, y + h * 0.52f, x, y + h * 0.16f);
        p.CloseFigure();
        return p;
    }

    static Bitmap RenderFull(int size)
    {
        Bitmap bmp = new Bitmap(size, size, System.Drawing.Imaging.PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(bmp))
        {
            g.Clear(Color.Transparent);
            g.SmoothingMode = SmoothingMode.HighQuality;
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.AntiAliasGridFit;
            float s = size / 256f;
            g.ScaleTransform(s, s);

            // 蓝色圆角方块背景
            using (GraphicsPath bg = RoundedRect(10, 10, 236, 236, 50))
            using (LinearGradientBrush brush = new LinearGradientBrush(
                new Rectangle(0, 0, 256, 256),
                Color.FromArgb(42, 112, 240),
                Color.FromArgb(20, 68, 186), 45f))
            {
                g.FillPath(brush, bg);
            }

            // 白色盾牌
            using (GraphicsPath sh = Shield(56, 46, 144, 164))
            {
                g.FillPath(Brushes.White, sh);
            }

            // CN 字标（小尺寸省略）
            if (size >= 32)
            {
                using (Font font = new Font("Segoe UI", 64f, FontStyle.Bold, GraphicsUnit.Pixel))
                using (SolidBrush textBrush = new SolidBrush(Color.FromArgb(30, 92, 214)))
                {
                    StringFormat sf = new StringFormat();
                    sf.Alignment = StringAlignment.Center;
                    sf.LineAlignment = StringAlignment.Center;
                    RectangleF rect = new RectangleF(56, 60, 144, 116);
                    g.DrawString("CN", font, textBrush, rect, sf);
                }
            }
        }
        return bmp;
    }

    static byte[] ToDIB(Bitmap bmp)
    {
        int w = bmp.Width, h = bmp.Height;
        int maskRow = ((w + 31) / 32) * 4;
        int maskSize = maskRow * h;
        using (MemoryStream ms = new MemoryStream())
        using (BinaryWriter bw = new BinaryWriter(ms))
        {
            bw.Write((uint)40);                       // BITMAPINFOHEADER.biSize
            bw.Write((int)w);
            bw.Write((int)(h * 2));                   // XOR + AND mask
            bw.Write((ushort)1);                      // planes
            bw.Write((ushort)32);                     // bit count
            bw.Write((uint)0);                        // BI_RGB
            bw.Write((uint)(w * h * 4 + maskSize));
            bw.Write((int)0); bw.Write((int)0); bw.Write((int)0); bw.Write((int)0);
            for (int y = h - 1; y >= 0; y--)
                for (int x = 0; x < w; x++)
                {
                    Color c = bmp.GetPixel(x, y);
                    bw.Write(c.B); bw.Write(c.G); bw.Write(c.R); bw.Write(c.A);
                }
            bw.Write(new byte[maskSize]);             // AND mask 全 0，alpha 由 XOR 决定
            return ms.ToArray();
        }
    }

    public static void Generate(string iconPath, string previewPath)
    {
        int[] sizes = { 16, 20, 24, 32, 40, 48, 64, 128, 256 };
        List<byte[]> frames = new List<byte[]>();
        foreach (int s in sizes)
        {
            using (Bitmap bmp = RenderFull(s))
                frames.Add(ToDIB(bmp));
        }

        using (MemoryStream ms = new MemoryStream())
        using (BinaryWriter bw = new BinaryWriter(ms))
        {
            bw.Write((ushort)0);                      // reserved
            bw.Write((ushort)1);                      // type: icon
            bw.Write((ushort)sizes.Length);
            int offset = 6 + 16 * sizes.Length;
            for (int i = 0; i < sizes.Length; i++)
            {
                int s = sizes[i];
                bw.Write((byte)(s == 256 ? 0 : s));   // 256 用 0 表示
                bw.Write((byte)(s == 256 ? 0 : s));
                bw.Write((byte)0);
                bw.Write((byte)0);
                bw.Write((ushort)1);
                bw.Write((ushort)32);
                bw.Write((uint)frames[i].Length);
                bw.Write((uint)offset);
                offset += frames[i].Length;
            }
            foreach (byte[] f in frames) bw.Write(f);
            File.WriteAllBytes(iconPath, ms.ToArray());
        }

        using (Bitmap preview = RenderFull(256))
            preview.Save(previewPath, System.Drawing.Imaging.ImageFormat.Png);
    }
}
'@

[CnIconGenerator]::Generate($Output, $Preview)
Write-Host "图标已生成: $Output"
Write-Host "预览已生成: $Preview"
