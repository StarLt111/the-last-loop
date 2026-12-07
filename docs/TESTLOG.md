# 冷机验证记录 / Cold-room test log

- 日期：2026-12-07
- 版本：`v1.8.0`（提交见文末）
- 环境：Windows 11 + MSYS bash；SWI-Prolog 9.2.9 x64；Python 3.12.16；pyperplan 2.1
- 脚本：`dev/c_stage.sh`（一条命令跑完 C1–C4，48 项断言，全绿才算通过）

```
bash dev/c_stage.sh     # 48 passed, 0 failed
```

## 1. 冒烟回归（C1）

| 编号 | 检查 | 结果 |
|---|---|---|
| S1 | `start.` 打印命令表、地图、状态行，无 warning/error | ✅ |
| S2 | 走一步、取件、丢弃、`inventory.`、`status.` 的重量与计数正确 | ✅ |
| S3 | 拿着保险丝不动 → 被抢走并带离 → `YOU LOSE` | ✅ |
| S4 | 去掉 `LASTLOOP_PYTHON` 与 `PATH` 里的 Python → 对手退化为 BFS，游戏仍可玩 | ✅ |
| S5 | 局中 `normal.` 重开 → 回到 l2、`[lamp]`、`power 28/28`、回合 1 | ✅ |
| — | 7 个种子跑同一胜利路线：4 胜 3 负（胜负取决于中途是否被 seize 打乱脚本） | ✅ |
| — | 四套固定演示：201 / 25 / 163 / 5，回合 9 / 9 / 12 / 24 | ✅ |
| — | `swipl -q tests/run_tests.pl`：37/37 通过 | ✅ |

### 本轮冒烟抓到的两个真问题

1. **状态行把电量上限当成负重量上限**：`[Turn 7/24 | power 23/28 | load 1/28 kg …]` —— 第 6 个参数传的是 `power_cap/1`，应为 `capacity/1`。已修（`lastloop.pl:1822` 增加 `capacity(Load_Cap)`），现在显示 `load 1/4 kg`。此 bug 自 A1 引入动态上限时就在，之前所有截图/transcript 里的 `load x/28 kg` 都是它。
2. **`LASTLOOP_BUILD` 传 MSYS 路径会静默回退**：`/tmp/...` 这种 POSIX 路径 Windows 版 SWI 不认，`build_dir/1` 探测失败后退回 `<game>/build` 并提示一次 —— 设计如此，但文档里没写"要传 Windows 路径"。已在 TESTLOG 记录，脚本改为 `cygpath -w`。

## 2. 冷机验证（C2）

把 5 个交付物复制到 `%TEMP%\jc4002-cold`（无中文、无空格），只带 `vendor/pyperplan`：

| 场景 | 期望 | 结果 |
|---|---|---|
| `env -u LASTLOOP_PYTHON -u LASTLOOP_VENDOR -u PYTHONPATH` + 直接 `start.` | 能开局 | ✅ 地图与状态行正常 |
| 同上，但设 `LASTLOOP_PYTHON`，跑 `start(win)` 全路线 | 201 分，且规划器真的跑过（耗时 > 0） | ✅ `SCORE: 201`，`Planner calls: 16 (1.36 s)` |
| 完全不设解释器、PATH 只剩系统目录 | 提示 `improvise`，游戏仍能打完 | ✅ |
| `LASTLOOP_BUILD=<Windows 路径>` | 产物写到指定目录，仓库目录保持干净 | ✅ 生成 10 个 problem + soln + `planner.log` |

结论：**换目录、换解释器、无规划器三种情况下游戏都能跑完一局**；评分表"Please ensure your program runs on different computers and / or operating systems"这一条有实测支撑。

## 3. 报告终检（C3）

| 项 | 要求 | 实际 |
|---|---|---|
| 正文字数 | ≤ 3000 | 2987（`make_report.py` 自动写入末行） |
| 页数 | — | 6 |
| 图 | ≥ 1 | 2（真实终端首屏 / 失败局收尾） |
| 表 | ≥ 1 | 2（五个动作 / 五次运行） |
| 摘要 | 不要 | 无 |
| 两端对齐 | 是 | 是（21 段 `JUSTIFY`） |
| 引用 | ACM | 5 条 |
| 必需内容 | 游戏名、简介、运行方法、Prolog 技术、Planner/PDDL 技术 | 17 项关键词全部命中 |

## 4. 打包（C4）

| 项 | 结果 |
|---|---|
| 文件名 | `JC4002-CS-Group-1.zip` ✅ 符合 `JC4002-[PROGRAMME]-Group-[GROUP_NO].zip` |
| 文件数 | 恰好 5 个 ✅ |
| `report.pdf` | `%PDF` 头 + `%%EOF` 尾，可打开 ✅ |
| `transcript.txt` | 含 `YOU WIN` ✅ |
| `lastloop.pl` | 含 `start :-` ✅ |
| `adversary_problem.pddl` | 与开局 `start/0` 写出的文件逐字节相同 ✅ |

## 5. 提交检查表（C5）

- [x] 5 个交付物齐全，命名符合要求
- [x] `start/0` 存在且开局打印全部命令
- [x] 无绝对路径，换目录可运行
- [x] 规划器缺失时游戏可玩
- [x] `transcript.txt` 是一局真实通关记录（三段会话、五个动作全覆盖）
- [x] 报告 ≤ 3000 词、两端对齐、无摘要、有图表与 ACM 引用
- [x] `git status` 干净、标签已推、release 已建

## English summary

`bash dev/c_stage.sh` runs 48 assertions and exits non-zero on any failure. This release:
smoke S1–S5 plus seven seeds and the four fixed demonstrations pass; a cold copy of the five
deliverables in `%TEMP%` wins a game with the vendored planner (201, 1.36 s of planning) and
stays playable with no interpreter at all; the report is 2987 words over six pages with two
figures and two tables; the zip is named correctly and holds exactly the five files.

Two real defects were found and fixed on the way: the status line printed the power cap as the
load capacity (`load 1/28 kg` instead of `load 1/4 kg`), and `LASTLOOP_BUILD` silently falls back
when it is given a POSIX path on Windows (the script now passes `cygpath -w`).
