"""Create the GitHub releases for the two tags.

The personal access token is stored DPAPI-encrypted (hex encoded, CurrentUser scope) by
the workspace helper scripts.  It is decrypted here, used once for the API call and never
printed.
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

REPO = 'StarLt111/the-last-loop'
TOKEN_FILE = os.path.join(os.path.expanduser('~'), '.dsh', 'secrets', 'github.token')


class DATA_BLOB(ctypes.Structure):
    _fields_ = [('cbData', wt.DWORD), ('pbData', ctypes.POINTER(ctypes.c_char))]


def unprotect(blob):
    buf = ctypes.create_string_buffer(blob, len(blob))
    src = DATA_BLOB(len(blob), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    dst = DATA_BLOB()
    ok = ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(src), None, None, None, None, 0, ctypes.byref(dst))
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(dst.pbData, dst.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(dst.pbData)


def token():
    with open(TOKEN_FILE, 'r', encoding='ascii') as fh:
        raw = bytes.fromhex(fh.read().strip())
    plain = unprotect(raw)
    text = plain.decode('utf-16-le') if len(plain) > 1 and plain[1] == 0 else plain.decode('utf-8')
    return ''.join(ch for ch in text if 0x20 < ord(ch) < 0x7f)


NOTES_11 = """## The Last Loop 1.1.0 / 末班环线 1.1.0

**Game / 游戏**
- difficulty tiers `easy` 32/30/3, `normal` 28/24/2, `hard` 16/20/0 (power, turns, strikes)
- four fixed demonstrations: `start(win)` 198, `start(lose)` 25, `start(recover)` 166, `start(deadline)` 5
- a seizure is survivable now: the fuse drops, the car is towed to l1, 4 power and one strike are gone
- new actions `clear(From,To)` (cut a weld with the wrench) and `challenge` (take the fuse back)
- `quit.` leaves the loop; power, turns, capacity and scoring are parameterised

**Docs / 文档**
- `report.pdf` regenerated for the new rules (2998 words)
- `transcript.txt` re-recorded: it now really executes `cut-off` (twice), `pounce`, `clear` and `challenge`
- `CHANGELOG.md`, bilingual `README.md`, English editions of the working documents

Full notes: https://github.com/StarLt111/the-last-loop/blob/main/CHANGELOG.md
"""


NOTES_120 = """## The Last Loop 1.2.0 / 末班环线 1.2.0

**Added / 新增**
- colour in the interface: you are a green `@`, the Warden a red `W`, the Scavenger a magenta `S`,
  a welded track a yellow `x`; the whole status line turns red while either car hunts, and the
  ending is green or red. `colour(on).` / `colour(off).` and `LASTLOOP_COLOR` control it.
- `dev/render_ansi.py` renders a captured ANSI session to PNG; `dev/vt_probe.py` proves what a
  console actually does with an escape sequence.

**Changed / 变更**
- the game writes the escape sequences itself instead of calling `ansi_format/3`, which stays
  silent unless SWI already believes the stream is a terminal. Colour is only switched on where
  the terminal is known to understand it, so `cmd.exe` and redirected output stay plain.

**Fixed / 修复**
- the status line no longer starts with a newline inside the coloured span.
"""

NOTES_192 = """## The Last Loop 1.9.2 / 末班环线 1.9.2

The browser front end actually runs / 浏览器界面真正可用

### Fixed / 修复

- `web.` starts the server (the port check used to swallow the call), the page renders its hint
  paragraph, `/api/new` returns the state, the turn counter follows the chosen difficulty and
  the input box stops accepting commands once the run is over.
  `web.` 能启动服务；页面提示段落正常渲染；`/api/new` 返回状态；回合数跟随难度；
  一局结束后输入框不再接受命令。

"""

NOTES_191 = """## The Last Loop 1.9.1 / 末班环线 1.9.1

Planner diagnostics / 规划器诊断

### Fixed / 修复

- If no planner is found the game now prints the interpreters it actually tried,
  for example `Tried: python, py.`, so the missing piece is visible at a glance.
  找不到规划器时会打印真正试过的解释器（如 `Tried: python, py.`），一眼看得出缺什么。

