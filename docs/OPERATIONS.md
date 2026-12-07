# 操作指南 · The Last Loop

> 这份文件是**逐条操作手册**：每个命令怎么打、能不能用、耗什么、会看到什么、失败时是哪一句。
> 安装、启动、目录结构、排错总表请看 [`USAGE.md`](USAGE.md)；玩法设计看 [`PROJECT.md`](PROJECT.md)；
> 验证记录看 [`TESTLOG.md`](TESTLOG.md)。

- 版本：v1.8.0
- 测试环境：SWI-Prolog 9.2.9（x64，Windows 11）、Python 3.12.16、pyperplan 2.1
- 一局长度：9–24 回合；每回合 pyperplan 调用 0.3–0.6 s

---

## 1. 启动（30 秒版）

```bash
cd <五个文件所在目录>
python -m pip install pyperplan          # 仅第一次；装了 SWI 之外只需这一条
swipl -f lastloop.pl -g start
```

如果 `swipl` 找不到装了 pyperplan 的解释器：

```bash
set LASTLOOP_PYTHON=C:\Python312\python.exe      # cmd
export LASTLOOP_PYTHON=/usr/bin/python3          # bash / zsh
```

仓库里还有两个启动脚本（会把运行产物放到临时目录，不写源码目录）：

```bash
run.cmd          # Windows
./run.sh         # bash
```

看到标题、命令表、地图和 `>` 就说明成功了。想重开：游戏结束后会回到 `?-`，输 `start.`；
想彻底退出：`quit.` 回到 `?-`，再输 `halt.`。

---

## 2. 输入规则

| 规则 | 说明 |
|---|---|
| 命令以**句点**结尾 | `drive(l3).` 对，`drive(l3)` 会报语法错 |
| 括号里是站点或物品的**原子名** | `drive(l3).` `take(wrench).` `drop(lamp).` `clear(l1,l4).` |
| 不带括号的单词也是命令 | `look.` `map.` `status.` `wait.` `restore.` `challenge.` `quit.` `help.` |
| 小写 | `Drive(l3).` 会被当成未知命令 |
| 一次一条 | 打完回车，等游戏输出完再打下一条 |
| 出错不扣回合 | 被拒绝的命令（没电、没物品、路不通）只打印一句原因，回合不推进 |
| 大小写与空格 | 括号内不能有空格：`clear(l1, l4).` 也接受（`term_string` 解析），但 `clear( l1 , l4 ).` 不建议 |

---

## 3. 屏幕元素

### 3.1 开局命令表

```
COMMANDS (a free command does not use up a turn)
drive(S).      drive one track to station S     [turn, 2 power]
...
  A seizure is survivable: you are towed to l1, the fuse is left on
  the last platform, and four units of power are gone.  Use your last
  setback, or let the fuse leave the loop, and the run is over.
Stations: l1 Central Junction, l2 Old Foundry, l3 Rolling Stock Depot,
l4 Night Market, l5 Substation.  Tracks are one-way.
```

方括号里的 `[turn, 2 power]` 就是代价；`[free]` 表示不耗回合。

### 3.2 地图

```
        [l2] @                 -[l4]
          |  ---           ---  |
          ---  ---     ---  ---
              ---[l1] W---
        [l3]  S                -[l5]
```

- 两个三角环共用 `l1`，**全部单向**：`l1→l2→l3→l1` 与 `l1→l4→l5→l1`
- `@` 玩家、`W` Warden、`S` Scavenger，标记贴在站点标签右侧
- `xxx` 表示被焊死的轨道；图例最后一行会写 `@ you   W Warden   S Scavenger   xxx welded / closed track`

### 3.3 状态行

```
[Turn 3/24 | power 21/28 | load 2/4 kg | at l1 | Warden hunt@l4 | Scavenger raid@l4 | setbacks 0/2]
```

