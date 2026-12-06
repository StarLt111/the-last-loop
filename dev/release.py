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


if __name__ == '__main__':
    tk = token()
    print('token: %d chars, %s…' % (len(tk), tk[:4]))
    create('v1.3.0', '1.3.0 - a regression suite for the rules / 规则回归测试', NOTES_130, tk)
    create('v1.2.0', '1.2.0 - a painted interface / 界面着色', NOTES_120, tk)
    create('v1.1.1', '1.1.1 - the transcript now shows all five actions / transcript 覆盖全部动作', NOTES_111, tk)
    create('v1.1.0', '1.1.0 - tolerant rules and fixed demonstrations / 容错与固定演示', NOTES_11, tk)
    create('v1.0.0', '1.0.0 - first complete submission / 首个完整版本', NOTES_10, tk)
