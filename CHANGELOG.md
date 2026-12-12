# Changelog / 更新日志

All notable changes to this project. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versioning follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

本文件记录所有重要改动，格式遵循 Keep a Changelog，版本号遵循语义化版本。

**语言 / Language:** English first, then 中文 in each release.

---

## [1.9.6] - 2026-12-13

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

## [1.9.5] - 2026-12-13

### Fixed / 修复

- **The browser page opens on its own, and the console stays put.** The launchers no longer hand
  the URL to a hidden PowerShell that closed the console underneath the game; a small helper
  window polls until the port answers, then opens the page with `start`, and the launcher window
  keeps its output and waits for a key press. `web.` prints `http://127.0.0.1:<port>/` and the
  port it actually got is written to `$LASTLOOP_BUILD/port.txt` so the helper cannot knock on the
  wrong door.
  **浏览器页面自行打开，控制台不再消失**：启动器不再把 URL 交给隐藏的 PowerShell（那会关掉
  游戏自己的控制台）；新加一个最小化小窗口轮询端口，端口应答后再用 `start` 打开页面，启动器
  窗口保留输出并等待按键。`web.` 会打印实际地址，实际端口写入 `port.txt`。
- **`start(Tag)` behaves the same from the prompt and on the command line.** `restart_into/1`
  skipped the goal-term build that a patrolling Warden uses to draw a random link, so
  `start(recover).` replayed a slightly different game than `swipl ... -g "start(recover)"` with the
  same seed (167 instead of the documented 163). The two paths are now bit-for-bit identical.
  **在提示符里敲 `start(Tag)` 与命令行 `-g` 启动现在是同一局**：`restart_into/1` 原先漏掉了
  "构建目标"那一步（巡逻目标会抽一条随机轨道），同一种子会玩出 167 分而不是文档里的 163 分。
- **The demo pack was rebuilt.** `TheLastLoop-Portable-win64-v1.9.5.zip` carries this version and is
  attached to the v1.9.5 release; `start(recover).` in the pack now scores 163 like the transcript.
  **演示包已重建**：`TheLastLoop-Portable-win64-v1.9.5.zip` 已附在 v1.9.5 release 上。

## [1.9.4] - 2026-12-13

### Fixed

- The launchers no longer vanish when the game stops early. The goal handed to SWI-Prolog is
  wrapped so that a failure is printed instead of ending the process with status 1, and the window
  always waits for a key press before it closes - a failed start is now readable instead of a flash.
- A failed browser interface says why: `web.` distinguishes a missing `webui.pl` from a module that
  loaded badly, and prints the error for every port it tried.

## [1.9.3] - 2026-12-13

### Fixed

- The browser page opens on a machine where the old launcher did not. The server now binds the
  loopback address only (no Windows firewall prompt), `serve/1` waits until the port actually
  answers before it returns, and the portable launcher polls the page with PowerShell before it
  starts the browser - so the tab no longer lands on "this site cannot be reached" while the
  planner is still warming up.
- A busy port is survived instead of fatal: the interface walks up to ten ports and reports the
  one it took, so `web.` on a machine already running something on 8080 still opens.

### Changed

- `LASTLOOP_NO_BROWSER=1` stops the server from opening a browser window of its own.

## [1.9.2] - 2026-12-09

### Fixed

- `web.` actually starts the server now: the port check was written as a separate clause and
  swallowed the call. The page's hint paragraph was a malformed HTML term, `/api/new` returned
  the atom `snapshot` instead of the state, and the interface hard-coded a 24-turn run and kept
  taking input after the game ended.
  `web.` 现在真的能启动：端口检查写成了独立子句把调用吞掉；页面的提示段落是残缺的 HTML 项；
  `/api/new` 返回的是原子 `snapshot`；界面把 24 回合写死，且游戏结束后输入框仍然可用。

## [1.9.1] - 2026-12-09

### Fixed