| 字段 | 含义 |
|---|---|
| `Turn 3/24` | 当前回合 / 上限（easy 30、normal 24、hard 20） |
| `power 21/28` | 剩余电量 / 上限（easy 32、normal 28、hard 16） |
| `load 2/4 kg` | 负重 / 上限（固定 4 kg） |
| `at l1` | 玩家所在站 |
| `Warden hunt@l4` | 车的**计划模式** + 位置。`patrol` 巡逻、`forage` 找保险丝、`hunt` 追人、`raid` 抢保险丝、`intercept` 拦截、`escape` 带保险丝跑 |
| `setbacks 0/2` | 已用容错 / 上限 |

整行在任一台车进入 `hunt/raid/intercept/escape` 时变红（开颜色时）。

### 3.4 其它输出

| 前缀/形态 | 含义 |
|---|---|
| `[plan] 3 step(s), planned in 0.31 s for sealed(l1,l4): [cruise(w1,l1,l2), …]` | pyperplan 刚算出的联合计划 |
| `The joint plan is stale; the world no longer matches its assumptions.` | 计划前提被打破，准备重规划 |
| `The planner cannot solve any of the goals in this world; the adversaries improvise.` | 无解或找不到规划器，对手退化为 BFS |
| `Tempers: Warden methodical, Scavenger patient.` | `status.` 才会打印的两车"脾气" |
| `You leave the loop to the two machines. …` | 开局/重开/退出时的一句氛围文本 |

---

## 4. 命令总表

### 4.1 免回合

| 命令 | 作用 |
|---|---|
| `look.` | 当前站点的轨道、物品、在场车辆、随身物品、模式 |
| `map.` | 重画地图（焊接状态实时反映） |
| `status.` | 状态行 + 当前计划 + 两车脾气 |
| `inventory.` | 逐件列出负重与合计 |
| `history.` | 回放事件日志 |
| `help.` / `commands.` | 再打一遍命令表 |
| `seed(N).` | 把随机种子固定成 N（演示前用） |
| `easy.` `normal.` `hard.` | 按该难度重开 |
| `start(Tag).` | 按难度或场景重开，见 §7 |
| `demo(win).` `demo(lose).` `demo(deadline).` `demo(recover).` | 重开成固定演示场景 |
| `colour(on).` `colour(off).` `color(on).` `color(off).` | 开关 ANSI 颜色 |
| `quit.` | 放弃当前对局，回到 `?-` |

### 4.2 耗一回合

| 命令 | 耗电 | 前提 | 成功时 |
|---|---|---|---|
| `drive(S).`（也可写 `go(S).` 或直接 `S.`，如 `l3.`） | 2 | 存在 `当前站→S` 的轨道、未被焊死、电量 ≥ 2 | 移动一格，触发到达描写 |
| `take(I).` | 1 | 物品在本站、负重不超 4 kg、电量 ≥ 1 | 加入背包 |
| `drop(I).` | 1 | 背包里有该物品、电量 ≥ 1 | 放回本站平台 |
| `use(battery).` | 0 | 背包里有 `battery` | 电量 +4（不超过上限） |
| `clear(A,B).` | 2 | 站在 A、该轨道**确实**被焊死、背包含 `wrench`、电量 ≥ 2 | 焊点消失 |
| `challenge.` | 2 | 同站有车**正持着**保险丝、负重放得下、电量 ≥ 2 | 保险丝抢回，该车被赶到随机一条未封出站轨 |
| `restore.` | 1 | 在 `l5`、背包同时有 `fuse` 与 `wrench`、电量 ≥ 1 | **通关** |
| `wait.` | 0 | 无 | 空过一回合 |

> `clear(A,B).` 的妙处：焊点不在时它只打印 `The track l1 -> l4 is not welded.` 并**失败**，
> 因此既不扣电也不耗回合——脚本里可以无脑把三条主干道都试一遍。

---

## 5. 逐条详解（含失败信息）

### 5.1 `drive(S).`

失败时看到的原句：

| 输出 | 原因 |
|---|---|
| `No track runs from l2 to l4; the loop is one-way.` | 没有这条轨道（环线单向，不能倒着开） |
| `The track l1 -> l4 is welded shut.  You must wait it out.` | 被 Warden 焊死；等焊点到期，或用 `clear(l1,l4).` 切掉 |
| `Not enough power left in the traction battery to move.` | 电量 < 2（只能 `wait.` 等超时或 `use(battery).`） |
| `You are already there.` | 目标就是当前站 |