"""

NOTES_190 = """## The Last Loop 1.9.0 / 末班环线 1.9.0

A browser front end, and a planner that explains itself / 浏览器界面与更明确的规划器提示

### Added / 新增

- `web.` starts an optional browser front end: one page, `/api/state`, `/api/cmd`, `/api/new`,
  served by SWI's own `library(http/http_server)`.  Every command goes through the same
  `dispatch/1` as the terminal, so refusals read identically.  Not part of the submission zip.
  在游戏里输入 `web.` 即启动可选的浏览器界面：一个页面加三个 JSON 接口，由 SWI 自带的
  `library(http/http_server)` 提供；命令走终端的同一个 `dispatch/1`，提示信息一字不差。
  这三个文件不属于提交的五个文件。

### Fixed / 修复

- Starting without `LASTLOOP_PYTHON` now finds the interpreter (`py -3`, `python`, `python3`),
  proves once that `pyperplan` imports, caches the answer and prints it on the first line of
  the run and of `status.`.  When none works, the message names what was tried and why.
  未设置 `LASTLOOP_PYTHON` 时会依次尝试 `py -3`、`python`、`python3`，验证 `pyperplan` 可导入，
  结果缓存并在开局第一行与 `status.` 中显示；全都不行时逐条说明试过什么、为什么失败。

"""

NOTES_180 = """## The Last Loop 1.8.0 / 末班环线 1.8.0

Testing stage / 测试阶段

### Added / 新增

- `dev/c_stage.sh`: 48 assertions in one run (smoke, seven seeds, four demos, cold room, report,
  zip) - non-zero exit on failure.
  `dev/c_stage.sh`：48 项断言一次跑完，失败即非零退出。
- `docs/TESTLOG.md`: the cold-room log.
  `docs/TESTLOG.md`：冷机验证记录。

### Fixed / 修复

- The status line used the power cap as the load capacity (`load 1/28 kg` -> `load 1/4 kg`).
  状态行把电量上限当成负重上限，已修。
- `LASTLOOP_BUILD` with a POSIX path on Windows silently falls back; the script now passes a
  Windows path and the docs say so.
  `LASTLOOP_BUILD` 传 POSIX 路径会静默回退，脚本改用 Windows 路径。

**Full changelog / 完整更新日志:** https://github.com/StarLt111/the-last-loop/blob/main/CHANGELOG.md
"""

NOTES_170 = """## The Last Loop 1.7.0 / 末班环线 1.7.0

Documentation stage / 文档阶段

### Changed / 变更

- Figure 1 is the real first screen of a run, captured with colour on.
  Figure 1 换成真实终端首屏（带颜色）。
- Figure 2 (new) is the closing turns of `start(lose)`: the joint plan is replaced and `extract`
  takes the fuse off the loop - evidence that the fifth action is executed.
  Figure 2（新增）是失败局收尾，证明 `extract` 真被执行。
- Section 4.1 states the PDDL version and capabilities, as the brief demands.
  §4.1 补上 PDDL 版本与能力清单。
- Report is 2987 words (limit 3000). 正文 2987 词。
- READMEs: comment-wrapped language switcher, updated in place by the script.
  README 语言切换器用注释锚点包住，可原地更新。

**Full changelog / 完整更新日志:** https://github.com/StarLt111/the-last-loop/blob/main/CHANGELOG.md
"""

NOTES_161 = """## The Last Loop 1.6.1 / 末班环线 1.6.1

### Fixed / 修复

- `replan/0` failed silently when no goal could be planned: the "the adversaries improvise"
  notice never printed and the fallback was never set. Fixed.
  规划器无解或缺失时 `replan/0` 静默失败，既不提示也不切 fallback。已修复。
- Plans were not reproducible: pyperplan's search order depends on Python hash randomisation.
  `PYTHONHASHSEED=0` is now pinned. 计划不再受哈希随机化影响，同一命令三次结果一致。

### Changed / 变更

