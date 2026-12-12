# 使用文档 · The Last Loop
**语言 / Language:** 中文 · [English](USAGE.en.md)


> 面向三类读者：想立刻玩一局的人（第 2–5 节）、想在答辩时演示的人（第 7 节）、
> 想把环境在自己电脑上重装一遍的人（第 2、10 节）。
> 项目背景、与课程要求的对应关系、已知差距见 [`docs/PROJECT.md`](PROJECT.md)。
> 只想查某条命令怎么用、失败时那句提示是什么意思：[`OPERATIONS.md`](OPERATIONS.md)（逐条手册）。

---

## 1. 这是什么

一个用 SWI-Prolog 写的单机文字冒险游戏，地图是五站单向环线，玩家要在 20 回合内
把保险丝从 l4 送到 l5 恢复供电；两个对手（Warden / Scavenger）不是写死的脚本，
而是每回合由外部 STRIPS 规划器 **pyperplan** 生成联合计划后执行的。

一局 3–5 分钟，4 种结局（1 胜 3 负）。

---

## 2. 环境

### 2.1 必需组件

| 组件 | 版本 | 用途 |
|---|---|---|
| SWI-Prolog | 9.2.x（开发验证于 9.2.9 x64） | 跑游戏 |
| Python | 3.10+（验证于 3.12） | 跑 pyperplan |
| pyperplan | 2.1 | 对手规划 |

游戏本体不依赖任何 Prolog 外部包；pyperplan 缺失时游戏仍可玩（对手退化为反应式 AI），
只是失去"规划"这一核心特性。

### 2.2 Windows 安装

**SWI-Prolog**：到 <https://www.swi-prolog.org/download/stable> 下载 `.exe` 安装，
默认路径 `C:\Program Files\swipl`，安装时勾选 "Add to PATH"。
若没有管理员权限，可以解包便携版（本项目开发时就是这么做的）：

```bash
7z x swipl-9.2.9-1.x64.exe -oswipl      # 用 7-Zip 解开 NSIS 安装器
./swipl/bin/swipl.exe --version          # → SWI-Prolog version 9.2.9 for x64-win64
```

**Python + pyperplan**：

```bash
py -3 -m pip install pyperplan        # 或者 python -m pip install pyperplan
python -c "import pyperplan; print(pyperplan.__file__)"
```

若 pip 装不进系统环境（无权限、或公司代理），用离线方式——下载 wheel 后解压到一个
目录，把该目录交给游戏（见 2.4 的第二种写法）：

```bash
python -c "import urllib.request;urllib.request.urlretrieve('https://files.pythonhosted.org/packages/ac/a9/d586a6b475ab4eb0c6f6eeb2c678eaa07f6b96beaf0364fdaee1f4728a2d/pyperplan-2.1-py2.py3-none-any.whl','pyperplan-2.1.whl')"
python -c "import zipfile;zipfile.ZipFile('pyperplan-2.1.whl').extractall('vendor')"
```

### 2.3 macOS / Linux

```bash
brew install swi-prolog            # macOS；Debian/Ubuntu: sudo apt install swi-prolog
python3 -m pip install pyperplan
```

### 2.4 让游戏找到 pyperplan（三条路，任选一条）

游戏按下面的顺序找后端：`PATH` 上的 `pyperplan` 可执行文件 → `LASTLOOP_PYTHON` →
`PYTHON` → `PATH` 上的 `python` → `py`。第一个跑通的会被记住，后续不再重试。
pyperplan 所在目录则按下面三种方式提供给 `PYTHONPATH`：

1. **装在解释器里**（最省事）：`pip install pyperplan`，然后什么都不用配。
2. **vendor 目录**：把 `pyperplan/` 放在游戏目录下的 `vendor/`，或往上一到三级目录的
   `vendor/`（本项目开发机就是 `<工作区>/vendor/pyperplan`）。
3. **显式指定**：

   ```bash
   export LASTLOOP_VENDOR=D:/path/to/vendor      # 含 pyperplan/ 的那一层
   export LASTLOOP_PYTHON=D:/conda_envs/py312/python.exe
   ```