### 5.2 `take(I).`

| 输出 | 原因 |
|---|---|
| `There is no such item (foo).` | 物品名拼错，只有 `lamp` `wrench` `fuse` `battery` |
| `There is no fuse here.  Perhaps it was already taken.` | 该物品不在本站（或已被对手拿走） |
| `The insulated wrench weighs 2 kg; you already carry 3 kg and can take 1.` + `Drop something first.` | 负重会超过 4 kg |
| `Not enough power to work the loading arm.` | 电量 < 1 |
| `Taken: ceramic fuse (2 kg).  Load 4/4 kg.` | 成功；拿保险丝时还会追加 `The fuse is live.  The Warden has seen it.` |

### 5.3 `drop(I).`

| 输出 | 原因 |
|---|---|
| `You are not carrying a fuse.` | 背包里没有 |
| `Dropped: hand lamp (1 kg).  Load 1/4 kg.` | 成功 |

### 5.4 `use(battery).`

| 输出 | 原因 |
|---|---|
| `You have no spare battery.` | 背包里没有电池（`l1` 与 `l3` 各有一块） |
| `You plug in the spare battery: power 21 -> 25.` | 成功，+4 电，耗 0 回合 |

### 5.5 `clear(A,B).`

| 输出 | 原因 |
|---|---|
| `You are at l2, not at l1.` | 人不在 A 站 |
| `The track l2 -> l3 is not welded.` | 那里没焊点（**免费**，不扣回合） |
| `You need the insulated wrench to cut a weld.` | 背包含 `wrench` 才行 |
| `Not enough power to run the cutter.` | 电量 < 2 |
| `You cut the weld off l1 -> l4 with the insulated wrench.` | 成功 |

### 5.6 `challenge.`

| 输出 | 原因 |
|---|---|
| `No car here is holding the fuse.` | 同站没有车持着保险丝（**免费**） |
| `You have no room for the fuse (3/4 kg).  Drop something first.` | 背包放不下 2 kg |
| `Not enough power to chase it down.` | 电量 < 2 |
| `You ram Scavenger and wrench the fuse back out of its cradle.` | 成功；随后 `Scavenger scuttles away to l3.` |

### 5.7 `restore.`

| 输出 | 原因 |
|---|---|
| `The substation is at l5.  This is not it.` | 不在 `l5` |
| `You cannot restore power without the ceramic fuse.` | 背包没有 `fuse` |
| `The fuse terminals are rusted solid; you need the insulated wrench.` | 背包没有 `wrench` |
| `Not enough power to work the breaker.` | 电量 < 1 |

成功就结束对局：

```
  The fuse seats with a click.  The substation hums, and every
  lamp on the loop comes back on at once.  The last loop is alive.
  YOU WIN.  Power restored to the last loop.
```

### 5.8 免回合命令的行为细节

| 命令 | 细节 |
|---|---|
| `look.` | 列出 `Open tracks`、平台物品、在场车辆及其模式、随身物品、难度与容错次数 |
| `status.` | 除状态行外还打印 `[plan]` 摘要与 `Tempers: …` |
| `history.` | 把本局事件日志按顺序重放 |
| `seed(N).` | `seed(abc).` → `seed(N): N must be an integer.`；等价于重新播种，之后的事件序列可复现 |
| `colour(on/off).` | 管道/重定向时默认关闭；`LASTLOOP_COLOR=1` 可强制（见 §9） |
| 未知命令 | `Unknown command: frobnicate` + `Try: help.` |

---

## 6. 一回合里发生了什么

```
你输入一条计回合命令
  → 校验与结算（扣电、改背包/位置、写事件日志）
  → advance_turn/0：
       turns + 1
       → 到期的焊点消失（焊点寿命 3 回合）
       → 按"保险丝在谁手里"重算两台车的模式（patrol/forage → hunt/raid → intercept/escape）
       → 重置本回合重规划预算（每回合最多 2 次）
       → 检查回合上限 → 超时判负
       → 对手阶段：按联合计划交错执行，每车每回合最多 1 步
       → 随机事件（见下）
       → 打印状态行
```

