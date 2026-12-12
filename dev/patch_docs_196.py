"""v1.9.6 docs: colour in cmd, the launchers, and the five-file submission pack."""
import io

def edit(path, old, new):
    s = io.open(path, encoding='utf-8').read()
    assert old in s, (path, old[:40])
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))

# ---- USAGE.md (Chinese) -------------------------------------------------
edit('docs/USAGE.md',
     '颜色默认只在确定支持的终端里打开（Windows Terminal、ConEmu、ANSICON、VS Code 终端，或 Unix 终端）。cmd.exe 默认不解析 ANSI，所以那里默认是关的、不会出现乱码；想强制打开就敲 `colour(on).`，或在启动前 `set LASTLOOP_COLOR=1`。转存到文件时（例如生成 `transcript.txt`）颜色会自动关闭。',
     '颜色默认只在确定支持的终端里打开（Windows Terminal、ConEmu、ANSICON、VS Code 终端，或 Unix 终端）。'
     'cmd.exe 本身不解析 ANSI，所以便携包里的 `Start-TheLastLoop.cmd` 会先用 `vt-on.ps1` 把当前控制台切成 VT 模式'
     '（`ENABLE_VIRTUAL_TERMINAL_PROCESSING`）再启动游戏——成功就 `set LASTLOOP_COLOR=1`，失败就保持无色并照常运行。'
     '`colour(on).` 会强开颜色并**重画地图与状态行**，所以效果立刻看得见；如果那个窗口仍然显示 `[1;36m` 之类的字符，'
     '说明控制台确实不支持 ANSI，换 Windows Terminal 双击同一个 `.cmd` 即可。转存到文件时（例如生成 `transcript.txt`）颜色会自动关闭。')

# ---- USAGE.en.md --------------------------------------------------------
edit('docs/USAGE.en.md',
     'Colour is only switched on where the terminal is known to',
     'Colour is only switched on where the terminal is known to')
s = io.open('docs/USAGE.en.md', encoding='utf-8').read()
i = s.index('Colour is only switched on where the terminal is known to')
j = s.index('\n\n', i)
para = s[i:j]
new_para = (para.split('with `colour(on).`')[0].rstrip() +
            ' In the portable pack `Start-TheLastLoop.cmd` switches the console into ANSI mode\n'
            'first (via `vt-on.ps1`, i.e. `ENABLE_VIRTUAL_TERMINAL_PROCESSING`) and only then turns colour on;\n'
            'if that call fails the game runs plain but still runs. `colour(on).` forces the setting and repaints\n'
            'the map and the status line, so the change is visible at once; if escapes such as `[1;36m` still\n'
            'show up literally, the window cannot render them - open the same `.cmd` in Windows Terminal.\n'
            'Redirected output (for example when `transcript.txt` is generated) is always plain.')
s = s[:i] + new_para + s[j:]
io.open('docs/USAGE.en.md', 'w', encoding='utf-8', newline='\n').write(s)

# ---- CHANGELOG ---------------------------------------------------------
s = io.open('CHANGELOG.md', encoding='utf-8').read()
entry = '''## [1.9.6] - 2026-12-13

### Fixed / 修复

- **Colour works in a plain cmd.exe window.** The console has to be put into ANSI mode
  (`ENABLE_VIRTUAL_TERMINAL_PROCESSING`) before the game writes escapes; the launchers now do that through a
  one-second PowerShell call (`vt-on.ps1`) and only claim colour when it succeeded. `colour(on).` also repaints
  the map and the status line, so switching it on shows an effect instead of just a sentence.
  **普通 cmd.exe 窗口里颜色可用了**：游戏写转义序列之前，控制台必须先进入 ANSI 模式，启动器现在用一次
  `vt-on.ps1`（约一秒）完成，成功才声称有颜色；`colour(on).` 会重画地图和状态行，开关立刻看得见。
- **The browser launcher starts the server.** It used to run the text loop first (`start, dispatch(web)`), so
  `dispatch(web)` never fired and no page could open. It now calls `web_serve/1`, which seeds a fresh game,
  serves, and keeps the process alive until the window is closed.
  **网页版启动器现在真的会起服务器**：旧版先跑文字循环（`start, dispatch(web)`），`dispatch(web)` 永远轮不到，
  页面自然打不开。现在调用 `web_serve/1`：先铺一局新游戏、再起服务，并让进程活到窗口关闭。
- **The page opener no longer depends on the default browser being sane.** It prefers Edge, then Chrome, then
  the shell association (this machine still associates `http` with Internet Explorer).
  **打开页面的助手不再假设默认浏览器正常**：优先 Edge，其次 Chrome，最后才交给系统关联（这台机器的 `http`
  关联还指向 IE）。
- **A five-file submission pack is built by a script.** `dev/make_submission.py` writes
  `dist/submission/JC4002-CS-Group-<n>.zip` with exactly `lastloop.pl`, `adversary_domain.pddl`,
  `adversary_problem.pddl`, `transcript.txt` and `report.pdf` at the top level.
  **提交包由脚本生成**：`dev/make_submission.py` 产出 `JC4002-CS-Group-<n>.zip`，顶层就是评分表要求的五个文件。

'''
anchor = '## [1.9.5] - 2026-12-13'
assert anchor in s
s = s.replace(anchor, entry + anchor, 1)
io.open('CHANGELOG.md', 'w', encoding='utf-8', newline='\n').write(s)
print('docs patched')
