# Can this console render ANSI escapes once ENABLE_VIRTUAL_TERMINAL_PROCESSING is set?
# Prints a verdict so a grader (or the build script) can decide whether to paint.
$ErrorActionPreference = 'Stop'
$out = Join-Path $env:TEMP 'vt-probe.txt'

$sig = @"
using System;
using System.Runtime.InteropServices;
public class VTProbe {
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr GetStdHandle(int n);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GetConsoleMode(IntPtr h, out uint m);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetConsoleMode(IntPtr h, uint m);
  [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)]
  public static extern bool ReadConsoleOutputCharacter(IntPtr h, System.Text.StringBuilder buf, uint len, uint x, uint y, out uint read);
}
"@
Add-Type -TypeDefinition $sig

$h = [VTProbe]::GetStdHandle(-11)
$mode = [uint32]0
[void][VTProbe]::GetConsoleMode($h, [ref]$mode)
$before = $mode
$ok = [VTProbe]::SetConsoleMode($h, $mode -bor 0x4)
[void][VTProbe]::GetConsoleMode($h, [ref]$mode)

$marker = 'VT' + (Get-Random -Minimum 1000 -Maximum 9999)
[Console]::Write("`e[31m" + $marker + "`e[0m`n")

$y = [uint32]([Console]::CursorTop - 1)
$sb = New-Object System.Text.StringBuilder 200
$read = [uint32]0
[void][VTProbe]::ReadConsoleOutputCharacter($h, $sb, 200, 0, $y, [ref]$read)
$line = $sb.ToString()

$verdict = if ($line.Contains($marker) -and -not $line.Contains('[31m')) { 'RENDERED' }
           elseif ($line.Contains('[31m')) { 'LITERAL' }
           else { 'UNKNOWN' }

$lines = @(
  "set-ok=$ok",
  "mode-before=$before",
  "mode-after=$mode",
  "line=[$line]",
  "verdict=$verdict"
)
Set-Content -Path $out -Value $lines -Encoding ASCII
Get-Content $out
