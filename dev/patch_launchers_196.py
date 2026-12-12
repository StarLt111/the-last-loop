"""Launchers that actually start what they say they start, and colour that works in cmd.

* the text launcher switches the console into ANSI mode (VT) before the game starts,
  which is what makes colour(on) visible in a plain cmd.exe window;
* the web launcher starts the HTTP server directly (the old one ran the text loop
  first, so the server never came up and no page ever opened);
* both keep their console and wait for a key press.
"""
import io
import re

P = 'dev/build_portable.py'
s = io.open(P, encoding='utf-8').read()

old_launcher = s[s.index("LAUNCHER = '''"):s.index("# The helper that opens the page")]
new_launcher = '''LAUNCHER = \'\'\'@echo off\\r
setlocal\\r
set "HERE=%~dp0"\\r
set "LASTLOOP_SWIPL=%HERE%swipl\\\\bin\\\\swipl.exe"\\r
set "LASTLOOP_PYTHON=%HERE%python\\\\python.exe"\\r
set "LASTLOOP_BUILD=%TEMP%\\\\lastloop-build"\\r
cd /d "%HERE%game"\\r
if not exist "%LASTLOOP_SWIPL%" (\\r
  echo SWI-Prolog was not bundled; re-unzip the whole folder.\\r
  pause\\r
  exit /b 1\\r
)\\r
{pre}"%LASTLOOP_SWIPL%" -q -f lastloop.pl -g "catch(({goal}), E, (print_message(warning, E), true)), true"\\r
if errorlevel 1 (\\r
  echo.\\r
  echo The game stopped with the error above.  Copy this window if you need help.\\r
)\\r
echo.\\r
pause\\r
endlocal\\r
\'\'\'

# A plain cmd.exe window does not parse ANSI until ENABLE_VIRTUAL_TERMINAL_PROCESSING
# is set on its screen buffer.  One small PowerShell call does that for the console
# the game is about to share; its exit code says whether the window can render colour.
VT_ON = \'\'\'# Turn on ANSI escape rendering for the console this script runs in.
# Exit 0 when the console now understands colour, 1 when it cannot.
$ErrorActionPreference = 'Stop'
$sig = @"
using System;
using System.Runtime.InteropServices;
public class VtMode {
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr GetStdHandle(int n);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GetConsoleMode(IntPtr h, out uint m);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetConsoleMode(IntPtr h, uint m);
}
"@
try {
  Add-Type -TypeDefinition $sig -ErrorAction Stop
  $h = [VtMode]::GetStdHandle(-11)
  $m = [uint32]0
  if (-not [VtMode]::GetConsoleMode($h, [ref]$m)) { exit 1 }
  if (-not [VtMode]::SetConsoleMode($h, $m -bor 0x4)) { exit 1 }
  exit 0
} catch { exit 1 }
\'\'\'

TEXT_PRE = \'\'\'rem Colour needs a console that parses ANSI: switch it on first.\\r
powershell -NoProfile -ExecutionPolicy Bypass -File "%HERE%vt-on.ps1" >nul 2>&1\\r
if errorlevel 1 (set "LASTLOOP_COLOR=0") else (set "LASTLOOP_COLOR=1" & set "LASTLOOP_VT=1")\\r
\'\'\'

WEB_PRE = \'\'\'set "LASTLOOP_NO_BROWSER=1"\\r
echo Starting the browser interface.  This window is the server; leave it open.\\r
if exist "%LASTLOOP_BUILD%\\\\port.txt" del "%LASTLOOP_BUILD%\\\\port.txt"\\r
start "" /min "%HERE%open-page.cmd"\\r
\'\'\'

'''
s = s.replace(old_launcher, new_launcher, 1)

old_write = s[s.index('def write_launchers(root):'):s.index('def zip_dir(')]
new_write = '''def write_launchers(root):
    text = LAUNCHER.replace('{pre}', TEXT_PRE).replace(
        '{goal}', 'start')
    web = LAUNCHER.replace('{pre}', WEB_PRE).replace(
        '{goal}', "start_web_ui(8080), (writeln('  Press Enter to stop the server.'), "
                  "read_line_to_string(user_input, _))")
    with open(os.path.join(root, 'Start-TheLastLoop.cmd'), 'w', newline='', encoding='ascii') as fh:
        fh.write(text)
    with open(os.path.join(root, 'Start-TheLastLoop-Web.cmd'), 'w', newline='', encoding='ascii') as fh:
        fh.write(web)
    with open(os.path.join(root, 'TheLastLoop.cmd'), 'w', newline='', encoding='ascii') as fh:
        fh.write(text)
    with open(os.path.join(root, 'TheLastLoop-Web.cmd'), 'w', newline='', encoding='ascii') as fh:
        fh.write(web)
    with open(os.path.join(root, 'open-page.cmd'), 'w', newline='', encoding='ascii') as fh:
        fh.write(OPEN_PAGE)
    with open(os.path.join(root, 'vt-on.ps1'), 'w', newline='', encoding='ascii') as fh:
        fh.write(VT_ON)
    with open(os.path.join(root, 'README-运行.txt'), 'w', newline='\\r\\n', encoding='utf-8-sig') as fh:
        fh.write(README)


'''
s = s.replace(old_write, new_write, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('build_portable patched')
