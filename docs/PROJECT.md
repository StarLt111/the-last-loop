# 项目文档 · The Last Loop
**语言 / Language:** 中文 · [English](PROJECT.en.md)


> 本文档回答两个问题：**课程要求我们做什么，我们做到了什么**（第 3–5 节的对照表），
> 以及 **现在还存在哪些差距**（第 6 节）。使用方法见 [`USAGE.md`](USAGE.md)。
>
> 版本：v1.0（初版完成并验证）　编写日期：2026-12-06　课程：JC4002 Knowledge Representation

---

## 1. 项目概况

| 项 | 内容 |
|---|---|
| 游戏名 | The Last Loop |
| 类型 | 单机回合制文字冒险 + PDDL 驱动对手 |
| 技术栈 | SWI-Prolog 9.2.9 + Python 3.12 + pyperplan 2.1（STRIPS） |
| 代码规模 | `lastloop.pl` 约 1400 行；PDDL 域 87 行；单局 8–21 回合 |
| 核心机制 | 动态事实 KB、列表库存与负重算术、回合电量经济、随机事件、ASCII 地图渲染、动态 problem 生成、计划校验/失效检测/重规划/备份计划/反应式兜底、双对手模式演化与联合规划 |
| 当前状态 | v1.8.0：4 种结局全部触发验证通过；37 个 `plunit` 用例、`dev/c_stage.sh` 48 项交付断言全绿；冷机（换目录/换解释器/无规划器）实测可跑；已打包 `JC4002-CS-Group-1.zip` |

**玩法一句话**：深夜末班环线上变电所断电，玩家要在 20 回合内带着扳手（l3）取回保险丝（l4）
并在 l5 恢复供电；Warden 会焊死轨道并抓人，Scavenger 会抢保险丝逃逸，两者都由 pyperplan 实时规划。

---

## 2. 交付物

| 文件 | 说明 | 状态 |
|---|---|---|
| `lastloop.pl` | 游戏源码，入口 `start/0` | ✅ |
| `adversary_domain.pddl` | 类型化 STRIPS 域，5 个动作 | ✅ |
| `adversary_problem.pddl` | 开局自动导出的基线 problem | ✅ |
| `transcript.txt` | 三段真实会话：9 回合通关（201 分）、被抓一次后通关（163 分）、失败局（25 分）；5 个 PDDL 动作全部被执行 | ✅ |
| `report.pdf` | 6 页 / 2868 词报告（docx 源同目录） | ✅ |
| `JC4002-CS-Group-1.zip` | 上述 5 个文件的打包（`tools/package_zip.py` 生成） | ✅ |

---

## 3. 对照表 A：交付与格式硬性要求