- When no planner can be found the game now prints the interpreters it actually tried, e.g.
  `Tried: python, py.`, instead of only telling the player to set `LASTLOOP_PYTHON`.
  找不到规划器时，游戏会打印真正试过的解释器（如 `Tried: python, py.`），
  而不是只提示设置 `LASTLOOP_PYTHON`。

## [Unreleased]

### Added

- A portable Windows demo pack (`TheLastLoop-Portable-win64-v1.9.2.zip`, attached to the
  v1.9.2 release): bundled SWI-Prolog, a bundled Python 3.12 with pyperplan, the game, the
  browser page and the report, plus two `.cmd` launchers. Nothing has to be installed and
  nothing is downloaded at run time.
  便携演示包（附在 v1.9.2 release 上）：自带 SWI-Prolog、带 pyperplan 的 Python 3.12、
  游戏、浏览器页面和报告，外加两个 `.cmd` 启动脚本；不需要安装任何东西，运行时不联网。


### Fixed

- `run.cmd` / `run.sh` no longer assume `swipl` is on `PATH`: both look for the interpreter in
  `swipl\`, `vendor\swipl\` (next to the game or one level up) and the default install
  directories, accept `LASTLOOP_SWIPL` to force one, and the Windows launcher now prints a
  readable message and waits for a key instead of closing the window when nothing is found.
  A machine without SWI-Prolog installed is the most common reason the game "does not start".

### 中文

- `run.cmd` / `run.sh` 不再假定 `swipl` 在 `PATH` 上：两个脚本会依次在 `swipl\`、
  `vendor\swipl\`（游戏目录或上一级）和默认安装目录里找解释器，也接受 `LASTLOOP_SWIPL`
  强制指定；Windows 启动器在找不到解释器时打印说明并停住等按键，不再一闪而过。
  **本机没装 SWI-Prolog 是"游戏跑不起来"最常见的原因**。
- 新增 `docs/USAGE*.md` §3.1「起不来的时候先看这三行」故障对照表，以及 `dev/try_run.bat`
  启动器自检脚本。

### Added

- `docs/OPERATIONS.md` and `docs/OPERATIONS.en.md`: a command-by-command manual - syntax, cost,
  success text and every refusal message, plus the turn pipeline, the random-event table and
  four copy-and-paste demonstration scripts.

### 中文

- 新增 `docs/OPERATIONS.md` 与 `docs/OPERATIONS.en.md`：逐条操作手册 —— 每条命令的语法、代价、
  成功输出与全部拒绝原句，附回合流程、随机事件表与四段可直接照抄的演示脚本。
- 新增 `docs/PRESENTATION.md` 与 `docs/PRESENTATION.en.md`：10 分钟答辩预案 —— 时间轴、
  逐字稿、上场检查表、25 个预演问题与翻车预案。
- 新增 `docs/viva.html`：手机优先的中英对照答辩页（三种显示模式、25 个可折叠问答、单文件可离线），
  并启用 GitHub Pages（`main` / `docs`）：<https://starlt111.github.io/the-last-loop/viva.html>。
- 修正 `docs/ASSESSMENT*.md` 与 `docs/PROJECT.en.md` 的动作计数：按当前 623 行 transcript
  重算（`[plan]` 行 `cruise` 38 / `cut-off` 13 / `seize` 6 / `pounce` 2 / `extract` 2，
  实际执行焊轨 2 / 抓人 1 / 抢走 2 / 带离 1）。

## [1.9.0] - 2026-12-09

### Added
- an optional browser front end: `web.` starts a page served by SWI's own
  `library(http/http_server)`, backed by `/api/state`, `/api/cmd` and `/api/new`; every
  command it runs goes through the same `dispatch/1` as the terminal, so the messages match
  (`webui.pl`, `webui.css`, `webui.js`; not part of the submission zip).

### Fixed
- starting without `LASTLOOP_PYTHON` now finds the interpreter (`py -3`, `python`,
  `python3`), checks once that `pyperplan` imports, caches the answer and reports it on the
  first line of the run and of `status.`. When nothing usable is found the message names the
  interpreters that were tried and why each one failed, instead of the game appearing broken.

## [1.8.0] — 2026-12-07

Testing stage (C1-C5): every delivery check runs from one script, and the two defects it found
are fixed.

### Added

- `dev/c_stage.sh` - 48 assertions covering smoke S1-S5, seven seeds, the four fixed
  demonstrations, a cold-room copy, the report and the submission zip. Non-zero exit on failure.
- `docs/TESTLOG.md` - what was run, what passed, and the two defects found.

### Fixed

- The status line printed the power cap as the load capacity (`load 1/28 kg`): the sixth
  `~w` took `power_cap/1` instead of `capacity/1`. It now reads `load 1/4 kg`; every capture in
  the report and in `transcript.txt` was regenerated.
- `LASTLOOP_BUILD` given a POSIX path on Windows silently falls back to `<game>/build`. That is
  the intended behaviour, but the test now passes `cygpath -w` and `docs/USAGE.md` says which
  form the variable wants.

### Changed

- `transcript.txt` (623 lines) and Figure 2 regenerate with the corrected status line; scores are
  unchanged (201 / 163 / 25).
- Report: 2987 words, six pages, Figure 2 at 10 cm so the word-count line stays on page six.

### 中文

- 新增 `dev/c_stage.sh`（48 项断言：冒烟 S1–S5、7 个种子、四套演示、冷机副本、报告、ZIP），
  以及 `docs/TESTLOG.md` 记录本轮验证。
- 修复状态行把"电量上限"当成"负重上限"（`load 1/28 kg` → `load 1/4 kg`），并重新生成
  `transcript.txt` 与报告 Figure 2；分数不变（201 / 163 / 25）。
- `LASTLOOP_BUILD` 在 Windows 上收到 POSIX 路径会静默回退，脚本改用 `cygpath -w`，文档写明
  该变量要 Windows 原生路径。
- 报告 2987 词、6 页，Figure 2 缩到 10 cm 让词数行留在第 6 页。

## [1.7.0] — 2026-12-07

Documentation stage (B1-B7 of `docs/IMPROVEMENTS.md`): the report now carries the evidence the
marking scheme asks for, and the repository documents match the code.

### Changed

- **Report, Figure 1** is no longer a crop of the map: it is the real first screen of a run
  (command table, map, legend, status line, `look/0` output) captured from a terminal with
  colour on.
- **Report, Figure 2** (new): the closing turns of `start(lose)` - the joint plan
  `and(sealed(l4,l5),escaped(s1))` is replaced, the Warden drives on, and `extract` takes the
  fuse off the loop. This is the evidence that the fifth action is really executed.
- **Report, Section 4.1** now states the capabilities the brief asks for: PDDL 1.2 at the STRIPS
  level, `:typing` the only construct beyond plain STRIPS, no numeric fluents, conditional
  effects, durative actions or quantified preconditions.
- Word count 2987 (limit 3000); the body was trimmed by about sixty words to make room for the
  new figure reference and the capability sentence.
- `README.md` / `README.zh-CN.md`: the switcher is the comment-wrapped block
  `<!-- dsh:lang-switcher:start --> ... <!-- dsh:lang-switcher:end -->` directly under the H1, so
  `add-readme-i18n.ps1` updates it in place instead of appending a second copy; `-Check` passes
  for both files. The screenshot in both READMEs is the new colour capture.

### 中文

- 报告 **Figure 1** 换成真实终端首屏（命令表、地图、图例、状态行、`look/0` 输出，带颜色）；
  **Figure 2**（新增）是 `start(lose)` 的收尾：联合计划被换掉、Warden 继续开、`extract` 带着保险丝
  离场 —— 证明第五个动作确实被执行。
- 报告 §4.1 补上评分表要求的"能力清单"（PDDL 1.2 / 仅超出 STRIPS 的 `:typing` / 无数值流、
  条件效果、持续动作、量化前置）。
- 正文 2987 词（上限 3000），为加图表引用与能力句删了约 60 词。
- 两个 README 的语言切换器都放在 H1 正下方、用 `<!-- dsh:lang-switcher:start/end -->` 包住，
  脚本可原地更新而不会重复插入，`-Check` 双文件通过；截图换成新的彩色首屏。

## [1.6.1] — 2026-12-07

### Fixed

- **`replan/0` no longer fails silently.** When `try_goals/2` returned `none` - no planner on
  the machine, or all three goal candidates unsolvable - the inner if-then-else only handled
  `holds` and `actions/2`, so the predicate failed without printing the "the adversaries
  improvise" notice and without setting the fallback source. A guard `Outcome \== none` fixes
  both; the message now prints once per turn and the game degrades to `fallback_round/0` as
  the report describes.
- **Plans are now reproducible.** pyperplan's search order depends on Python hash
  randomisation, so the same world could yield different plans (and therefore a different
  execution order) on two runs. `planner_env/1` now pins `PYTHONHASHSEED=0`; three runs of
  the same command produce identical plans and identical output once timings are stripped.

### Changed

- `docs/ASSESSMENT.md` / `.en.md` rewritten as a line-by-line check against the brief, with
  the evidence for each question and the current score estimate.
- Report: "retracts all twenty-four predicates" corrected (27 calls, 23 predicates listed),
  and §4.1 now states the PDDL version (1.2).

### 中文

- **修复 `replan/0` 静默失败**：规划器缺失或三个候选目标全无解时，`try_goals/2` 返回 `none`，
  而 `replan/0` 的内层 if-then-else 只处理 `holds` 和 `actions/2`，于是既不打印
  "the adversaries improvise" 也不设置 `fallback` 来源。加 `Outcome \== none` 守卫后两条都成立。
- **修复计划不可复现**：pyperplan 的搜索顺序受 Python 哈希随机化影响，同一个世界两次运行可能
  给出不同计划。`planner_env/1` 现在固定 `PYTHONHASHSEED=0`，同一命令三次的计划完全一致。
- `docs/ASSESSMENT.md` / `.en.md` 改写为对评分表逐条核对（每条附证据与估分）。
- 报告："retracts all twenty-four predicates" 修正；§4.1 补上 PDDL 版本（1.2）。

## [1.6.0] — 2026-12-07

### Added

- **A temper for each car** (`temper/2`, `draw_tempers/0`): every run the Warden and the
  Scavenger draw `bold`, `patient` or `methodical`, which decides the order in which
  `goal_candidates/1` offers the planner its three goals - the joint plan first, or the
  car's own goal first, or the joint plan last. `status.` shows both tempers.
- **Idle sweeps** (`idle_round/0`, `idle_sweep/1`): a car whose plan is used up no longer
  stands still; it has a 55% chance of cruising to a neighbouring open station.
- `tests/test_lastloop.pl`: `the_temper_decides_which_goal_comes_first`.

### Changed

- The four fixed demonstrations were re-pinned after the new draws moved the random stream:
  `win` seed 1 (9 turns, 201), `lose` seed 2 (9 turns, 25), `recover` seed 4 (12 turns, 163),
  `deadline` seed 6 (24 turns, 5).
- `three_goals_are_offered` no longer assumes that the joint goal comes first.
- `transcript.txt` regenerated: every session is now a clean start, so its scores match the
  demonstrations exactly (201 / 163 / 25).

### 中文

- **每台车抽一个脾气**（`temper/2`、`draw_tempers/0`）：`bold` 先算联合计划、`patient` 先算别人
  的目标、`methodical` 先算自己的目标，决定 `goal_candidates/1` 交给规划器的三个目标的顺序；
  `status.` 里能看到两台车的脾气。
- **扫线**（`idle_round/0`、`idle_sweep/1`）：计划用尽的车不再原地不动，有 55% 概率开往相邻的
  开放站点，计划用尽的回合也有事发生。
- 四套固定演示重新定种：`win` 种子 1（9 回合 201 分）、`lose` 种子 2（9 回合 25 分）、
  `recover` 种子 4（12 回合 163 分）、`deadline` 种子 6（24 回合 5 分）。
- 重新生成 `transcript.txt`：每段都是干净启动，分数与演示完全一致（201 / 163 / 25）。

## [1.5.0] — 2026-12-07

### Added

- `LASTLOOP_BUILD`: every run-time artefact (the generated problems, the pyperplan
  `.soln` files, `planner.log`) can be redirected out of the checkout, so the game runs
  from a read-only copy of the source tree. An unusable directory is reported once and
  the game falls back to `build/` next to the game.
- `run.sh` (POSIX) and `run.cmd` (Windows): start the game with `LASTLOOP_BUILD`
  defaulting to `<temp>/lastloop-build`; extra arguments are forwarded to swipl.

### Changed

- `build_dir/1` is now the single place that decides where run-time files go, and
  `planner_log/2` uses it instead of rebuilding the path by hand.

### 中文

- 新增 `LASTLOOP_BUILD`：运行时产物（动态 problem、`.soln`、`planner.log`）可以全部挪出源码
  目录，游戏因此能从**只读**副本里运行；目录不可用时提示一次并退回游戏目录下的 `build/`。
- 新增 `run.sh`（POSIX）与 `run.cmd`（Windows）：默认把 `LASTLOOP_BUILD` 指到
  `<临时目录>/lastloop-build`，多余参数原样转给 swipl。
- `build_dir/1` 成为唯一的路径决定点，`planner_log/2` 改为复用它。

## [1.4.0] — 2026-12-07

### Added

- `tests/pddl_domain.pl`: a small s-expression reader that loads `adversary_domain.pddl` at
  test time, plus the object alphabet and a precondition evaluator.
- `tests/test_domain_sync.pl`: twelve cases that enumerate every action instance (130 per
  world) in five different worlds and assert `legal/1` is true exactly when the domain's
  precondition holds. The suite goes red if `legal/1` and the PDDL ever drift apart.
- `README.zh-CN.md`; `README.md` is now English only, with a language switcher at the top.

### Changed

- `legal/1` now checks the actor's type (`av_kind/2`): only the Warden can `cut_off` or
  `seize`, only the Scavenger can `pounce` or `extract`, matching the domain's `:types`.
- The test suite is thirty-six cases in six blocks and still finishes in under half a
  second.

### 中文

- 新增 `tests/pddl_domain.pl`（自带 s-expression 读取器，测试时直接读 `adversary_domain.pddl`）
  与 `tests/test_domain_sync.pl`（12 个用例，在五个世界里枚举每个动作的全部实例——每个世界
  130 个——断言"游戏判为合法"与"域的前置条件成立"逐条一致）。
- `legal/1` 增加类型检查 `av_kind/2`：只有 Warden 能 `cut_off`/`seize`，只有 Scavenger 能
  `pounce`/`extract`，与域的 `:types` 对齐。
- README 拆成英文 `README.md` + 中文 `README.zh-CN.md`，顶部有语言切换链接。
- 测试总数 36 例，仍在半秒内跑完。

## [1.3.0] — 2026-12-07

### Added / 新增

- `tests/test_lastloop.pl`: 24 `plunit` tests over the knowledge base and the rules
  (world, inventory, movement, endings, planner-facing predicates), plus
  `tests/run_tests.pl`, which exits non-zero when anything fails.
  / `tests/test_lastloop.pl`：24 个 `plunit` 用例，覆盖知识库与规则；`tests/run_tests.pl`
  在有失败时返回非零，可直接当打包闸门。

### Changed / 变更

- README, `docs/USAGE*.md` and this file document how to run the suite.
  / README、`docs/USAGE*.md` 与本文件补充了测试的运行方式。

## [1.2.0] — 2026-12-07

### Added

- Colour in the interface: the player, both adversaries and welded track each carry their own
  attribute, the status line goes red when either car hunts, and the ending is green or red.
  `colour(on).` / `colour(off).` and `LASTLOOP_COLOR` control it.
- `dev/render_ansi.py` renders a captured ANSI session to PNG, and `dev/vt_probe.py` proves
  what a console actually does with an escape sequence.

### Changed

- `lastloop.pl` no longer calls `ansi_format/3`: SWI only emits when it already believes the
  stream is a terminal, so the game writes the sequences itself and decides from the
  environment instead.

### Fixed

- the status line used to start with a newline inside the coloured span, which left the escape
  code at the end of the previous line.

### 中文

- 界面加颜色：玩家 / 两个对手 / 焊死轨道各有颜色，任一对手进入追击时状态行变红，结局绿色或红色；
  `colour(on).`、`colour(off).`、`LASTLOOP_COLOR` 可开关。
- `dev/render_ansi.py` 把带 ANSI 的会话渲染成 PNG；`dev/vt_probe.py` 证明控制台到底会不会解析转义序列。
- 不再用 `ansi_format/3`（它只在已经认为是终端时才输出），改由游戏自己写转义序列并按环境决定开关。
- 修掉状态行开头的换行被包进颜色区间、导致转义码落在上一行末尾的问题。

## [1.1.1] — 2026-12-07

### Changed

- `transcript.txt` now records three sessions instead of one: the clean win (198), a win
  after a seizure (162) and a loss (25). Every one of the five planner actions is visible
  in the file - `cut_off` executes seven times as a weld, `seize` once, `pounce` three
  times and `extract` once - which is what the brief asks when it asks whether all the
  actions are used.
- `dev/transcript_sessions.py` records the three sessions and stitches them together.

### Fixed

- The recover demonstration scores 162, not the 166 the 1.1.0 notes recorded: the
  `warden_moves_on/1` change altered where the fuse comes back to.
- The report and the notes used to count the action by its hyphenated name (`cut-off`),
  which never appears in the output; the plans spell it `cut_off`. The counts are now
  measured on the real spelling.

## 中文

### 变更

- `transcript.txt` 从一局扩展为三段：干净通关（198 分）、被抓一次后通关（162 分）、失败局
  （25 分）。5 个规划动作全部可见——`cut_off` 以焊轨形式执行 7 次、`seize` 1 次、`pounce`
  3 次、`extract` 1 次。这正是评分表「是否都在游戏里被用到」要的证据。
- 新增 `dev/transcript_sessions.py`：录三段会话并拼接成一个文件。

### 修复

- 之前统计动作出现次数时用的是连字符写法 `cut-off`，而计划行里实际写作 `cut_off`，导致
  统计结果恒为 0；现按真实拼写统计。

## [1.1.0] — 2026-12-07

### Added

- **Difficulty tiers** (`difficulty_setting/5`): `easy` 32 power / 30 turns / 3 strikes,
  `normal` 28 / 24 / 2, `hard` 16 / 20 / 0. Switch at run time with `easy.`, `normal.`,
  `hard.`
- **Four fixed demonstrations** (`scenario_setting/4`): `win` (seed 9, 198 points),
  `lose` (seed 2, the Scavenger extracts the fuse), `recover` (seed 12, survive a seizure
  and still win, 166 points), `deadline` (seed 6, 24 turns of waiting). `start.` opens the
  `win` world, so the route printed in the README and the report wins out of the box.
- **Seizures are survivable** (`setback/1`): the fuse drops where it was taken, the car is
  towed to l1, four units of power are gone and one strike is recorded; the run ends only
  when the strikes run out. `warden_moves_on/1` keeps the Warden from camping on the spot.
- **`clear(From,To)`**: cut a weld with the insulated wrench (1 turn, 2 power). Without it
  a welded main line could trap the player for good.
- **`challenge`**: take the fuse back from a car standing on the same platform (1 turn,
  2 power) and send that car away. Without it a Scavenger that camps on the fuse station
  made the game unwinnable.
- `start(Tag)` / `demo(Tag)` let a demonstration be replayed from inside a running game.
- `CHANGELOG.md`, English editions of the working documents (`docs/*.en.md`).

### Changed

- `quit.` now leaves the game loop instead of continuing to read commands.
- Power cap, turn limit, carry capacity and the score formula are parameterised; the
  constants 14 / 20 / 4 / "140 points" no longer appear in the code.
- `transcript.txt` regenerated from the new winning run: it now really executes `cut-off`
  (twice, with expiry turns shown), `pounce`, `clear` and `challenge`.
- `report.pdf` updated to the new rules (2998 words).

### Fixed

- A goal that already holds produced an empty `.soln` and was reported as "the planner
  cannot solve any of the goals"; it is now treated as *hold position*.
- `status_edge/0` printed the hardcoded load limit instead of the real capacity.
- The planner error path no longer floods the screen; details go to `build/planner.log`.

## [1.0.0] — 2026-12-06

### Added

- The game itself: five-station one-way loop, dynamic fact store, list inventory with a
  4 kg limit, turn economy, ASCII map, event log, win plus three losses, scoring.
- Typed STRIPS domain with five actions (`cruise`, `cut-off`, `seize`, `pounce`,
  `extract`) and a dynamic problem generator.
- Planner bridge (`process_create/3` + timeout + cache), plan executor with per-step
  legality checks, staleness detection with a replan budget, backup goals, and a reactive
  BFS fallback when no planner is available.
- Course report (6 pages), transcript, submission packaging script.

---

## 中文

## [未发布]

暂无。

## [1.1.0] — 2026-12-07

### 新增

- **难度档**（`difficulty_setting/5`）：`easy` 32 电 / 30 回合 / 3 次失误，`normal`
  28 / 24 / 2，`hard` 16 / 20 / 0。游戏中用 `easy.` `normal.` `hard.` 随时切换。
- **四套固定演示**（`scenario_setting/4`）：`win`（种子 9，198 分）、`lose`（种子 2，
  Scavenger 把保险丝带离环线）、`recover`（种子 12，被抢一次仍通关，166 分）、
  `deadline`（种子 6，原地等到 24 回合）。`start.` 默认就是 `win` 的世界，所以 README
  和报告里印的路线开箱即赢。
- **被抓不再立即结束**（`setback/1`）：保险丝掉回被夺的站台、车被拖回 l1、扣 4 电、
  记一次失误；失误额度用完才判负。`warden_moves_on/1` 让 Warden 不会蹲在原地。
- **`clear(From,To)`**：用绝缘扳手切开焊点（1 回合、2 电）。没有它，被焊死的主干道会把
  玩家永久困住。
- **`challenge`**：同站有车拿着保险丝时抢回来并把它赶走（1 回合、2 电）。没有它，
  常驻保险丝站的 Scavenger 会让游戏根本不可能赢。
- `start(Tag)` / `demo(Tag)`：对局中直接切到某个演示。
- `CHANGELOG.md` 与各工作文档的英文版（`docs/*.en.md`）。

### 变更

- `quit.` 现在真正退出游戏循环，不再继续读命令。
- 电量上限、回合上限、载重、计分公式全部参数化，代码里不再出现 14 / 20 / 4 / "140 分"。
- `transcript.txt` 用新的胜利局重录：真实执行了 `cut-off`（两次，带到期回合）、
  `pounce`、`clear` 与 `challenge`。
- `report.pdf` 同步到新规则（2998 词）。

### 修复

- 目标已成立时 pyperplan 写空 `.soln`，被误判为"规划器无解"；现在按"原地不动"处理。
- `status_edge/0` 打印的是硬编码载重上限而非真实容量。
- 规划器报错不再刷屏，细节写入 `build/planner.log`。

## [1.0.0] — 2026-12-06

### 新增

- 游戏本体：五站单向环线、动态事实库、带 4 kg 上限的列表库存、回合经济、ASCII 地图、
  事件日志、一个胜利条件与三个失败条件、计分。
- 带类型的 STRIPS 域（`cruise` `cut-off` `seize` `pounce` `extract`）与动态 problem 生成。
- 规划器桥接（`process_create/3` + 超时 + 缓存）、逐动作合法性校验的执行器、过时检测与
  重规划预算、备份目标，以及没有规划器时的 BFS 反应式兜底。
- 课程报告（6 页）、transcript、提交打包脚本。
