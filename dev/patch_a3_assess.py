"""A3 documentation for ASSESSMENT.md / ASSESSMENT.en.md / IMPROVEMENTS.md / IMPROVEMENTS.en.md."""
import io
import sys

A_CN = [
    (
        "| 界面表现（如绘制地图/位置信息/Web） | `map/0`（`lastloop.pl:1162`）实时绘制双三角环线 + `@`/`W`/`S`/`x`；状态行；`look.` | ✅ 满足（ASCII，无 Web） |",
        "| 界面表现（如绘制地图/位置信息/Web） | `map/0`（`lastloop.pl:1162`）实时绘制双三角环线 + `@`/`W`/`S`/`x`；"
        "1.2.0 起逐字着色（`paint/1`/`cell_style/2`/`esc_open/1`），对手切 hunt/raid 时状态行整条变红；"
        "`colour(on/off).`、`LASTLOOP_COLOR`；状态行；`look.` | ✅ 满足（彩色字符画，无 Web） |",
    ),
    (
        "**扣分点**：界面只是字符画，没有 Web/GUI 这类\"加分观感\"；库存\"复杂\"程度属中上（有负重与被抢，但没有容器/合成/交易）。→ **扣 2–4**。",
        "**扣分点**：界面是彩色字符画，仍没有 Web/GUI 这类\"加分观感\"（1.2.0 已把\"只有灰白字符\"这条弱项补掉）；"
        "库存\"复杂\"程度属中上（有负重与被抢，但没有容器/合成/交易）。→ **扣 1.5–3**。",
    ),
]

A_EN = [
    (
        "| decent interface | drawn 15×50 map, status line, `look`, `history` | met, text only |",
        "| decent interface | drawn 15×50 map, status line, `look`, `history`; since 1.2.0 painted per character "
        "(`paint/1`/`cell_style/2`/`esc_open/1`) with a status line that turns red while either car hunts | "
        "met, coloured text, no web UI |",
    ),
    (
        "**Estimate: 26–28 / 30.** The two lost points are interface ambition (no web UI) and the\ncomplexity of the inventory (one capacity dimension).",
        "**Estimate: 26.5–28 / 30.** The two lost points are interface ambition (no web UI) and the\n"
        "complexity of the inventory (one capacity dimension). The colour layer closed the weakest\n"
        "part of the first one.",
    ),
]

I_CN = [
    (
        "| A3 | A3 | 界面表现：ANSI 颜色（轻量）／Web 前端（完整） | (a) 30 分里的\"界面表现\" + \"缺创意会扣分\" | 1 h / 5 h | — |",
        "| **A3 ✅** | A3 | 界面表现：ANSI 颜色（轻量）／Web 前端（完整） | (a) 30 分里的\"界面表现\" + \"缺创意会扣分\" | 已完成（轻量版） | — |",
    ),
    (
        "### A3 · 界面表现（1 h 轻量 / 5 h 完整）\n",
        "### A3 · 界面表现（1 h 轻量 / 5 h 完整）— ✅ 1.2.0 已完成轻量版\n\n"
        "> 实现：第 11b 节颜色层。`colour_capable/0` 只在确定支持 ANSI 的终端里开（真 tty，且非 Windows 或具备 "
        "`WT_SESSION`/`TERM_PROGRAM`/`ConEmuANSI`/`ANSICON`），`LASTLOOP_COLOR` 与 `colour(on/off).` 可强制；"
        "`hi/3` 给规则线/标题/状态行/结局上色，`paint/1` 给地图逐字上色，`status_style/1` 在对手进入 hunt/raid 时把状态行变红。"
        "Web 前端仍是可选项（B 阶段之后）。\n",
    ),
]

I_EN = [
    (
        "| A3 | colour (ANSI) or web interface | 30-mark interface item | 1 / 5 |",
        "| **A3 \u2705** | colour (ANSI) or web interface | 30-mark interface item | done (colour) / 5 for the web UI |",
    ),
]


def apply(path, pairs):
    src = io.open(path, encoding='utf-8').read()
    for old, new in pairs:
        got = src.count(old)
        if got != 1:
            sys.exit('%s: anchor found %d times: %r' % (path, got, old[:70]))
        src = src.replace(old, new, 1)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(src)
    print('patched', path)


if __name__ == '__main__':
    apply('docs/ASSESSMENT.md', A_CN)
    apply('docs/ASSESSMENT.en.md', A_EN)
    apply('docs/IMPROVEMENTS.md', I_CN)
    apply('docs/IMPROVEMENTS.en.md', I_EN)
