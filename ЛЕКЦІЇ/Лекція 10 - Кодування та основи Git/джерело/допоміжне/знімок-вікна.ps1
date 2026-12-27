# Знімок вікна консолі: файл .cmd, вихідний .png, початок заголовка вікна
param($dir,$out,$title)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h,uint m,IntPtr a,IntPtr b); [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string c,string t); [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f); [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r); [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); public struct R { public int L,T,Rr,B; } }
"@
[W]::SetProcessDPIAware() | Out-Null
if (-not (Get-Process | ? { $_.MainWindowTitle -like "$title*" })) { Start-Process conhost.exe -ArgumentList "cmd.exe /c `"$dir`""; Start-Sleep 4 }
$h = (Get-Process | ? { $_.MainWindowTitle -like "$title*" } | Select -First 1).MainWindowHandle
if (-not $h) { 'no window'; exit 1 }
$r = New-Object W+R; [W]::GetWindowRect($h,[ref]$r) | Out-Null
$b = New-Object Drawing.Bitmap ($r.Rr-$r.L),($r.B-$r.T); $g=[Drawing.Graphics]::FromImage($b); $dc=$g.GetHdc(); [W]::PrintWindow($h,$dc,2) | Out-Null; $g.ReleaseHdc($dc); $b.Save($out); "$($b.Width)x$($b.Height)"; [W]::PostMessage($h,0x10,[IntPtr]::Zero,[IntPtr]::Zero) | Out-Null
