# -*- coding: utf-8 -*-
"""Correct the action counts to what the current transcript actually contains."""
import io
import sys

G = r'D:\Program Files\Develope\知识表示\TheLastLoop'


def patch(path, pairs):
    full = G + '\\' + path
    text = io.open(full, encoding='utf-8').read()
    for old, new in pairs:
        n = text.count(old)
        if n != 1:
            sys.exit('%s: anchor %d times: %r' % (path, n, old[:70]))
        text = text.replace(old, new)
    io.open(full, 'w', encoding='utf-8', newline='\n').write(text)
    print('patched', path)


patch('docs/ASSESSMENT.md', [(
    "`transcript.txt`（623 行）：`cruise` 21 次、`cut-off` 13 次（其中\"焊轨\"叙事 7 次）、`seize` 8 次、`pounce` 4 次、`extract` 2 次",
    "`transcript.txt`（623 行，三段会话）：`[plan]` 行里 `cruise` 38 次、`cut-off` 13 次、"
    "`seize` 6 次、`pounce` 2 次、`extract` 2 次；其中真正执行到的：焊轨 2 次、抓人 1 次、"
    "抢走保险丝 2 次、带离环线 1 次",
)])

patch('docs/ASSESSMENT.en.md', [(
    "`transcript.txt` (623 lines): `cruise` 21, `cut-off` 13 (7 of them actually wielding a track), "
    "`seize` 8, `pounce` 4, `extract` 2",
    "`transcript.txt` (623 lines, three sessions): across the `[plan]` lines, `cruise` 38, "
    "`cut-off` 13, `seize` 6, `pounce` 2, `extract` 2; actually executed: two welds, one seizure, "
    "two pounces, one extraction",
)])

patch('docs/PROJECT.en.md', [(
    "`cut-off` seven times as a weld",
    "`cut-off` twice as a weld",
)])

patch('docs/PRESENTATION.md', [(
    "是。证据：`transcript.txt` 里 `cruise` 21 次、`cut_off` 13 次（其中 7 次真的焊了轨道）、\n"
    "`seize` 8 次、`pounce` 4 次、`extract` 2 次。`extract` 只在输局里出现，所以我把 transcript 做成三段：\n"
    "赢局、被抓后翻盘、被抢走 —— 五个动作全在真实对局里跑过。",
    "是。证据：`transcript.txt`（623 行，三段会话）里，`[plan]` 行中出现 `cruise` 38 次、\n"
    "`cut_off` 13 次、`seize` 6 次、`pounce` 2 次、`extract` 2 次；**真正执行到的**：\n"
    "焊轨 2 次、抓人 1 次、抢走保险丝 2 次、带离环线 1 次。`extract` 只在输局里出现，\n"
    "所以我把 transcript 做成三段：赢局、被抓后翻盘、被抢走 —— 五个动作全在真实对局里跑过。",
)])

patch('docs/PRESENTATION.en.md', [(
    "Yes - `cruise` 21, `cut_off` 13 (seven real welds), `seize` 8, `pounce` 4, `extract` 2 in\n"
    "`transcript.txt`, which is three sessions: a win, a recovery and a loss.",
    "Yes - in `transcript.txt` (623 lines, three sessions) the `[plan]` lines contain `cruise` 38,\n"
    "`cut_off` 13, `seize` 6, `pounce` 2 and `extract` 2; what actually executes is two welds, one\n"
    "seizure, two pounces and one extraction. `extract` only happens in the losing session, which is\n"
    "why the transcript has three sessions: a win, a recovery and a loss.",
)])

patch('README.md', [(
    "printed when it is refused: [`docs/OPERATIONS.en.md`](docs/OPERATIONS.en.md).",
    "printed when it is refused: [`docs/OPERATIONS.en.md`](docs/OPERATIONS.en.md). For the ten-minute\n"
    "viva, including 25 rehearsed questions: [`docs/PRESENTATION.en.md`](docs/PRESENTATION.en.md).",
)])

patch('README.zh-CN.md', [(
    "每条命令的代价、成功与失败原句（逐条手册）：[`docs/OPERATIONS.md`](docs/OPERATIONS.md)。",
    "每条命令的代价、成功与失败原句（逐条手册）：[`docs/OPERATIONS.md`](docs/OPERATIONS.md)。\n"
    "答辩用的一页预案（含 25 个预演问题）：[`docs/PRESENTATION.md`](docs/PRESENTATION.md)。",
)])

patch('CHANGELOG.md', [(
    "### 中文\n\n"
    "- 新增 `docs/OPERATIONS.md` 与 `docs/OPERATIONS.en.md`：逐条操作手册 —— 每条命令的语法、代价、\n"
    "  成功输出与全部拒绝原句，附回合流程、随机事件表与四段可直接照抄的演示脚本。",
    "### 中文\n\n"
    "- 新增 `docs/OPERATIONS.md` 与 `docs/OPERATIONS.en.md`：逐条操作手册 —— 每条命令的语法、代价、\n"
    "  成功输出与全部拒绝原句，附回合流程、随机事件表与四段可直接照抄的演示脚本。\n"
    "- 新增 `docs/PRESENTATION.md` 与 `docs/PRESENTATION.en.md`：10 分钟答辩预案 —— 时间轴、\n"
    "  逐字稿、上场检查表、25 个预演问题与翻车预案。\n"
    "- 修正 `docs/ASSESSMENT*.md` 与 `docs/PROJECT.en.md` 里的动作计数：按当前 623 行 transcript\n"
    "  重算（`[plan]` 行 `cruise` 38 / `cut-off` 13 / `seize` 6 / `pounce` 2 / `extract` 2，\n"
    "  实际执行焊轨 2 / 抓人 1 / 抢走 2 / 带离 1）。",
)])

print('done')