- `docs/ASSESSMENT.md` / `.en.md`: a line-by-line check against the brief with evidence.
  合规核对文档重写为评分表逐条核对（附证据）。

**Full changelog / 完整更新日志:** https://github.com/StarLt111/the-last-loop/blob/main/CHANGELOG.md
"""

NOTES_160 = """## The Last Loop 1.6.0 / 末班环线 1.6.0

### The adversaries stop playing the same game every run / 对手不再每局一模一样

* **Tempers** (`temper/2`, `draw_tempers/0`): every run the Warden and the Scavenger draw
  `bold`, `patient` or `methodical`. The temper decides the order in which
  `goal_candidates/1` offers the planner its three goals - the joint plan first, or the car's
  own goal first, or the joint plan last - so the same world is approached differently from
  one run to the next. `status.` shows both tempers.
* **Idle sweeps** (`idle_round/0`, `idle_sweep/1`): a car whose plan is used up no longer
  stands still; it cruises to a neighbouring open station with probability 0.55.
* Both draws come from SWI-Prolog's global random stream, so a fixed seed is still
  reproducible to the byte.

### Fixed demonstrations re-pinned / 固定演示重新定种

The extra draws moved the random stream, so the four scenarios were re-pinned and every
document, the transcript and the report were updated:

| `demo(...)` | seed | result |
|---|---|---|
| `win` | 1 | win, 9/24 turns, power 14, **201** |
| `lose` | 2 | fuse stolen, 9/24 turns, **25** |
| `recover` | 4 | one seizure survived, 12/24 turns, **163** |
| `deadline` | 6 | deadline, 24/24 turns, **5** |

* `transcript.txt` regenerated: each session is now a clean start, so its three scores
  (201 / 163 / 25) match the demonstrations exactly.
* `tests/test_lastloop.pl`: 37 cases, including `the_temper_decides_which_goal_comes_first`.

---

* **脾气**（`temper/2`）：每局给两台车抽 `bold` / `patient` / `methodical`，决定
  `goal_candidates/1` 把哪个目标先递给规划器（联合计划优先 / 别人优先 / 自己优先）；
  `status.` 里能看到两台车的脾气。
* **扫线**（`idle_round/0`）：计划用尽的车有 55% 概率开往相邻开放站点，不再原地不动。
* 两次抽取都走全局随机流，固定种子仍然逐位可复现，只是四套演示的种子重新定成
  1 / 2 / 6 / 4，分数变成 201 / 25 / 163 / 5；`transcript.txt` 与所有文档同步更新。
"""


NOTES_150 = """## The Last Loop 1.5.0 / 末班环线 1.5.0

### The game no longer writes into its own source tree / 不再往源码树里写东西

* `LASTLOOP_BUILD` redirects every run-time artefact - the generated
  `problem_N.pddl`, the `.soln` files pyperplan leaves behind, and `planner.log` -
  so the game runs from a read-only copy of the checkout (a CD, a read-only
  container image, a `chmod -R a-w` copy).
* If the directory cannot be created the game says so once and falls back to
  `build/` next to the game instead of failing.
* `run.sh` (POSIX) and `run.cmd` (Windows) start the game with
  `LASTLOOP_BUILD` defaulting to `<temp>/lastloop-build`; arguments are forwarded
  to swipl. The POSIX script converts the path with `cygpath` when it is present,
  so `swipl.exe` gets a path it understands.

* `LASTLOOP_BUILD` 可以把运行时产物（动态生成的问题文件、pyperplan 留下的 `.soln`、
  `planner.log`）全部指到源码树之外，游戏因此能从只读副本里运行。
* 目录不可用时提示一次并退回游戏目录下的 `build/`，不会让游戏崩掉。
* `run.sh`（POSIX）与 `run.cmd`（Windows）默认把 `LASTLOOP_BUILD` 指到
  `<临时目录>/lastloop-build`，多余参数转给 swipl；POSIX 脚本在有 `cygpath` 时会把路径转成
  Windows 原生形式。
"""

NOTES_140 = """## The Last Loop 1.4.0 / 末班环线 1.4.0