| # | 要求（原文要点） | 实现 | 状态 |
|---|---|---|---|
| A1 | 单个 ZIP，含报告、transcript、代码、PDDL | `tools/package_zip.py` 产出 `JC4002-CS-Group-N.zip`，恰含 5 个文件 | ✅ |
| A2 | 缺任一文件 0 分 | 5 个文件齐备且逐一验证可打开 | ✅ |
| A3 | ZIP 命名 `JC4002-[PROGRAMME]-Group-[GROUP_NO].zip` | 脚本参数化，默认 `CS` / `1` | ⚠️ 占位，见 G1 |
| A4 | 必须用 SWI-Prolog | 9.2.9 x64；未使用任何其他 Prolog 实现 | ✅ |
| A5 | 修改起始代码需有实质改动 | 重写为 1400 行独立实现，仅沿用起始代码的 `start/0` 入口风格与动态事实思路 | ✅ |
| A6 | 必须提供 `start/0`，开局打印可用命令 | `start/0`（`lastloop.pl:165`）先打印命令表再画地图 | ✅ |
| A7 | 程序要能在不同电脑/系统上跑 | 无绝对路径；规划器后端按 `PATH`/环境变量/`vendor/` 多路探测；缺规划器时降级 | ✅（详见 G4） |
| A8 | 用 pyperplan 或声明所用工具/版本/PDDL 版本 | pyperplan 2.1 + PDDL 1.2（STRIPS），报告第 2、4 节写明 | ✅ |
| A9 | （非评分表要求，自加）规则可回归验证 | `tests/test_lastloop.pl` 24 个 `plunit` 用例 + `tests/test_domain_sync.pl` 12 个一致性用例；`swipl -q tests/run_tests.pl` 退出码非零即失败 | ✅ |
| A14 | 提示符里敲 `start(recover).` 与命令行 `-g start(recover)` 必须是同一局 | `restart_into/1` 补上 `dump_baseline_problem(false)`：构建目标时巡逻目标会抽一条随机轨道，漏掉这一步两条入口就错开一个随机事件（163 分变成 167 分） | ✅ |
| A12 | 对手不该每局都一样 | `temper/2` 三种脾气决定 `goal_candidates/1` 的候选顺序；计划用尽时 `idle_sweep/1` 以 55% 概率扫线；两者都走全局随机流，固定种子仍可复现 | ✅ |
| A11 | 换机器 / 只读目录也要能跑（评分表硬条款） | `LASTLOOP_BUILD` 把动态 problem、`.soln`、`planner.log` 全部挪出源码树；`run.sh`/`run.cmd` 默认指到 `<temp>/lastloop-build`；目录不可用时提示一次并退回 `build/` | ✅ |
| A10 | 动作校验器与 PDDL 域不得各说各话 | `tests/pddl_domain.pl` 在测试时读 `adversary_domain.pddl`，每个世界枚举 130 个动作实例，断言 `legal/1 ⇔ 域前置条件`；五个世界（开局/玩家持保险丝/有焊点/Scavenger 持保险丝/对局结束） | ✅ |

---

## 4. 对照表 B：评分细则逐项

### 4.1 (a) Prolog and KB — 30 分

| 评分点（原文） | 实现与位置 | 自评 |
|---|---|---|
| 有无动态事实、是否被正确管理 | 24 个 `dynamic` 谓词：`here/1`、`at/2`、`inventory/1`、`av_at/2`、`av_mode/2`、`av_holds/2`、`sealed/3`、`turns/1`、`energy/1`、`score/1`、`game_over/1`、`flag/1`、`plan/1`、`plan_ctx/1`、`plan_source/1`、`replans/1`、`turn_budget/1`、`log/1`，以及 1.1.0 起的 `difficulty/1`、`power_cap/1`、`turn_limit/1`、`strike_limit/1`、`strikes/1`、`scenario/1`；`reset_state/0`（`lastloop.pl:106`）逐个 `retractall` 后重建初始世界，并重设随机种子 | 满足 |
| 胜负规则 | `game_over/1` 四态：`won` / `caught` / `fuse_lost` / `deadline`；`ending/1` 给叙事；`compute_score/1`（`lastloop.pl:1149`）按剩余电量与剩余回合计分 | 满足 |
| 复杂库存（列表操作） | `inventory/1` 存列表；`take` 用 `append/3`、`drop` 用 `select/3`、被抢时从列表中间删除；`inventory_weight/2`（`lastloop.pl:391`）用递归求和与 `capacity(4)` 比较 | 满足 |
| 随机性/不确定性 | `random_event/0`（`lastloop.pl:467`）：12% 信号故障焊死随机轨道 3 回合、12% 掉 1 电、8% 捡到 +2 电；Warden 巡逻目标 `random_member/2`；`seed/1` 可复现 | 满足 |
| 算术操作 | 电量扣减、负重求和与上限比较、焊接到期回合（`T+3`）、计分公式、回合上限比较 | 满足 |
| 界面表现（地图/位置信息） | `map/0`（`lastloop.pl:1162`）在 15×50 字符画布上用 `blank_canvas/3`、`edge_cells/4`、`place_label/5` 实时绘制双三角环线，标 `@`/`W`/`S` 与 `x`（焊死轨道）；1.2.0 起逐字着色（`paint/1` + `cell_style/2` + `esc_open/1`），对手进入 hunt/raid 时整条状态行变红（`status_style/1`），`colour(on/off).` 可开关；每回合状态行；`look.` 描述站台 | 满足 |