**随机事件**（每回合抽一次 `random_float`）：

| 概率区间 | 事件 |
|---|---|
| `p < 0.12` | 信号故障：随机焊死一条开放轨道 3 回合 |
| `p < 0.24` | 轨道碎屑：损失 1 电 |
| `p < 0.32` | 捡到旧电池：+2 电 |
| 其余 | 无事 |

**对手的"脾气"**（开局各抽一个，`status.` 可见）：`bold` 优先联合计划、`patient` 优先对方目标、
`methodical` 优先自己的目标。计划用尽时，55% 概率开往相邻的开放站点"扫线"。

---

## 7. 结局、分数与难度

### 7.1 四种结局

| 结局 | 触发条件 | 文案 |
|---|---|---|
| `won` | 在 `l5` 用 `restore.` 装上保险丝 | `YOU WIN.  Power restored to the last loop.` |
| `caught` | 容错次数用尽后又被 `seize` | `The Warden clamps onto your car, and the loop goes dark with you still inside it.` |
| `fuse_lost` | Scavenger 带保险丝在 `l5` 执行 `extract` 离场 | `The Scavenger takes the fuse off the loop, and the substation will stay cold until morning.` |
| `deadline` | 回合数超过上限 | `The clock passes midnight: the loop is closed, the power is still down, and your car is towed at dawn.` |

### 7.2 一次"被抓"（容错）会发生什么

```
  The Warden clamps onto your car at l4.
  The fuse is knocked loose and stays on the platform at l4.
  You are towed to l1 and let go with a warning.
  Setback 1 of 2 survived (1 left).  Power 14 -> 10.
```

保险丝掉回被撞的那一站、人回 `l1`、扣 4 电，然后 Warden 挪走避免蹲守。次数用尽再被抓即判负。

### 7.3 分数

| 结局 | 分数 |
|---|---|
| 胜 | `100 + 4×剩余电量 + 3×(回合上限 − 已用回合) − 5×已用容错` |
| `fuse_lost` | 25 |
| `caught` | 15 |
| `deadline` | 5 |

参考值：赢局 201（9 回合、剩 14 电）、被抓一次后翻盘 163、输 25、超时 5。

### 7.4 难度与场景

| Tag | 电量上限 | 起始电量 | 回合上限 | 容错次数 |
|---|---|---|---|---|
| `easy` | 32 | 32 | 30 | 3 |
| `normal` | 28 | 28 | 24 | 2 |
| `hard` | 16 | 16 | 20 | 0 |

| 场景 Tag | 种子 | 用途 |
|---|---|---|
| `win` | 1 | 固定必胜路线（201 分） |
| `lose` | 2 | 拿上保险丝原地不动 → 被抢走（25 分） |
| `recover` | 4 | 先被抓一次再翻盘（163 分） |
| `deadline` | 6 | 一直 `wait.` → 超时（5 分） |

用法：`start(win).`、`demo(recover).`，或在启动时就选：`swipl -f lastloop.pl -g "start(lose)"`。

---

## 8. 四段演示脚本（可直接照打）

### 8.1 赢（约 1 分钟，201 分）

```
clear(l2,l3).
drive(l3).
take(wrench).
clear(l3,l1).
drive(l1).
clear(l1,l4).
drive(l4).
drop(lamp).
take(fuse).
challenge.
clear(l4,l5).
drive(l5).
restore.
```

### 8.2 输（25 分）

```
start(lose).
drive(l3).
take(wrench).
clear(l3,l1).
drive(l1).
clear(l1,l4).
drive(l4).
drop(lamp).
take(fuse).
wait.
wait.
wait.
wait.
wait.
wait.
```

### 8.3 容错翻盘（163 分）

先 `start(recover).`，照 8.1 打到第 11 行（`clear(l4,l5).`）后加两拍 `wait.`，被抓后：

