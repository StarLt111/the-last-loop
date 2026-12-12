"""Build the portable Windows demo pack.

    python dev/build_portable.py --swipl "D:/swipl" --python "D:/conda_envs/py312" --out dist

The pack carries everything a machine without SWI-Prolog and without Python needs:

    TheLastLoop-Portable/
        TheLastLoop.cmd          text game
        TheLastLoop-Web.cmd      text game plus the browser page
        README-运行.txt
        swipl/                   the SWI installation, copied whole
        python/                  python.exe, its DLLs, the stdlib and pyperplan
        game/                    lastloop.pl, the PDDL files, webui.*, report, transcript

Both launchers pin LASTLOOP_SWIPL, LASTLOOP_PYTHON and LASTLOOP_BUILD, so the pack never
depends on the machine it is unpacked on.  Nothing is downloaded while building either:
the Python side is assembled from an existing installation, keeping only the standard
library and the pure-Python pyperplan package.
"""
import argparse
import os
import shutil
import zipfile

GAME_FILES = [
    'lastloop.pl', 'adversary_domain.pddl', 'adversary_problem.pddl',
    'webui.pl', 'webui.css', 'webui.js', 'report.pdf', 'transcript.txt',
]

# the stdlib directories that only matter to a full Python install
SKIP_LIB = {'site-packages', '__pycache__', 'idlelib', 'ensurepip', 'lib2to3',
            'pydoc_data', 'test', 'tkinter', 'turtledemo'}

LAUNCHER = '''@echo off\r
setlocal\r
set "HERE=%~dp0"\r
set "LASTLOOP_SWIPL=%HERE%swipl\\bin\\swipl.exe"\r
set "LASTLOOP_PYTHON=%HERE%python\\python.exe"\r
set "LASTLOOP_BUILD=%TEMP%\\lastloop-build"\r
cd /d "%HERE%game"\r
if not exist "%LASTLOOP_SWIPL%" (\r
  echo SWI-Prolog was not bundled; re-unzip the whole folder.\r
  pause\r
  exit /b 1\r
)\r
{pre}"%LASTLOOP_SWIPL%" -q -f lastloop.pl -g "catch(({goal}), E, (print_message(warning, E), true)), true"\r
if errorlevel 1 (\r
  echo.\r
  echo The game stopped with the error above.  Copy this window if you need help.\r
)\r
echo.\r
pause\r
endlocal\r
'''

# A plain cmd.exe window does not parse ANSI until ENABLE_VIRTUAL_TERMINAL_PROCESSING
# is set on its screen buffer.  One small PowerShell call does that for the console
# the game is about to share; its exit code says whether the window can render colour.
VT_ON = '''# Turn on ANSI escape rendering for the console this script runs in.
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
'''

TEXT_PRE = '''rem Colour needs a console that parses ANSI: switch it on first.\r
powershell -NoProfile -ExecutionPolicy Bypass -File "%HERE%vt-on.ps1" >nul 2>&1\r
set "VT=%ERRORLEVEL%"\r
set "LASTLOOP_COLOR=0"\r
if "%VT%"=="0" set "LASTLOOP_COLOR=1"\r
if "%VT%"=="0" set "LASTLOOP_VT=1"\r
'''

WEB_PRE = '''set "LASTLOOP_NO_BROWSER=1"\r
echo Starting the browser interface.  This window is the server; leave it open.\r
if exist "%LASTLOOP_BUILD%\\port.txt" del "%LASTLOOP_BUILD%\\port.txt"\r
start "" /min "%HERE%open-page.cmd"\r
'''

# The helper that opens the page runs in its own minimised window: it never
# touches the console the game owns (a hidden PowerShell child used to take the
# whole console down with it, which looked like the game crashing on start).
# It waits for the port the server actually took, then polls until the page
# answers, so the browser never lands on "cannot reach this site".
OPEN_PAGE = '''@echo off\r
setlocal\r
set "PORTFILE=%LASTLOOP_BUILD%\\port.txt"\r
set /a TRIES=0\r
:waitport\r
if exist "%PORTFILE%" goto readport\r
set /a TRIES+=1\r
if %TRIES% GEQ 60 goto fail\r
ping -n 2 127.0.0.1 >nul\r
goto waitport\r
:readport\r
set "PORT="\r
set /p PORT=<"%PORTFILE%"\r
if "%PORT%"=="" goto fail\r
set /a TRIES=0\r
:waitpage\r
curl -s -m 1 -o nul "http://127.0.0.1:%PORT%/"\r
if not errorlevel 1 goto open\r
set /a TRIES+=1\r
if %TRIES% GEQ 40 goto fail\r
ping -n 2 127.0.0.1 >nul\r
goto waitpage\r
:open\r
if defined LASTLOOP_NO_BROWSER goto show\r
set "URL=http://127.0.0.1:%PORT%/"\r
set "BROWSER="\r
if exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" set "BROWSER=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"\r
if exist "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" set "BROWSER=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"\r
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "BROWSER=%ProgramFiles%\Google\Chrome\Application\chrome.exe"\r
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "BROWSER=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"\r
if not defined BROWSER goto default\r
start "" "%BROWSER%" --new-window "%URL%"\r
exit /b 0\r
:default\r
start "" "%URL%"\r
exit /b 0\r
:show\r
echo http://127.0.0.1:%PORT%/\r
exit /b 0\r
:fail\r
exit /b 1\r
'''