### 4.2 PDDL 对手 · (a) Plan Executions — 20 分

| 评分点 | 实现与位置 | 自评 |
|---|---|---|
| 实现了多少个 PDDL 动作 | 5 个：`cruise`、`cut-off`、`seize`、`pounce`、`extract`，类型化（`warden`/`scavenger` 子类型限制动作权限） | 5 个 |
| 是否都在游戏中被用到 | 已在对局中逐一触发并留有证据：`cruise`（每回合）、`cut-off`（焊轨）、`seize`（被抓结局）、`pounce`（抢走保险丝）、`extract`（带离结局） | 全部用到 |
| 动作合法性校验 | `legal/1`（`lastloop.pl:1017–1032`）与域前置条件一一对应；`execute_round/4`（`lastloop.pl:960`）逐步校验后才 `apply_action/2` | 满足 |
| 非法动作的处理策略 | 任一步非法 → 整轮标记 stale、丢弃计划、消耗预算重规划（`ensure_plan/0`，`lastloop.pl:921`） | 满足 |
| "无解"处理策略 | `goal_candidates/1`（`lastloop.pl:877`）三级降级：联合目标 → Warden 单目标 → Scavenger 单目标；仍失败则 `fallback_round/0`（`lastloop.pl:1044`）用 BFS（`lastloop.pl:1085`）反应式行动 | 满足 |

### 4.3 PDDL 对手 · (b) Plan Dynamics — 20 分

| 评分点 | 实现与位置 | 自评 |
|---|---|---|
| 对手随游戏演化、改变大计划 | `update_modes/0`（`lastloop.pl:444`）状态机：`patrol/forage` →（玩家拿起保险丝）`hunt/raid` →（保险丝被抢）`intercept/escape`；模式变化强制重规划，玩家可见提示 | 满足 |
| 多个不同的对手 | Warden（焊轨/抓捕，`cruise`+`cut-off`+`seize`）与 Scavenger（抢夺/带离，`cruise`+`pounce`+`extract`），目标、动作集、模式各不相同 | 满足 |
| 通过规划器生成的计划协作 | 联合 problem 一次求两车计划，动作交错执行；实录中出现 `cruise(w1,l5,l1), cruise(w1,l1,l4), cruise(s1,l3,l1), cruise(s1,l1,l4), seize(w1,p1,l4), pounce(s1,p1,l4)` 这类单靠一只车不成立、必须两车配合的 6 步计划 | 满足 |
| 计划失效检测 | `plan_valid/0`（`lastloop.pl:820`）：计划非空 + 保险丝归属未变 + 两模式未变 + 首步仍合法 | 满足 |
| 备份计划 | 同一回合内最多 2 次重规划（`turn_budget/1`），每次带三级目标降级 | 满足 |

### 4.4 Transcript — 5 分

`transcript.txt` 是真实运行输出的逐字记录，由 `dev/transcript_sessions.py` 跑出，非手写拼接。
文件含三段会话，覆盖全部 5 个 PDDL 动作：

| 会话 | 场景 | 结局 | 出现的动作 |
|---|---|---|---|
| 1 | `start(win)` 种子 1 | 9 回合通关，201 分 | `cruise` `cut_off`（焊轨 2 次） `pounce` |
| 2 | `start(recover)` 种子 4 | 被 Warden 抓一次（`Setback 1 of 2`）后仍通关，163 分 | `cruise` `cut_off` `seize` `pounce` |
| 3 | `start(lose)` 种子 2 | 保险丝被抢并被带离环线，25 分 | `cruise` `cut_off` `pounce` `extract` |

**达成**。

### 4.5 Report — 10 分

| 要求 | 状态 |
|---|---|
| 游戏名、一段简介、一段运行方法（含运行前参数） | ✅ 第 1、2 节 |
| 每项 Prolog 技术的说明（是什么、在哪、怎么实现） | ✅ 第 3 节（6 小节，均带谓词名与文件名） |
| 每项 Planner/PDDL 技术的说明 | ✅ 第 4 节（域、problem 生成、桥接、校验、失效与重规划、演化与协作） |
| ≤3000 词 + 词数统计 | ✅ 2868 词，文末标注 |
| 两端对齐、无摘要、有 section header | ✅ |
| 至少 1 图或表 | ✅ Figure 1 + Table 1 + Table 2 |
| ACM 引用格式 | ✅ 5 条，按作者字母序 |
| 有运行截图/界面图 | ✅ Figure 1 为游戏真实绘制的地图 |