Windows 的 CMD 用 `set LASTLOOP_PYTHON=...`，PowerShell 用 `$env:LASTLOOP_PYTHON="..."`。

> 判断是否生效：进入游戏后任一步移动，屏幕上会出现
> `[planner] python(/path/to/python)`，说明后端已锁定。

---

## 3. 启动

在游戏目录（含 `lastloop.pl` 的那个目录）执行：

```bash
swipl -f lastloop.pl -g start
```

或者进入 Prolog 交互环境再手动开局：

```prolog
?- [lastloop].
?- start.
```

Windows 便携版示例（本机开发环境）：

```bash
cd "TheLastLoop"
export LASTLOOP_PYTHON=D:/conda_envs/py312/python.exe
../swipl/bin/swipl.exe -f lastloop.pl -g start
```

**重开一局**：游戏结束后回到 `?-` 提示符，直接输入 `start.` 即可（`start/0` 内部会先
`reset_state/0`，把所有动态事实清干净，并重新固定随机种子）。也可以手动：

```prolog
?- reset_state, start.
```

### 把运行产物放到别处（只读目录也能跑）

`swipl -f lastloop.pl -g start` 会在游戏目录里写两样东西：动态生成的
`build/problem_N.pddl`（以及 pyperplan 留下的 `.soln`）和 `build/planner.log`。
设置 `LASTLOOP_BUILD` 就能把它们挪走，于是游戏也可以从一份**只读**的源码副本里运行。
（Windows 上这个变量要写 **Windows 原生路径**，例如 `D:/llbuild`；写成 MSYS 的 `/tmp/...`
时 Windows 版 SWI 认不出来，游戏会提示一次并退回源码目录下的 `build/`。）

```bash
LASTLOOP_BUILD=/tmp/lastloop swipl -f lastloop.pl -g start
```

`./run.sh`（POSIX）与 `run.cmd`（Windows）就是替你做了这件事，默认放在
`<临时目录>/lastloop-build`，命令行参数会原样转给 swipl。若目标目录建不出来，游戏会
提示一次并退回游戏目录下的 `build/`。

### 3.1 起不来的时候先看这三行

| 现象 | 原因 | 处理 |
|---|---|---|
| 双击 `run.cmd` 窗口一闪就没 | 脚本没找到解释器，旧版直接 `exit` | 现在的 `run.cmd` 会打印原因并 `pause`；按提示装 SWI 或放一份便携版 |
| `'swipl' 不是内部或外部命令` | Windows 的 `PATH` 里没有 SWI-Prolog | 装 SWI 时勾选 *add to PATH*；或不改 `PATH`，直接用 `run.cmd`（它会去 `swipl\`、`vendor\swipl\`、`..\swipl\` 和默认安装目录里找） |
| 能开局，但每回合都提示 `the adversaries improvise` | 找不到带 pyperplan 的 Python | `set LASTLOOP_PYTHON=C:\Python312\python.exe`（该解释器里 `import pyperplan` 要能成功），详见 §2.4 |

只想确认解释器能不能用，不启动游戏：

```bash
swipl --version          # 或 "C:\Program Files\swipl\bin\swipl.exe" --version
python -c "import pyperplan; print(pyperplan.__version__)"
```

---

## 4. 界面导读

开局三屏：

1. **标题与剧情**（23:47 的末班环线，变电所 l5 断电）。
2. **命令表**：每个命令是否耗回合、耗多少电，一目了然——这是评分点之一
   （"不在开局告诉玩家可用命令要扣分"）。
3. **地图 + 当前位置描述**。

地图符号：

```
[l1] Central Junction    [l2] Old Foundry    [l3] Depot
[l4] Night Market        [l5] Substation
Tracks run l1->l2->l3->l1 and l1->l4->l5->l1 (one way only).
@ you   W Warden   S Scavenger   xxx welded / closed track
```

- `@` 玩家、`W` Warden、`S` Scavenger，跟在站点标签右边。
- 环线是**单向**的：`l1→l2→l3→l1` 与 `l1→l4→l5→l1` 两个三角共用 l1。
- 被焊死的轨道画成 `x`（几个回合后自动冷却恢复）。

每回合结束会打印一行状态：

```
[Turn 4/20 | power 9/14 | load 3/4 kg | at l1 | Warden patrol@l1 | Scavenger forage@l3]
```

规划器每次工作也会打印一行，便于演示时讲解：

```
[plan] 6 step(s), planned in 0.52 s for and(caught(p1),has-fuse(s1)):
       [cruise(w1,l5,l1),cruise(w1,l1,l4),cruise(s1,l3,l1),cruise(s1,l1,l4),seize(w1,p1,l4),pounce(s1,p1,l4)]
