"""A3 documentation: colour commands, the colour section, changelog and known issue."""
import io
import sys

EDITS = {
    'docs/USAGE.md': [
        (
            "| `help.` / `commands.` | 再打一次命令表 | 否 | 0 |\n",
            "| `colour.` | 查看颜色状态 | 否 | 0 |\n"
            "| `colour(on).` / `colour(off).` | 强制开关颜色（Windows 下用） | 否 | 0 |\n"
            "| `help.` / `commands.` | 再打一次命令表 | 否 | 0 |\n",
        ),
        (
            "规则细节：\n",
            "### 颜色\n\n"
            "地图和结局行是带颜色的：你是绿色 `@`，Warden 是红色 `W`，Scavenger 是品红 `S`，焊死的轨道是黄色 `x`，"
            "站点编号是白色、轨道是暗灰；**任一对手切到 hunt / raid 时，状态行整行变红**，开局时它是暗灰。\n\n"
            "颜色默认只在确定支持的终端里打开（Windows Terminal、ConEmu、ANSICON、VS Code 终端，或 Unix 终端）。"
            "cmd.exe 默认不解析 ANSI，所以那里默认是关的、不会出现乱码；想强制打开就敲 `colour(on).`，"
            "或在启动前 `set LASTLOOP_COLOR=1`。转存到文件时（例如生成 `transcript.txt`）颜色会自动关闭。\n\n"
            "规则细节：\n",
        ),
        (
            "- 回合上限内没恢复供电 → 失败；电量为 0 时只能 `wait.`，所以会先撞上回合上限。\n",
            "- 回合上限内没恢复供电 → 失败；电量为 0 时只能 `wait.`，所以会先撞上回合上限。\n"
            "- 同一进程里中途重开（`easy.` / `demo(win).` 等）会重新播种；"
            "全新启动的一局是逐位可复现的，中途重开则可能整体错开一次随机事件（分数可能差 4 分左右）。\n",
        ),
    ],
    'docs/USAGE.en.md': [
        (
            "| `look.` `map.` `status.` `inventory.` `history.` | describe, redraw, report, list, replay | no | 0 |\n",
            "| `look.` `map.` `status.` `inventory.` `history.` | describe, redraw, report, list, replay | no | 0 |\n"
            "| `colour.` `colour(on).` `colour(off).` | report or force the colour setting | no | 0 |\n",
        ),
        (
            "### Rules in one screen\n",
            "### Colours\n\n"
            "The map and the ending are painted: you are a green `@`, the Warden a red `W`, the Scavenger a magenta "
            "`S`, a welded track a yellow `x`; station numbers are white and the track itself is dim grey. The whole "
            "status line turns red as soon as either car switches to hunt or raid, and stays dim while both are still "
            "patrolling.\n\n"
            "Colour is only switched on where the terminal is known to understand ANSI sequences (Windows Terminal, "
            "ConEmu, ANSICON, the VS Code terminal, or any Unix terminal). A plain `cmd.exe` window does not parse "
            "them, so there the game stays plain and never prints garbage; force it with `colour(on).` or by setting "
            "`LASTLOOP_COLOR=1` before starting. Redirected output is always plain, which is why `transcript.txt` has "
            "no escape codes in it.\n\n"
            "### Rules in one screen\n",
        ),
        (
            "- Midnight closes the loop: running out of turns loses the run even with power left.\n",
            "- Midnight closes the loop: running out of turns loses the run even with power left.\n"
            "- Restarting inside a running session (`easy.`, `demo(win).`, ...) reseeds the dice; a fresh session is "
            "bit-for-bit reproducible, a mid-session restart can shift the whole run by one random event (a few "
            "points of score).\n",
        ),
    ],
    'CHANGELOG.md': [
        (
            "## [Unreleased]\n\nNothing yet. / 暂无。\n",
            "## [Unreleased]\n\nNothing yet. / 暂无。\n\n"
            "## [1.2.0] — 2026-12-07\n\n"
            "### Added\n\n"
            "- Colour in the interface: the player, both adversaries and welded track each carry their own "
            "attribute, the status line goes red when either car hunts, and the ending is green or red. "
            "`colour(on).` / `colour(off).` and `LASTLOOP_COLOR` control it.\n"
            "- `dev/render_ansi.py` renders a captured ANSI session to PNG, and `dev/vt_probe.py` proves what a "
            "console does with an escape sequence.\n\n"
            "### Changed\n\n"
            "- `lastloop.pl` no longer calls `ansi_format/3`: SCI only emits when it already believes the stream is "
            "a terminal, so the game writes the sequences itself and decides from the environment.\n\n"
            "### Fixed\n\n"
            "- the status line used to start with a newline inside the coloured span, which left the escape code "
            "at the end of the previous line.\n\n"
            "### 中文\n\n"
            "- 界面加颜色：玩家 / 两个对手 / 焊死轨道各有颜色，任一对手进入追击时状态行变红，结局绿色或红色；"
            "`colour(on).`、`colour(off).`、`LASTLOOP_COLOR` 可开关。\n"
            "- `dev/render_ansi.py` 把带 ANSI 的会话渲染成 PNG；`dev/vt_probe.py` 证明控制台到底会不会解析转义序列。\n"
            "- 不再用 `ansi_format/3`（它只在已经认为是终端时才输出），改由游戏自己写转义序列并按环境决定开关。\n"
            "- 修掉状态行开头的换行被包进颜色区间、导致转义码落在上一行末尾的问题。\n",
        ),
    ],
    'README.md': [
        (
            "## 快速开始 / Quick start\n",
            "![A coloured session](docs/images/session.png)\n\n"
            "## 快速开始 / Quick start\n",
        ),
    ],
}

# the "SCI" typo guard: written on purpose as SWI below
EDITS['CHANGELOG.md'][0] = (
    EDITS['CHANGELOG.md'][0][0],
    EDITS['CHANGELOG.md'][0][1].replace('SCI only emits', 'SWI only emits'),
)


def main():
    for path, pairs in EDITS.items():
        src = io.open(path, encoding='utf-8').read()
        for old, new in pairs:
            n = src.count(old)
            if n != 1:
                sys.exit('%s: anchor found %d times: %s' % (path, n, old[:60]))
            src = src.replace(old, new, 1)
        io.open(path, 'w', encoding='utf-8', newline='\n').write(src)
        print('patched', path)


if __name__ == '__main__':
    main()
