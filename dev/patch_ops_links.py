# -*- coding: utf-8 -*-
"""Cross-link the new operations manual and note it in the changelog."""
import io
import sys

G = r'D:\Program Files\Develope\知识表示\TheLastLoop'


def patch(path, pairs):
    full = G + '\\' + path
    text = io.open(full, encoding='utf-8').read()
    for old, new in pairs:
        n = text.count(old)
        if n != 1:
            sys.exit('%s: anchor %d times: %r' % (path, n, old[:60]))
        text = text.replace(old, new)
    io.open(full, 'w', encoding='utf-8', newline='\n').write(text)
    print('patched', path)


patch('README.md', [(
    "Full instructions, command reference, demo scripts and troubleshooting:\n"
    "[`docs/USAGE.en.md`](docs/USAGE.en.md).",
    "Full instructions, command reference, demo scripts and troubleshooting:\n"
    "[`docs/USAGE.en.md`](docs/USAGE.en.md). Every command, with its cost and the exact line it\n"
    "prints when it is refused: [`docs/OPERATIONS.en.md`](docs/OPERATIONS.en.md).",
)])

patch('README.zh-CN.md', [(
    "完整说明、命令表、演示脚本与排错：[`docs/USAGE.md`](docs/USAGE.md)。",
    "完整说明、命令表、演示脚本与排错：[`docs/USAGE.md`](docs/USAGE.md)。\n"
    "每条命令的代价、成功与失败原句（逐条手册）：[`docs/OPERATIONS.md`](docs/OPERATIONS.md)。",
)])

patch('docs/USAGE.md', [(
    "> 项目背景、与课程要求的对应关系、已知差距见 [`docs/PROJECT.md`](PROJECT.md)。",
    "> 项目背景、与课程要求的对应关系、已知差距见 [`docs/PROJECT.md`](PROJECT.md)。\n"
    "> 只想查某条命令怎么用、失败时那句提示是什么意思：[`OPERATIONS.md`](OPERATIONS.md)（逐条手册）。",
)])

patch('docs/USAGE.en.md', [(
    "Everything needed to install, run, demonstrate and debug the game.",
    "Everything needed to install, run, demonstrate and debug the game. For one command at a time,\n"
    "with its cost and its failure messages: [`OPERATIONS.en.md`](OPERATIONS.en.md).",
)])

patch('CHANGELOG.md', [(
    "## [Unreleased]",
    "## [Unreleased]\n\n"
    "### Added\n\n"
    "- `docs/OPERATIONS.md` and `docs/OPERATIONS.en.md`: a command-by-command manual - syntax, cost,\n"
    "  success text and every refusal message, plus the turn pipeline, the random-event table and\n"
    "  four copy-and-paste demonstration scripts.\n\n"
    "### 中文\n\n"
    "- 新增 `docs/OPERATIONS.md` 与 `docs/OPERATIONS.en.md`：逐条操作手册 —— 每条命令的语法、代价、\n"
    "  成功输出与全部拒绝原句，附回合流程、随机事件表与四段可直接照抄的演示脚本。",
)])

print('done')