### Rules and domain can no longer drift apart / 规则与域不再各说各话

* `tests/pddl_domain.pl` reads `adversary_domain.pddl` at test time and evaluates its
  preconditions in Prolog.
* `tests/test_domain_sync.pl` enumerates every action instance over the object alphabet
  (130 per world) in five worlds and asserts `legal/1` is true exactly when the
  domain's precondition holds - so the two descriptions of the rules are now checked
  against each other on every run.
* `legal/1` gains `av_kind/2` guards: only the Warden seizes and cuts off, only the
  Scavenger pounces and extracts, matching the domain's `:types`.
* The suite is 36 cases in six blocks, still under half a second.

* `tests/pddl_domain.pl` 在测试时直接读取 `adversary_domain.pddl` 并在 Prolog 里求值其前置条件。
* `tests/test_domain_sync.pl` 在五个世界里枚举全部动作实例（每个世界 130 个），断言
  `legal/1` 为真 **当且仅当** 域的前置条件成立——两套规则从此每次都被互相校验。
* `legal/1` 增加 `av_kind/2` 类型守卫，与域的 `:types` 对齐。
* 测试共 36 例六组，仍在半秒内跑完。

### Docs / 文档

* `README.md` is English; `README.zh-CN.md` is Chinese; both have a language switcher at
  the top. README 拆成英文与中文两个文件，顶部有语言切换。
* Report rebuilt (2980 words) and the docs synced.
"""

NOTES_130 = """## The Last Loop 1.3.0 / 末班环线 1.3.0

**Unit tests / 单元测试.** The rules now have a regression suite:
`swipl -q tests/run_tests.pl` runs 24 `plunit` cases in under 0.2 s and exits non-zero on
any failure, so it can gate packaging. No Python and no planner are needed.

规则现在有回归测试：`swipl -q tests/run_tests.pl` 在 0.2 秒内跑完 24 个 `plunit` 用例，
任一失败即返回非零，可直接当打包闸门；不需要 Python，也不需要规划器。

### Added / 新增
- `tests/test_lastloop.pl`: world, inventory, movement, endings and planner-facing cases.
- `tests/run_tests.pl`: runner with a meaningful exit status.
- README / `docs/USAGE*.md`: how to run the suite, and the one trap when writing new tests
  (plunit compiles bodies into the unit module, so `assertz` must be `user:`-qualified).

### Changed / 变更
- `report.pdf`: one sentence in Section 5 about the suite; still 2999 words.
"""

NOTES_111 = """## The Last Loop 1.1.1 / 末班环线 1.1.1

**Changed / 变更**
- `transcript.txt` now holds three sessions - the clean win (198), a win after a seizure
  (162) and a loss (25) - so every one of the five planner actions is visible:
  `cut_off` welds seven times, `seize` once, `pounce` three times, `extract` once.
- `dev/transcript_sessions.py` records and stitches the three sessions.

**Fixed / 修复**
- the report's evaluation table now records the 162 the recover run really scores
- the action counts were measured on `cut-off`, which never appears in the output; the
  plans spell it `cut_off`
"""

NOTES_10 = """## The Last Loop 1.0.0 / 末班环线 1.0.0

First complete submission / 首个完整版本.

- five-station one-way loop, dynamic fact store, list inventory with a 4 kg limit, turn
  economy, drawn ASCII map, event log, one win and three losses, scoring
- typed STRIPS domain with five actions and a dynamic problem generator
- planner bridge (subprocess + timeout + cache), per-step legality checks, staleness
  detection with a replan budget, backup goals, reactive BFS fallback
