# The Last Loop / 末班环线

A text adventure in SWI-Prolog whose two adversaries are driven by a STRIPS planner
(pyperplan) invoked from Prolog at run time.
一个用 SWI-Prolog 写的文字冒险游戏，两个对手由 Prolog 在运行时调用的 STRIPS 规划器
（pyperplan）驱动。

> **Coursework / 课程作业:** JC4002 Knowledge Representation — Group Assessment 2026/2027.
> Requirement-by-requirement notes: [`docs/PROJECT.md`](docs/PROJECT.md) ·
> 逐条对照课程要求：[`docs/PROJECT.md`](docs/PROJECT.md)

**语言 / Language:** 本页中英双语（English first, then 中文）·
其它文档：[`docs/`](docs/)（中文正文，英文版见 `*.en.md`）

---

![A coloured session](docs/images/session.png)

## English

### The game in one paragraph

23:47, the last loop of the night, and the substation has gone dark. You are the night
inspector, parked at the Old Foundry; the only spare fuse left is on the night-market
platform and it will not seat without the insulated wrench from the depot. Two
maintenance cars still run the loop: the Warden welds tracks shut and seizes vehicles,
the Scavenger wants the fuse for itself. Every move burns power, the car carries four
kilograms, and midnight closes the line after twenty-four turns. A seizure costs the fuse,
four units of power and a strike, so you can make a mistake and still win — the difficulty
decides how many strikes you get.

### Quick start

```bash
pip install pyperplan                  # or point LASTLOOP_VENDOR at a directory holding pyperplan/
export LASTLOOP_PYTHON=$(which python) # only if the planner is not on the default interpreter
swipl -f lastloop.pl -g start
```

Then type `map.`, `look.`, `drive(l3).`, `take(wrench).` …

Winning route (10 turns, 198 points, reproduces exactly):

```
clear(l2,l3). drive(l3). take(wrench). clear(l3,l1). drive(l1). clear(l1,l4).
drive(l4). drop(lamp). take(fuse). challenge. clear(l4,l5). drive(l5). restore.
```

The four fixed demonstrations: `start(win)` (win, 198), `start(lose)` (the Scavenger takes
the fuse, 25), `start(recover)` (survive a seizure and still win, 162), `start(deadline)`
(never leave the platform, 5). `easy.` / `normal.` / `hard.` change the tolerance.

Full instructions, command reference, demo scripts and troubleshooting:
[`docs/USAGE.en.md`](docs/USAGE.en.md).

### Layout

| Path | What it is |
|---|---|
| `lastloop.pl` | the game (entry point `start/0`) |
| `adversary_domain.pddl` | typed STRIPS domain, five actions |
| `adversary_problem.pddl` | baseline problem dumped at start-up |
| `transcript.txt` | a real, winning session |
| `report.pdf` / `report.docx` | the course report and its editable source |
| `docs/` | usage guide, project/compliance notes, improvement plan |
| `dev/` | development scripts (record the transcript, build the report, scan seeds) |
| `tests/` | `plunit` regression tests (`swipl -q tests/run_tests.pl`) |
| `tools/package_zip.py` | builds the `JC4002-...` submission zip |
| `build/` | runtime output: generated problems and the planner log (not tracked) |

### Tests

```
swipl -q tests/run_tests.pl
```

Twenty-four unit tests pin the knowledge base and the rules: the fresh world and
reset, the list inventory and its four-kilogram limit, movement and welded tracks,
the wrench, a weld cooling off, the win, the three ways to lose, the action
validator and the problem writer. No Python and no planner are needed; the script
exits non-zero on the first failure, so it can gate packaging.

### Requirements

SWI-Prolog 9.2.x and Python 3.10+ with pyperplan 2.1. Without the planner the game still
runs: the adversaries fall back to reactive BFS behaviour.

---

## 中文

### 一段话讲完这个游戏

23:47，末班车已过，变电所一片漆黑。你是夜班巡道员，车停在旧铸件厂（l2）；环线上
最后一枚备用保险丝放在夜市站台（l4），而它必须用停在车辆段（l3）的绝缘扳手才能装进
卡座。环线上还有两辆无人维护车：Warden 会焊死轨道、扣押车辆，Scavenger 想把保险丝
据为己有。每一次移动都耗电，车厢只能装 4 公斤，24 回合后线路关闭。被抓一次只是损失
保险丝、4 格电和一次失误额度——**允许失误，但额度由难度决定**。

### 快速开始

```bash
pip install pyperplan                  # 或把 LASTLOOP_VENDOR 指向含 pyperplan/ 的目录
export LASTLOOP_PYTHON=$(which python) # 只有规划器不在默认解释器里时才需要
swipl -f lastloop.pl -g start
```

然后输入 `map.`、`look.`、`drive(l3).`、`take(wrench).`……

必胜路线（10 回合、198 分、可稳定复现）：

```
clear(l2,l3). drive(l3). take(wrench). clear(l3,l1). drive(l1). clear(l1,l4).
drive(l4). drop(lamp). take(fuse). challenge. clear(l4,l5). drive(l5). restore.
```

四个固定演示：`start(win)`（胜，198 分）、`start(lose)`（保险丝被带走，25 分）、
`start(recover)`（被抢一次仍通关，162 分）、`start(deadline)`（原地不动超时，5 分）。
`easy.` / `normal.` / `hard.` 改变容错额度。

完整说明、命令表、演示脚本与排错：[`docs/USAGE.md`](docs/USAGE.md)。

### 目录

| 路径 | 说明 |
|---|---|
| `lastloop.pl` | 游戏本体（入口 `start/0`） |
| `adversary_domain.pddl` | 带类型的 STRIPS 域，5 个动作 |
| `adversary_problem.pddl` | 开局导出的基线问题文件 |
| `transcript.txt` | 一次真实通关记录 |
| `report.pdf` / `report.docx` | 课程报告及其可编辑源文件 |
| `docs/` | 使用文档、课程对照、改进计划 |
| `dev/` | 开发脚本（录 transcript、生成报告、扫描种子） |
| `tests/` | `plunit` 回归测试（`swipl -q tests/run_tests.pl`） |
| `tools/package_zip.py` | 生成 `JC4002-...` 提交用 zip |
| `build/` | 运行时产物：动态 problem 与规划器日志（不入库） |

### 测试

```
swipl -q tests/run_tests.pl
```

24 个单元测试把知识库和规则钉住：开局与 reset、列表库存与 4 kg 上限、移动与焊轨、
扳手、焊点到期、胜利、三种失败、动作校验器、problem 生成。不需要 Python，也不需要
规划器；有任一用例失败脚本就以非零码退出，可以直接当打包前的闸门。

### 依赖

SWI-Prolog 9.2.x，Python 3.10+ 与 pyperplan 2.1。没有规划器也能玩，只是两个对手会退化成
BFS 反应式行为。
