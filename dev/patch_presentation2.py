# -*- coding: utf-8 -*-
"""Finish the presentation patch: the English Q9 and the cross-links."""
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


patch('docs/PRESENTATION.en.md', [(
    "9. **Are all five actions used?** Yes - `cruise` 21, `cut_off` 13 (seven real welds), `seize` 8,\n"
    "   `pounce` 4, `extract` 2 in `transcript.txt`, which is three sessions: a win, a recovery and a\n"
    "   loss.",
    "9. **Are all five actions used?** Yes - in `transcript.txt` (623 lines, three sessions) the\n"
    "   `[plan]` lines contain `cruise` 38, `cut_off` 13, `seize` 6, `pounce` 2 and `extract` 2; what\n"
    "   actually executes is two welds, one seizure, two pounces and one extraction. `extract` only\n"
    "   happens in the losing session, which is why the transcript has three sessions.",
)])

patch('README.md', [(
    "printed when it is refused: [`docs/OPERATIONS.en.md`](docs/OPERATIONS.en.md).",
    "printed when it is refused: [`docs/OPERATIONS.en.md`](docs/OPERATIONS.en.md). For the ten-minute\n"
    "viva, with 25 rehearsed questions: [`docs/PRESENTATION.en.md`](docs/PRESENTATION.en.md).",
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
    "- 修正 `docs/ASSESSMENT*.md` 与 `docs/PROJECT.en.md` 的动作计数：按当前 623 行 transcript\n"
    "  重算（`[plan]` 行 `cruise` 38 / `cut-off` 13 / `seize` 6 / `pounce` 2 / `extract` 2，\n"
    "  实际执行焊轨 2 / 抓人 1 / 抢走 2 / 带离 1）。",
)])

print('done')
