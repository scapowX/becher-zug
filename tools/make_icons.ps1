# Generates the app icons (glass of water + little train) with System.Drawing.
# Usage: powershell -ExecutionPolicy Bypass -File tools\make_icons.ps1
Add-Type -AssemblyName System.Drawing
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$out = Join-Path $root 'icons'
New-Item -ItemType Directory -Force $out | Out-Null

function Make-Icon([int]$size, [string]$file) {
  $bmp = New-Object System.Drawing.Bitmap $size, $size
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = 'AntiAlias'
  $s = $size / 512.0
  # sky background (full square so it works as maskable icon)
  $rect = New-Object System.Drawing.Rectangle 0, 0, $size, $size
  $bg = New-Object System.Drawing.Drawing2D.LinearGradientBrush $rect, ([System.Drawing.Color]::FromArgb(255, 79, 179, 255)), ([System.Drawing.Color]::FromArgb(255, 200, 236, 255)), 90
  $g.FillRectangle($bg, $rect)
  # grass
  $g.FillEllipse((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 124, 207, 93))), [float](40*$s), [float](360*$s), [float](432*$s), [float](110*$s))
  # glass (trapezoid)
  $glass = @(
    (New-Object System.Drawing.PointF ([float](170*$s)), ([float](110*$s))),
    (New-Object System.Drawing.PointF ([float](342*$s)), ([float](110*$s))),
    (New-Object System.Drawing.PointF ([float](318*$s)), ([float](400*$s))),
    (New-Object System.Drawing.PointF ([float](194*$s)), ([float](400*$s))))
  $g.FillPolygon((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(150, 255, 255, 255))), $glass)
  # water
  $water = @(
    (New-Object System.Drawing.PointF ([float](181*$s)), ([float](175*$s))),
    (New-Object System.Drawing.PointF ([float](331*$s)), ([float](175*$s))),
    (New-Object System.Drawing.PointF ([float](313*$s)), ([float](390*$s))),
    (New-Object System.Drawing.PointF ([float](199*$s)), ([float](390*$s))))
  $g.FillPolygon((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 47, 143, 232))), $water)
  $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::White), ([float](10*$s))
  $g.DrawPolygon($pen, $glass)
  # shine
  $g.FillRectangle((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(160, 255, 255, 255))), [float](205*$s), [float](195*$s), [float](14*$s), [float](150*$s))
  # little train in front
  $red = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 232, 69, 60))
  $blue = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 27, 95, 168))
  $yellow = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 210, 63))
  $dark = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 34, 40, 49))
  $g.FillRectangle($red, [float](70*$s), [float](355*$s), [float](130*$s), [float](55*$s))     # boiler
  $g.FillRectangle($blue, [float](70*$s), [float](315*$s), [float](55*$s), [float](95*$s))     # cab
  $g.FillRectangle($yellow, [float](62*$s), [float](305*$s), [float](71*$s), [float](14*$s))   # roof
  $g.FillRectangle($dark, [float](165*$s), [float](322*$s), [float](20*$s), [float](35*$s))    # chimney
  $g.FillRectangle($yellow, [float](330*$s), [float](360*$s), [float](110*$s), [float](50*$s))  # wagon
  foreach ($x in 85, 140, 185, 350, 420) { $g.FillEllipse($dark, [float](($x-20)*$s), [float](395*$s), [float](40*$s), [float](40*$s)) }
  $bmp.Save((Join-Path $out $file), [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
}
Make-Icon 512 'icon-512.png'
Make-Icon 192 'icon-192.png'
Make-Icon 180 'apple-touch-icon.png'
Write-Output 'icons written'