### 4.6 Oral presentation — 15 分

| 要求 | 状态 |
|---|---|
| 10 分钟讲清动机、对手的复杂度 | ❌ 未准备，见 G6 |
| 现场演示赢一局 / 输一局 | ⚠️ 有现成脚本（`USAGE.md` 第 7 节），未排练过 |

---

## 5. 对照表 C：与计划书的一致性

| 计划书条目 | 计划 | 实际 | 差异 |
|---|---|---|---|
| 三条 D1 假设 | ① pyperplan 能跑通 starter problem；② Prolog 能捕获规划器 stdout / 解析动作列表；③ 动态 problem 能被同一 runner 接受 | ①②③ 全部验证通过；但③改用"每次写新文件名 + 运行前删 `.soln`"，比计划更稳 | 优于计划 |
| 接口冻结表（`write_problem/2`、`solve/2`、`legal/1`、`apply_action/2`、`plan_valid/0`、`replan/0`、`fallback/1`） | 全部实现 | 除 `fallback/1` 实现为 `fallback_round/0` 外其余同名同签名 | 小差异，报告已如实描述 |
| 5 条冒烟 S1–S5 | 全过 | 全过（载入/移动取物/被抓/无规划器/reset 清洁） | 一致 |
| Core C1–C12 | 12 项 | 12 项全部落地 | 一致 |
| 1 胜 3 负、3 分钟内可复现 | 是 | 是（赢局 ~90 s 含规划） | 一致 |
| 对手每回合最多推进 1 步 | 是 | `execute_round/4` 按 actor 去重，每车每回合 1 步 | 一致 |

---

## 5b. 交付验证（C 阶段）

`bash dev/c_stage.sh` 一次跑完 48 项断言（冒烟 S1–S5、7 个种子、四套固定演示、37 个单测、
冷机副本、报告、ZIP），全绿；明细见 `docs/TESTLOG.md`。本轮抓到并修掉两个真问题：

1. 状态行把 `power_cap/1` 当成负重上限（`load 1/28 kg`），已改为 `capacity/1`；
2. `LASTLOOP_BUILD` 在 Windows 上收到 MSYS 路径会静默回退，文档已注明要写 Windows 原生路径。

## 6. 差距清单（G）

> 优先级：P0 影响评分、P1 影响答辩/可维护性、P2 锦上添花。