README = """The Last Loop - portable Windows demo / 末班环线 便携演示包

不需要安装任何东西：SWI-Prolog 与 Python（含 pyperplan）都在这个文件夹里。

1. 双击 Start-TheLastLoop.cmd     文字版（彩色），按提示输入命令（drive(l3). look. quit.）
   （TheLastLoop.cmd 是同一个文件，名字不同而已）
2. 双击 Start-TheLastLoop-Web.cmd 网页版：窗口是服务器，浏览器会自动打开页面
   （地址一般是 http://127.0.0.1:8080/；8080 被占用会自动换到 8081 等，窗口里会打印实际地址；
    如果浏览器没弹出来，把窗口里那行 http://... 复制到浏览器地址栏即可）
3. 想先看规则：game\\report.pdf（英文报告），game\\transcript.txt（一次通关记录）

颜色：启动器会先把控制台切成 ANSI 模式再进游戏，所以文字版默认是彩色的。
      如果地图显示成 [1;36m 这类字符，说明这个窗口不支持 ANSI，改用 Windows Terminal 双击同一个 .cmd。
      游戏里 colour(off). 关色，colour(on). 开色并立即重画地图。

演示用的固定剧本（输入后自动播放，不需要你操作）：
   start(win).      必赢：9 回合通关，201 分
   start(recover).  被抓一次仍然通关，163 分
   start(lose).     必输：保险丝被抢走，25 分
   start(deadline). 必输：耗尽 24 回合，5 分

按难度开新局：easy.  normal.  hard.   换随机种子演示同一局：seed(9). 然后 start.
其它命令：map. status. inventory. history. help. colour(off). demo(win). demo(lose).

如果包被放进了带中文/空格的目录、而界面里的路径显示乱码，不影响游戏本身。
"""


def copy_tree(src, dst, skip=()):
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        if name in skip:
            continue
        s, d = os.path.join(src, name), os.path.join(dst, name)
        if os.path.isdir(s):
            copy_tree(s, d)
        else:
            shutil.copy2(s, d)


def build_python(env_dir, out):
    """python.exe, the DLLs it loads, the stdlib and pyperplan - nothing else."""
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(env_dir):
        if name.endswith('.dll') or name in ('python.exe', 'python3.dll'):
            shutil.copy2(os.path.join(env_dir, name), os.path.join(out, name))
    copy_tree(os.path.join(env_dir, 'DLLs'), os.path.join(out, 'DLLs'))
    lib = os.path.join(out, 'Lib')
    copy_tree(os.path.join(env_dir, 'Lib'), lib, skip=SKIP_LIB)
    site = os.path.join(lib, 'site-packages')
    os.makedirs(site, exist_ok=True)
    src_site = os.path.join(env_dir, 'Lib', 'site-packages')
    for name in os.listdir(src_site):
        if name.startswith('pyperplan'):
            src, dst = os.path.join(src_site, name), os.path.join(site, name)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)


def write_launchers(root):
    text = LAUNCHER.replace('{pre}', TEXT_PRE).replace(
        '{goal}', 'start')
    web = LAUNCHER.replace('{pre}', WEB_PRE).replace(
        '{goal}', 'web_serve(8080)')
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
    with open(os.path.join(root, 'README-运行.txt'), 'w', newline='\r\n', encoding='utf-8-sig') as fh:
        fh.write(README)


def zip_dir(root, path):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for dirpath, _, files in os.walk(root):
            for name in files:
                full = os.path.join(dirpath, name)
                z.write(full, os.path.relpath(full, os.path.dirname(root)).replace('\\', '/'))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--swipl', required=True, help='an SWI installation directory (holds bin/swipl.exe)')
    ap.add_argument('--python', required=True, help='a Python installation or conda env (holds python.exe)')
    ap.add_argument('--out', default='dist', help='where to write the folder and the zip')
    ap.add_argument('--name', default='TheLastLoop-Portable')
    args = ap.parse_args()

    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    root = os.path.join(here, args.out, args.name)
    if os.path.isdir(root):
        shutil.rmtree(root)
    os.makedirs(root)

    print('swipl   ', args.swipl)
    copy_tree(args.swipl, os.path.join(root, 'swipl'))
    print('python  ', args.python)
    build_python(args.python, os.path.join(root, 'python'))
    print('game    ', here)
    game = os.path.join(root, 'game')
    os.makedirs(game)
    for name in GAME_FILES:
        shutil.copy2(os.path.join(here, name), os.path.join(game, name))
    write_launchers(root)

    tag = os.environ.get('LASTLOOP_TAG', 'v1.9.5')
    out = os.path.join(here, args.out, '%s-win64-%s.zip' % (args.name, tag))
    if os.path.exists(out):
        os.remove(out)
    zip_dir(root, out)
    total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(root) for f in fs)
    print('wrote   %s (%.0f MB unpacked, %.0f MB zipped)' % (out, total / 1048576,
                                                            os.path.getsize(out) / 1048576))


if __name__ == '__main__':
    main()