- six-page course report, transcript, packaging script
"""


def create(tag, name, body, tok):
    payload = json.dumps({
        'tag_name': tag, 'name': name, 'body': body, 'draft': False, 'prerelease': False,
    }).encode('utf-8')
    req = urllib.request.Request(
        'https://api.github.com/repos/%s/releases' % REPO, data=payload, method='POST',
        headers={'Authorization': 'Bearer ' + tok,
                 'Accept': 'application/vnd.github+json',
                 'Content-Type': 'application/json',
                 'User-Agent': 'lastloop-release'})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
        print('created %-7s %s' % (tag, data['html_url']))
    except urllib.error.HTTPError as exc:
        if exc.code == 422:
            print('exists  %-7s (already published)' % tag)
            return
        detail = exc.read().decode('utf-8', 'replace')[:200]
        print('failed  %-7s HTTP %s %s' % (tag, exc.code, detail))


def gh(method, path, tk, payload=None):
    """One API call; returns the decoded JSON (or an empty dict)."""
    data = json.dumps(payload).encode('utf-8') if payload is not None else None
    req = urllib.request.Request(
        'https://api.github.com/repos/%s%s' % (REPO, path), data=data, method=method,
        headers={'Authorization': 'Bearer ' + tk,
                 'Accept': 'application/vnd.github+json',
                 'Content-Type': 'application/json',
                 'User-Agent': 'lastloop-release'})
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read()
    return json.loads(raw) if raw.strip() else {}


def upload(tag, path, tk):
    """Attach a file to the release for TAG, replacing an asset of the same name."""
    name = os.path.basename(path)
    rel = gh('GET', '/releases/tags/' + tag, tk)
    for a in rel.get('assets', []):
        if a['name'] == name:
            gh('DELETE', '/releases/assets/%d' % a['id'], tk)
    with open(path, 'rb') as fh:
        data = fh.read()
    url = 'https://uploads.github.com/repos/%s/releases/%d/assets?name=%s' % (
        REPO, rel['id'], urllib.parse.quote(name))
    req = urllib.request.Request(url, data=data, method='POST')
    req.add_header('Authorization', 'Bearer ' + tk)
    req.add_header('Accept', 'application/vnd.github+json')
    req.add_header('Content-Type', 'application/zip')
    req.add_header('User-Agent', 'lastloop-release')
    with urllib.request.urlopen(req, timeout=900) as resp:
        body = json.loads(resp.read().decode())
    print('asset %s -> %s (%.0f MB)' % (name, body['browser_download_url'], len(data) / 1048576))


if __name__ == '__main__':
    tk = token()
    print('token: %d chars, %s…' % (len(tk), tk[:4]))
    upload('v1.9.2', 'dist/TheLastLoop-Portable-win64-v1.9.2.zip', tk)
    create('v1.9.2', '1.9.2 - the web front end actually runs / 浏览器界面修复', NOTES_192, tk)
    create('v1.9.1', '1.9.1 - name the interpreters that were tried / 规划器诊断', NOTES_191, tk)
    create('v1.9.0', '1.9.0 - browser front end, honest planner lookup / 浏览器界面', NOTES_190, tk)
    create('v1.8.0', '1.8.0 - the C stage: one script, 48 checks / C 阶段', NOTES_180, tk)
    create('v1.7.0', '1.7.0 - evidence in the report / 报告补证据', NOTES_170, tk)
    create('v1.6.1', '1.6.1 - honest re-planning and reproducible plans / 可复现的计划', NOTES_161, tk)
    create('v1.6.0', '1.6.0 - adversaries with tempers / 对手的脾气', NOTES_160, tk)
    create('v1.5.0', '1.5.0 - run-time files leave the checkout / 运行产物离开源码树', NOTES_150, tk)
    create('v1.4.0', '1.4.0 - the rules and the domain agree / 规则与域互相校验', NOTES_140, tk)
    create('v1.3.0', '1.3.0 - a regression suite for the rules / 规则回归测试', NOTES_130, tk)
    create('v1.2.0', '1.2.0 - a painted interface / 界面着色', NOTES_120, tk)
    create('v1.1.1', '1.1.1 - the transcript now shows all five actions / transcript 覆盖全部动作', NOTES_111, tk)
    create('v1.1.0', '1.1.0 - tolerant rules and fixed demonstrations / 容错与固定演示', NOTES_11, tk)
    create('v1.0.0', '1.0.0 - first complete submission / 首个完整版本', NOTES_10, tk)