| 编号 | 差距 | 影响 | 优先级 | 处理计划 |
|---|---|---|---|---|
| G1 | ZIP 名与报告封面中的 programme（`CS`）、组号（`1`）是占位 | 直接违反命名要求 | P0 | 提交前用 `python tools/package_zip.py --programme AI --group 7` 重打包 |
| G2 | 单人完成"四人组"作业，报告里没有分工说明 | 与"Group of four"表述不符，可能被追问 | P0 | 若确为小组提交，补一节分工表；若个人提交则保持现状并在答辩时说明 |
| G3 | 报告 2998 词，距 3000 上限仅 **2 词** | 再补一句话就会超限 | P0 | 任何正文改动必须同时删掉等量文字；改完跑 `dev/make_report.py` 看词数 |
| G4 | `vendor/` 方案依赖本机目录结构；评卷机器上若没装 pyperplan 会退化为无规划模式 | 最坏情况下 40 分规划相关得分受影响 | P1 | 交付说明里写清 `pip install pyperplan`（`USAGE.md` 2.4 已写）；必要时把 `vendor/pyperplan` 一并附在 ZIP 外单独提供 |
| G5 | PDDL 前置条件与 Prolog `legal/1` 是两份独立描述 | 改一处忘另一处会导致计划被误判非法 | P1 | v1.1 计划：从域文件解析前置条件生成校验器，或改为"规划器只提议、解释器单点裁决" |
| G6 | 口头演示（15 分）零准备：无 slides、无排练 | 直接丢分 | P0 | 按 `USAGE.md` 第 7 节写 10 分钟提纲：动机 1 min → 架构图 2 min → 现场赢局 3 min → 现场输局 1.5 min → 规划器/演化讲解 2 min → Q&A |
| G7 | —（1.1.1 已关闭：`transcript.txt` 第三段会话里 `extract` 真被执行，5 个动作全部可见） | — | 已关闭 | 见 `IMPROVEMENTS.md` A2 |
| G8 | —（1.1.0 已解决：`difficulty_setting/5` 提供三档容错，`normal` 允许 2 次失误） | — | 已关闭 | 见 `IMPROVEMENTS.md` A1 |
| G9 | 无 GUI / Web 界面（只有 ASCII） | 计划书列为加分项，不做也不扣分 | P2 | 后续可用 SWI 的 `library(http/http_server)` 包一层 |
| G10 | 无自动化测试框架，只有脚本化冒烟 | 回归靠人眼 | P2 | 把 `dev/` 下的输入脚本改写为 `plunit` 单元测试 |
| G11 ✅ | `build/` 目录在运行时写入游戏目录 | **已关闭（1.5.0）**：`LASTLOOP_BUILD` 可指定任意可写目录，`run.sh`/`run.cmd` 默认用临时目录 | — | 无 |
| G12 | 未做学习组件（计划书允许不做） | — | — | 不做 |

> 上述差距的**排期、工时、验收标准与降级路线**见 [`PLAN.md`](PLAN.md)（任务 T01–T12，里程碑 M1–M4）。

---

## 7. 自评预估

> ⚠️ 本节为开发自评，偏乐观。**以 [`ASSESSMENT.md`](ASSESSMENT.md) 的逐条复核为准**
> （按评分表原文复核，估计 70–76 分，oral 准备后可到 81–89）。

| 项 | 满分 | 自评 | 依据 |
|---|---|---|---|
| (a) Prolog and KB | 30 | 27–30 | 动态事实、4 结局、列表库存+负重、随机事件、算术、实时 ASCII 地图全部具备 |
| Plan Executions | 20 | 18–20 | 5 动作全用到、双重校验、三级降级 + BFS 兜底 |
| Plan Dynamics | 20 | 18–20 | 模式演化、双对手、联合计划协作、失效检测 |
| Transcript | 5 | 5 | 三段真实会话，5 个动作全覆盖 |
| Report | 10 | 8–9 | 结构完整、有图有表、词数与格式合规；未覆盖分工说明 |
| Oral | 15 | 待定 | 未准备（G6） |
| **合计** | **100** | **76–84（不含 oral 表现加成）** | |

---

## 8. 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| v0.1 | 2026-12-06 | D1 环境打通：SWI-Prolog 9.2.9 便携版、pyperplan 2.1、starter problem 跑通 |
| v0.2 | 2026-12-06 | 世界模型、动态 KB、回合经济、地图绘制 |
| v0.3 | 2026-12-06 | PDDL 域与 problem 动态生成、规划器桥接、s-表达式解析 |
| v0.4 | 2026-12-06 | 计划执行与校验、失效检测、重规划、三级备份目标、BFS 兜底 |
| v0.5 | 2026-12-06 | 模式演化、双对手协作、4 种结局、计分 |
| v1.0 | 2026-12-06 | 通关验证、冒烟 5 项全过、transcript、报告、打包 |
| v1.1.0 | 2026-12-07 | 难度三档（容错）、四套固定演示、`clear/2`、`challenge`、失手后 `warden_moves_on/1` |
| v1.1.1 | 2026-12-07 | transcript 改成三段真实会话，五个 PDDL 动作全部可见 |
| v1.2.0 | 2026-12-07 | 界面着色层（`hi/3`、`paint/1`、`status_style/1`），`colour(on/off).`、`LASTLOOP_COLOR` |
| 已知问题 | — | 同一进程里中途重开会重新播种，可能整体错开一次随机事件（分数差 4 分左右）；全新启动的一局逐位可复现 |
