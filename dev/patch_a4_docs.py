"""A4: document the unit test suite (bilingual).

Every anchor must appear exactly once; the script exits if one does not, so a
half-applied patch is impossible.
"""
import io
import os
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EDITS = []


def edit(path, old, new):
    EDITS.append((path, old, new))


# ---------------------------------------------------------------- README

edit(
    'README.md',
    "### Requirements\n\nSWI-Prolog 9.2.x and Python 3.10+ with pyperplan 2.1.",
    "### Tests\n\n```\nswipl -q tests/run_tests.pl\n```\n\n"
    "Twenty-four unit tests pin the knowledge base and the rules: the fresh world and\n"
    "reset, the list inventory and its four-kilogram limit, movement and welded tracks,\n"
    "the wrench, a weld cooling off, the win, the three ways to lose, the action\n"
    "validator and the problem writer. No Python and no planner are needed; the script\n"
    "exits non-zero on the first failure, so it can gate packaging.\n\n"
    "### Requirements\n\nSWI-Prolog 9.2.x and Python 3.10+ with pyperplan 2.1.",
)

edit(
    'README.md',
    "| `tools/package_zip.py` | builds the `JC4002-...` submission zip |",
    "| `tests/` | `plunit` regression tests (`swipl -q tests/run_tests.pl`) |\n"
    "| `tools/package_zip.py` | builds the `JC4002-...` submission zip |",
)

edit(
    'README.md',
    "### 依赖\n\nSWI-Prolog 9.2.x，Python 3.10+ 与 pyperplan 2.1。",
    "### 测试\n\n```\nswipl -q tests/run_tests.pl\n```\n\n"
    "24 个单元测试把知识库和规则钉住：开局与 reset、列表库存与 4 kg 上限、移动与焊轨、\n"
    "扳手、焊点到期、胜利、三种失败、动作校验器、problem 生成。不需要 Python，也不需要\n"
    "规划器；有任一用例失败脚本就以非零码退出，可以直接当打包前的闸门。\n\n"
    "### 依赖\n\nSWI-Prolog 9.2.x，Python 3.10+ 与 pyperplan 2.1。",
)

edit(
    'README.md',
    "| `tools/package_zip.py` | 生成 `JC4002-...` 提交用 zip |",
    "| `tests/` | `plunit` 回归测试（`swipl -q tests/run_tests.pl`） |\n"
    "| `tools/package_zip.py` | 生成 `JC4002-...` 提交用 zip |",
)

# ---------------------------------------------------------------- USAGE

edit(
    'docs/USAGE.md',
    "## 11. 目录结构",
    """## 10.5 单元测试

改完规则先跑一遍，比重新打通关快得多：

```bash
cd TheLastLoop
../swipl/bin/swipl.exe -q tests/run_tests.pl     # 或：swipl -q tests/run_tests.pl
```

24 个用例分五组：

| 组 | 覆盖内容 |
|---|---|
| `world` | 开局事实、`reset_state` 是否干净、三档难度的电量/回合/容错、场景固定种子 |
| `inventory` | 取放物品改列表、4 kg 上限拒收且不扣电、保险丝被 `pounce` 从列表中间抠走 |
| `movement` | `drive` 扣 2 电、无轨/焊轨拒动、`clear` 用扳手切焊点、焊点到期自动消失 |
| `endings` | `restore` 缺扳手失败、成功即 `game_over(won)`、被抓扣一次容错、容错用尽即失败、超时失败 |
| `planner_side` | `legal/1` 拒绝过时动作、`extract` 需要保险丝、五动作目标、problem 文件内容、同种子重放一致 |

不需要 Python 与 pyperplan，整套跑完不到 0.2 秒；用例失败时进程返回非零，可以当打包闸门：

```bash
swipl -q tests/run_tests.pl && python tools/package_zip.py
```

写用例时注意：plunit 把测试体编译进 unit 自己的模块，**直接 `assertz` 会写进那个模块**，
`lastloop.pl` 里的规则看不到。测试文件里所有改数据库的地方都写成 `user:assertz(...)` /
`user:retract(...)`。

## 11. 目录结构""",
)

edit(
    'docs/USAGE.en.md',
    "## 11. Files",
    """## 10.5 Unit tests

Run these after touching a rule; it is much faster than replaying a whole run.

```bash
cd TheLastLoop
swipl -q tests/run_tests.pl
```

Twenty-four tests in five blocks: `world` (fresh facts, a clean `reset_state/0`, the three
difficulty settings, scenario seeds), `inventory` (the list, the four-kilogram refusal that
costs no power, the fuse being pulled out of the middle), `movement` (two power per drive,
refused tracks, `clear` with the wrench, a weld expiring), `endings` (the win, the three
losses, the strike budget), and `planner_side` (`legal/1` rejecting a stale step, the goal
set, the generated problem, same-seed replay). No Python and no planner are involved, the
suite finishes in under 0.2 s, and the process exits non-zero on failure:

```bash
swipl -q tests/run_tests.pl && python tools/package_zip.py
```

Note when writing new tests: plunit compiles test bodies into the unit's own module, so a
bare `assertz` lands there and the game's predicates never see it. Everything that touches
the database is written `user:assertz(...)` / `user:retract(...)`.

## 11. Files""",
)

# ---------------------------------------------------------------- CHANGELOG

edit(
    'CHANGELOG.md',
    "## [Unreleased]",
    """## [Unreleased]

## [1.3.0] - 2026-12-07

### Added / 新增

- `tests/test_lastloop.pl`: 24 `plunit` tests over the knowledge base and the rules
  (world, inventory, movement, endings, planner-facing predicates), plus
  `tests/run_tests.pl`, which exits non-zero when anything fails.
  / `tests/test_lastloop.pl`：24 个 `plunit` 用例，覆盖知识库与规则；`tests/run_tests.pl`
  在有失败时返回非零，可直接当打包闸门。

### Changed / 变更

- README, `docs/USAGE*.md` and this file document how to run the suite.
  / README、`docs/USAGE*.md` 与本文件补充了测试的运行方式。""",
)

# ---------------------------------------------------------------- PROJECT

edit(
    'docs/PROJECT.md',
    "| `tools/package_zip.py` | 生成 `JC4002-...` 提交 zip |",
    "| `tests/` | `plunit` 回归测试（24 用例，`swipl -q tests/run_tests.pl`） |\n"
    "| `tools/package_zip.py` | 生成 `JC4002-...` 提交 zip |",
)

edit(
    'docs/PROJECT.en.md',
    "| `tools/package_zip.py` | builds the `JC4002-...` submission zip |",
    "| `tests/` | `plunit` regression tests (24 cases, `swipl -q tests/run_tests.pl`) |\n"
    "| `tools/package_zip.py` | builds the `JC4002-...` submission zip |",
)


def main():
    missing = 0
    for rel, old, new in EDITS:
        path = os.path.join(GAME, rel)
        with io.open(path, encoding='utf-8') as handle:
            text = handle.read()
        count = text.count(old)
        if count != 1:
            print('MISS %-24s (found %d): %s' % (rel, count, old.splitlines()[0][:60]))
            missing += 1
            continue
        with io.open(path, 'w', encoding='utf-8', newline='\n') as handle:
            handle.write(text.replace(old, new))
        print('patched %s' % rel)
    sys.exit(1 if missing else 0)


if __name__ == '__main__':
    main()
