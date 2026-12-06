"""A3 documentation for PROJECT.md / PROJECT.en.md (colour layer)."""
import io
import sys

CN = [
    (
        "| 有无动态事实、是否被正确管理 | 18 个 `dynamic` 谓词：`here/1`、`at/2`、`inventory/1`、`av_at/2`、`av_mode/2`、`av_holds/2`、`sealed/3`、`turns/1`、`energy/1`、`score/1`、`game_over/1`、`flag/1`、`plan/1`、`plan_ctx/1`、`plan_source/1`、`replans/1`、`turn_budget/1`、`log/1`；",
        "| 有无动态事实、是否被正确管理 | 24 个 `dynamic` 谓词：`here/1`、`at/2`、`inventory/1`、`av_at/2`、`av_mode/2`、`av_holds/2`、`sealed/3`、`turns/1`、`energy/1`、`score/1`、`game_over/1`、`flag/1`、`plan/1`、`plan_ctx/1`、`plan_source/1`、`replans/1`、`turn_budget/1`、`log/1`，以及 1.1.0 起的 `difficulty/1`、`power_cap/1`、`turn_limit/1`、`strike_limit/1`、`strikes/1`、`scenario/1`；",
    ),
    (
        "标 `@`/`W`/`S` 与 `x`（焊死轨道）；每回合状态行；`look.` 描述站台 | 满足 |",
        "标 `@`/`W`/`S` 与 `x`（焊死轨道）；1.2.0 起逐字着色（`paint/1` + `cell_style/2` + `esc_open/1`），"
        "对手进入 hunt/raid 时整条状态行变红（`status_style/1`），`colour(on/off).` 可开关；"
        "每回合状态行；`look.` 描述站台 | 满足 |",
    ),
    (
        "| v1.0 | 2026-12-06 | 通关验证、冒烟 5 项全过、transcript、报告、打包 |",
        "| v1.0 | 2026-12-06 | 通关验证、冒烟 5 项全过、transcript、报告、打包 |\n"
        "| v1.1.0 | 2026-12-07 | 难度三档（容错）、四套固定演示、`clear/2`、`challenge`、失手后 `warden_moves_on/1` |\n"
        "| v1.1.1 | 2026-12-07 | transcript 改成三段真实会话，五个 PDDL 动作全部可见 |\n"
        "| v1.2.0 | 2026-12-07 | 界面着色层（`hi/3`、`paint/1`、`status_style/1`），`colour(on/off).`、`LASTLOOP_COLOR` |\n"
        "| 已知问题 | — | 同一进程里中途重开会重新播种，可能整体错开一次随机事件（分数差 4 分左右）；"
        "全新启动的一局逐位可复现 |",
    ),
]

EN = [
    (
        "| interface | `map/0`, `look/0`, `status_edge/0`, `history/0` | the map is *drawn* on a 15×50 canvas with `edge_cells/4` + `place_label/5`, not hardcoded |",
        "| interface | `map/0`, `look/0`, `status_edge/0`, `history/0` | the map is *drawn* on a 15×50 canvas with `edge_cells/4` + `place_label/5`, not hardcoded; since 1.2.0 it is painted per character (`paint/1` + `cell_style/2` + `esc_open/1`) and the status line turns red while either car hunts (`status_style/1`) |",
    ),
    (
        "| 2026-12-07 | 1.1.0: difficulty tiers, four fixed demonstrations, `clear/2`, `challenge`, survivable seizures |",
        "| 2026-12-07 | 1.1.0: difficulty tiers, four fixed demonstrations, `clear/2`, `challenge`, survivable seizures |\n"
        "| 2026-12-07 | 1.1.1: three real sessions in the transcript, so all five PDDL actions are visible |\n"
        "| 2026-12-07 | 1.2.0: colour layer (`hi/3`, `paint/1`, `status_style/1`), `colour(on/off).`, `LASTLOOP_COLOR` |\n"
        "| — | known issue: restarting inside a session reseeds and can shift the run by one random event (a few points); a fresh session is bit-for-bit reproducible |",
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
    apply('docs/PROJECT.md', CN)
    apply('docs/PROJECT.en.md', EN)