```

---

## 5. 命令参考

所有命令都以**句点**结尾（Prolog 语法）。大小写不敏感。

| 命令 | 作用 | 耗回合 | 耗电 |
|---|---|---|---|
| `drive(l3).` | 沿单向轨道开一站（也可写 `go(l3).` 或直接 `l3.`） | 是 | 2 |
| `take(wrench).` | 从当前站台拿起物品（超重会被拒绝） | 是 | 1 |
| `drop(lamp).` | 放下物品 | 是 | 1 |
| `restore.` | 在 l5 装上保险丝恢复供电（**胜利动作**，需保险丝 + 扳手 + 至少 1 电） | 是 | 1 |
| `wait.` | 空过一回合（对手照常行动） | 是 | 0 |
| `clear(l1,l4).` | 用扳手把 Warden 焊死的轨道切开（该轨必须真的封着，且你要站在起点站） | 是 | 2 |
| `challenge.` | 同站有车拿着保险丝时把它抢回来，并把那辆车赶走 | 是 | 2 |
| `use(battery).` | 用掉一块备用电池 +4 电 | 是 | 0 |
| `look.` | 描述当前站台：物品、可走方向、有谁在 | 否 | 0 |
| `map.` | 重画地图 | 否 | 0 |
| `status.` | 回合/电量/负重/位置/对手模式 | 否 | 0 |
| `inventory.` | 列出背包与总重量 | 否 | 0 |
| `history.` | 回放事件日志 | 否 | 0 |
| `seed(42).` | 设定随机种子（复现某一局用） | 否 | 0 |
| `easy.` / `normal.` / `hard.` | 换难度并重开一局 | 否 | — |
| `start(win).` | 直接进指定演示（`win` `lose` `recover` `deadline`，也可写难度名） | 否 | — |
| `demo(lose).` | 同上，专用于演示脚本（等价 `start(lose).`） | 否 | — |
| `colour.` | 查看颜色状态 | 否 | 0 |
| `colour(on).` / `colour(off).` | 强制开关颜色（Windows 下用） | 否 | 0 |
| `help.` / `commands.` | 再打一次命令表 | 否 | 0 |
| `quit.` | 放弃本局 | 否 | — |

### 颜色

地图和结局行是带颜色的：你是绿色 `@`，Warden 是红色 `W`，Scavenger 是品红 `S`，焊死的轨道是黄色 `x`，站点编号是白色、轨道是暗灰；**任一对手切到 hunt / raid 时，状态行整行变红**，开局时它是暗灰。

颜色默认只在确定支持的终端里打开（Windows Terminal、ConEmu、ANSICON、VS Code 终端，或 Unix 终端）。cmd.exe 本身不解析 ANSI，所以便携包里的 `Start-TheLastLoop.cmd` 会先用 `vt-on.ps1` 把当前控制台切成 VT 模式（`ENABLE_VIRTUAL_TERMINAL_PROCESSING`）再启动游戏——成功就 `set LASTLOOP_COLOR=1`，失败就保持无色并照常运行。`colour(on).` 会强开颜色并**重画地图与状态行**，所以效果立刻看得见；如果那个窗口仍然显示 `[1;36m` 之类的字符，说明控制台确实不支持 ANSI，换 Windows Terminal 双击同一个 `.cmd` 即可。转存到文件时（例如生成 `transcript.txt`）颜色会自动关闭。

规则细节：

- 背包上限 **4 kg**：保险丝 2、扳手 2、手灯 1、电池 1。
- 电量上限与回合上限取决于难度（见下表）；电量不足以支付动作时该动作被拒绝。
- 回合上限内没恢复供电 → 失败；电量为 0 时只能 `wait.`，所以会先撞上回合上限。
- 同一进程里中途重开（`easy.` / `demo(win).` 等）会重新播种，且与命令行 `-g "start(Tag)"` 走同一套初始化：同一情景、同一种子，两种入口给出同一局、同一个分数。
- 被 Warden 抓住不会立刻输：保险丝掉回站台、你被拖回 l1、扣 4 电，**失误次数** 记一次；
  次数用尽才判负（`hard` 一次都不给）。

| 难度 | 电量上限 | 起始电量 | 回合上限 | 可承受失误 |
|---|---|---|---|---|
| `easy` | 32 | 32 | 30 | 3 |
| `normal`（默认） | 28 | 28 | 24 | 2 |
| `hard` | 16 | 16 | 20 | 0 |

| 演示 | 命令 | 结果（固定，可直接背下来） |
|---|---|---|
| 必胜 | `start(win).` | 9 回合通关，201 分 |
| 必败 | `start(lose).` | 拿上保险丝后原地不动，9 回合后 Scavenger 带走保险丝 |
| 容错 | `start(recover).` | 被抢一次、抢回来，12 回合仍然通关（163 分） |
| 超时 | `start(deadline).` | 一直 `wait.`，24 回合后电路关闭 |

---

## 6. 一局怎么玩

**目标链**：`l3` 拿扳手 → `l4` 拿保险丝 → `l5` 装上去。

两个坑：

1. **保险丝没有扳手装不上**，所以必须先绕到 l3。
2. **重量不够**：手灯（1）+ 扳手（2）+ 保险丝（2）= 5 > 4，拿保险丝前必须先 `drop(lamp)`。

最短通关路线（8 回合，剩 1 电）：

```
drive(l3).  take(wrench).  drive(l1).  drive(l4).  drop(lamp).
take(fuse).  drive(l5).  restore.
```

**对手会干什么**：

- 你没拿保险丝时，Warden 巡逻（随机选站、顺手焊轨道）、Scavenger 去 l3 蹲点。
- 你一拿起保险丝，两者模式立刻切换为 `hunt` / `raid`，联合规划"封门抓你 + 抢保险丝"。
- 被 `seize` → 立刻失败（caught）；保险丝被 `pounce` 抢走、Scavenger 跑到 l5 `extract`
  → 也失败（fuse_lost）。

**失败也是设计的一部分**：拿完保险丝原地不动，两回合内必然被抓；这是答辩时演示
"输一局"最快的办法。

结算会给出 `Turns used / Power left / Replans / Planner calls / SCORE`。

---

### 对手的脾气（1.6.0 起）

每局开始时两台车各抽一个 `temper`，它只改变"先算哪个目标"，不改变规则：

| 脾气 | 先递给规划器的目标 | 观感 |
|---|---|---|
| `bold` | 联合计划（两台车一起） | 两车协同包夹，最容易在 l4 前堵住你 |
| `patient` | 对方的目标 | 一辆车先动、另一辆再跟进 |
| `methodical` | 自己的目标 | 各打各的，配合松散 |

`status.` 会打印 `Tempers: Warden methodical, Scavenger bold.`；计划用尽的回合，车有 55% 概率
"扫线"开往相邻站点，所以站着不动的对手也会移动。

## 7. 演示脚本（答辩用）

### 7.1 赢一局（约 90 秒，含规划耗时）

```
drive(l3).
take(wrench).
drive(l1).
drive(l4).
drop(lamp).
take(fuse).
drive(l5).
restore.
```

预期结尾：

```
  YOU WIN.  Power restored to the last loop.
  Turns used: 8/20   Power left: 1   Replans: 7
  Planner calls: 7 (2.8 s of planning)
  SCORE: 140
```

### 7.2 输一局（约 90 秒）

拿到保险丝后连按三次 `wait.`：

```
drive(l3).  take(wrench).  drive(l1).  drive(l4).  drop(lamp).  take(fuse).
wait.  wait.  wait.
```

预期：`Warden seals the doors and seizes your car at l4.` → `YOU LOSE.`（SCORE 15）。

### 7.3 演示"没有规划器也能玩"（体现鲁棒性）

```bash
env -u LASTLOOP_PYTHON PATH=/c/Windows/system32:/c/Windows \
    ../swipl/bin/swipl.exe -f lastloop.pl -g start
```

对手会打印 `The planner cannot solve any of the goals in this world; the adversaries improvise.`
然后改用 BFS 追击，游戏仍可进行。

### 7.4 批量复现（想验证随机性时）

```bash
for s in 1 2 3 4 5 6; do
  printf "seed($s).\ndrive(l3).\ntake(wrench).\ndrive(l1).\ndrive(l4).\ndrop(lamp).\ntake(fuse).\ndrive(l5).\nrestore.\n" > /tmp/s.txt
  ../swipl/bin/swipl.exe -q -f lastloop.pl -g start -t halt < /tmp/s.txt | grep -E "YOU WIN|YOU LOSE|SCORE"
done
```

---

## 8. 可调参数

都写在 `lastloop.pl` 开头的静态事实区，改完重启游戏生效：

| 事实 | 默认 | 含义 |
|---|---|---|
| `start_energy(14).` | 14 | 初始电量（调高会明显变简单） |
| `capacity(4).` | 4 | 负重上限 kg |
| `turn_limit(20).` | 20 | 回合上限 |
| `cost(drive,2).` 等 | 见表 | 各动作耗电 |
| `item(fuse,2,...)` | 2 kg | 物品重量 |
| `track(l1,l2).` … | 6 条 | 地图拓扑（改这里地图会自动重画） |

随机种子：`start.` 固定用 `demo(win)` 的种子（9），所以每次开局一样，报告里的路线开箱即赢；想换局面用 `seed(N).` 或 `start(lose)` 等演示。

---

## 9. 规划器在做什么（讲解口径）

1. 每回合开始判断旧计划是否还成立（`plan_valid/0`：计划非空 + 保险丝归属没变 +
   两个对手模式没变 + 下一步依然合法）。
2. 不成立才重规划，且**每回合最多 2 次**（`turn_budget/1`），防止卡死。
3. 重规划时按顺序尝试三个目标：`联合目标` → `Warden 的单独目标` → `Scavenger 的单独目标`
   （备份计划机制），全部失败才走反应式兜底。
4. 每次规划都从当前世界**重新生成 problem 文件**（`build/problem_N.pddl`），跑
   `python -m pyperplan domain problem`，读回 `.soln`，用自写的 s-表达式解析器
   转成 Prolog 项。
5. 执行前用 `legal/1` 再校验一次（与 PDDL 前置条件一一对应的 Prolog 版本），
   非法就丢弃整个计划并重规划——"规划器提议，游戏裁决"。

---

## 10. 常见问题

| 现象 | 原因 / 处理 |
|---|---|
| 一直打印 `The planner cannot solve any of the goals...` | 没找到 pyperplan。按 2.4 配置，并确认出现 `[planner] ...` 行 |
| `ERROR: Unknown procedure: ...` 在游戏结束后出现 | 用管道喂脚本时忘了 `-t halt`，剩余输入被 Prolog 顶层当成目标执行 |
| 画面里中文路径乱码 | 控制台编码问题，不影响运行；用 `chcp 65001` 或 Windows Terminal |
| 第一次规划很慢（>2 s） | 冷启动 Python + 导入 pyperplan；之后每次约 0.5 s |
| 计划器报 `syntax error` | domain / problem 文件被改坏；用 `git checkout -- adversary_domain.pddl` 恢复 |
| 想确认某局为什么这么走 | 看 `build/planner.log`（记录每次后端失败原因）和 `history.` |

---

## 10.5 单元测试

改完规则先跑一遍，比重新打通关快得多：

```bash
cd TheLastLoop
../swipl/bin/swipl.exe -q tests/run_tests.pl     # 或：swipl -q tests/run_tests.pl
```

37 个用例分六组：

| 组 | 覆盖内容 |
|---|---|
| `world` | 开局事实、`reset_state` 是否干净、三档难度的电量/回合/容错、场景固定种子 |
| `inventory` | 取放物品改列表、4 kg 上限拒收且不扣电、保险丝被 `pounce` 从列表中间抠走 |
| `movement` | `drive` 扣 2 电、无轨/焊轨拒动、`clear` 用扳手切焊点、焊点到期自动消失 |
| `endings` | `restore` 缺扳手失败、成功即 `game_over(won)`、被抓扣一次容错、容错用尽即失败、超时失败 |
| `planner_side` | `legal/1` 拒绝过时动作、`extract` 需要保险丝、五动作目标、problem 文件内容、同种子重放一致 |
| `domain_sync` | 12 个用例把 `legal/1` 与 `adversary_domain.pddl` 的前置条件逐条对照 |

`domain_sync` 组是"规则单点"的机器检查：`tests/pddl_domain.pl` 在测试时把域文件读成
Prolog 数据（自带一个几十行的 s-expression 读取器，不依赖任何外部库），然后把两个对手
在五个站点上的**全部**动作实例枚举一遍（每个世界 130 个），断言

```
legal(实例)  <=>  该实例满足域里对应 action 的前置条件
```

五个世界分别覆盖：开局、玩家手持保险丝、有焊点、Scavenger 手持保险丝、对局已结束。
如果哪天改了 `legal/1` 却忘了改 PDDL（或反过来），这个组立刻红。可以用"故意改坏
`legal/1` 再跑"的方式验证它真的会红——把 `\+ sealed(...)` 删掉后会有 3 个用例失败。

不需要 Python 与 pyperplan，整套跑完不到 0.2 秒；用例失败时进程返回非零，可以当打包闸门：

```bash
swipl -q tests/run_tests.pl && python tools/package_zip.py
```

写用例时注意：plunit 把测试体编译进 unit 自己的模块，**直接 `assertz` 会写进那个模块**，
`lastloop.pl` 里的规则看不到。测试文件里所有改数据库的地方都写成 `user:assertz(...)` /
`user:retract(...)`。

### 10.9 浏览器界面（可选）

在游戏里输入 `web.`（或 `web(8091).`）会启动一个本地网页：

```prolog
?- web.
  The Last Loop is being served at http://127.0.0.1:8080/
```

打开该地址即可看到地图、状态条与命令日志；`drive(l3).`、`take(wrench).` 等命令直接输入，
按钮等价于常用的 `map.`、`look.`、`status.`、`inventory.`、`history.` 与 `demo(win)`/`demo(lose)`。
页面由 SWI 自带的 `library(http/http_server)` 提供，不需要额外依赖；它只是前端，规则、随机数、
规划器调用与裁判全部仍在 Prolog 里，命令走的是终端的同一个 `dispatch/1`。

`webui.pl`、`webui.css`、`webui.js` 需与 `lastloop.pl` 同目录；缺失时文本游戏不受影响，
输入 `web.` 只会得到一句提示。这三个文件不属于提交的五个文件。

## 11. 目录结构

```
TheLastLoop/
├── lastloop.pl               游戏源码（唯一入口 start/0）
├── adversary_domain.pddl     STRIPS 域（5 个动作）
├── adversary_problem.pddl    开局自动导出的基线 problem（答辩/交作业用）
├── transcript.txt            三段真实会话（通关 / 被抓后通关 / 失败）
├── report.pdf / report.docx  课程报告与可编辑源
├── docs/
│   ├── USAGE.md              本文档
│   └── PROJECT.md            项目文档：要求对照与差距
├── dev/                      开发脚本（录制 transcript、生成报告）
├── tools/package_zip.py      打包成 JC4002-...zip
└── build/                    运行时生成：problem_N.pddl、planner.log（不入库）
```

---

## 12. 自检清单（换机器后按顺序跑）

1. `swipl --version` → 9.2.x。
2. `python -m pyperplan --help` 或 `python -c "import pyperplan"` 不报错。
3. 启动游戏 → 出现标题、命令表、地图（说明载入与渲染正常）。
4. 输入 `map.` → 地图重画（说明动态状态读取正常）。
5. 走一步 `drive(l3).` → 出现 `[planner] ...` 与 `[plan] ...`（说明桥接正常）。
6. 跑 7.1 的赢局脚本 → `YOU WIN`（说明全链路正常）。
7. `start.` 重开 → 地图回到初始位置、电量满（说明 reset 正常）。