```
clear(l1,l4).
drive(l4).
take(fuse).
challenge.
clear(l4,l5).
drive(l5).
restore.
```

### 8.4 超时（5 分）

`start(deadline).` 之后连打 30 次 `wait.`。

### 8.5 存成文件一次跑完

```bash
{ echo 'seed(7).'; cat demo.txt; } | swipl -q -f lastloop.pl -g start -t halt
```

`-t halt` 让脚本跑完自动退出；不加会停在 `?-`。

---

## 9. 颜色

| 环境 | 默认 |
|---|---|
| Windows Terminal / VS Code / mintty / macOS Terminal / 任何真终端 | 开 |
| 普通 `cmd.exe`、管道、重定向到文件 | 关（普通 cmd 不解析 ANSI） |
| 想强制开 | `set LASTLOOP_COLOR=1`（或 `export LASTLOOP_COLOR=1`） |
| 想强制关 | `set LASTLOOP_COLOR=0`，或局内 `colour(off).` |

配色：标题青色、`@` 绿、`W` 红、`S` 品红、焊点黄、轨道暗灰、状态行在有车追你时变红。

---

## 10. 运行产物放哪

| 变量 | 默认 | 说明 |
|---|---|---|
| `LASTLOOP_BUILD` | `<游戏目录>/build` | 生成的 `problem_N.pddl`、`*.soln`、`planner.log` |
| `LASTLOOP_PYTHON` | 依次尝试 `pyperplan`→`python`→`py` | 装了 pyperplan 的解释器 |
| `LASTLOOP_VENDOR` | 向上 4 级找 `vendor/` | pyperplan 的源码目录 |
| `LASTLOOP_COLOR` | 自动 | `0` / `1` |

> Windows 上 `LASTLOOP_BUILD` 要写**原生路径**（`D:/llbuild`）；写 MSYS 的 `/tmp/...`
> 会被判定不可用，游戏提示一次后回退到 `build/`。

---

## 11. 排错

| 现象 | 处理 |
|---|---|
| 每回合都出现 `The planner cannot solve any of the goals … improvised` | 没找到 pyperplan：`pip install pyperplan`，或设 `LASTLOOP_PYTHON` |
| 开局卡 1–2 秒 | 正常：每次重规划 0.3–0.6 s |
| `Unknown command` | 少写句点、大小写不对、命令名打错（`help.` 看列表） |
| `You cannot …` 类拒绝 | 看 §5 对应表格；被拒绝的命令不耗回合 |
| 卡住不动 | 电量为 0 时只能 `wait.` 或 `use(battery).`，否则等超时 |
| 颜色乱码 | `colour(off).` 或 `set LASTLOOP_COLOR=0` |
| 想看规划器为什么失败 | `build/planner.log`（或 `%LASTLOOP_BUILD%/planner.log`） |

---

## 12. 附录：世界数据

**站点**：`l1` Central Junction、`l2` Old Foundry、`l3` Rolling Stock Depot、`l4` Night Market、`l5` Substation。

**轨道**（单向）：`l1→l2`、`l2→l3`、`l3→l1`、`l1→l4`、`l4→l5`、`l5→l1`。

**物品**（开局位置）：

| 物品 | 名称 | 重量 | 初始位置 |
|---|---|---|---|
| `lamp` | hand lamp | 1 kg | 玩家背包 |
| `wrench` | insulated wrench | 2 kg | `l3` |
| `fuse` | ceramic fuse | 2 kg | `l4` |
| `battery` | spare battery | 1 kg | `l1`、`l3` 各一 |

**上限**：负重 4 kg，背包是真正的列表（可以同时带扳手 + 保险丝 = 4 kg，但带不了再加手灯）。

**对手**：`w1` Warden（`cruise` / `cut_off` / `seize`）、`s1` Scavenger（`cruise` / `pounce` / `extract`），
都由 pyperplan 在联合 problem 上规划；每个动作的合法性在应用前用 `legal/1` 复核，非法即整轮作废并重规划。
