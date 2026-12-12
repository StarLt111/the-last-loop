# 末班环线

<!-- dsh:lang-switcher:start -->
<p align="center">
  <a href="./README.md">English</a>
  ·
  <b>简体中文</b>
</p>
<!-- dsh:lang-switcher:end -->

一个用 SWI-Prolog 写的文字冒险游戏，两个对手由 Prolog 在运行时调用的 STRIPS 规划器
（pyperplan）驱动。

> **课程作业：** JC4002 知识表示 — Group Assessment 2026/2027。
> 逐条对照课程要求：[`docs/PROJECT.md`](docs/PROJECT.md)

![一次彩色会话](docs/images/session.png)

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
./run.sh                               # 或者：swipl -f lastloop.pl -g start
```

`run.sh`（POSIX）与 `run.cmd`（Windows）把 `LASTLOOP_BUILD` 指到临时目录，运行产物不落在
源码树里；两个脚本还会自己找解释器：先看 `PATH` 上的 `swipl`，再看 `swipl/` 或
`vendor/swipl/`（游戏目录内或上一级）里的便携版，最后看常见安装位置。实在找不到会打印说明
并停住等按键，不会一闪而过。

**Windows 最省事的用法**：双击 `run.cmd`。若提示缺少 SWI-Prolog，从
<https://www.swi-prolog.org/download/stable> 装一个（勾选 *add to PATH*），或把便携版解压到
`lastloop.pl` 旁边的 `vendor\swipl\`。

然后输入 `map.`、`look.`、`drive(l3).`、`take(wrench).`……

必胜路线（9 回合、201 分、可稳定复现）：

```
clear(l2,l3). drive(l3). take(wrench). clear(l3,l1). drive(l1). clear(l1,l4).
drive(l4). drop(lamp). take(fuse). challenge. clear(l4,l5). drive(l5). restore.
```

### 便携演示包（不需要安装任何东西）

Release 里的 [`TheLastLoop-Portable-win64-v1.9.6.zip`](https://github.com/StarLt111/the-last-loop/releases/download/v1.9.6/TheLastLoop-Portable-win64-v1.9.2.zip)
是 27 MB 的文件夹，面向没有装 SWI-Prolog、也没有装 Python 的 x64 Windows 机器：两个运行时、
游戏本体、可选的浏览器页面和报告都在里面。解压到任意目录后

- 双击 `TheLastLoop.cmd` —— 文字版（`drive(l3).`、`look.`、`quit.`）；
- 双击 `TheLastLoop-Web.cmd` —— 同一个游戏，外加 <http://127.0.0.1:8080/> 的浏览器页面。
  启动器会先等端口真的能访问再打开浏览器；万一没弹出标签页，地址就印在游戏窗口里。

运行时不联网、不下载任何东西：两个启动脚本自己设好 `LASTLOOP_SWIPL`、
`LASTLOOP_PYTHON` 与 `LASTLOOP_BUILD`。

四个固定演示：`start(win)`（胜，201 分）、`start(lose)`（保险丝被带走，25 分）、
`start(recover)`（被抢一次仍通关，163 分）、`start(deadline)`（原地不动超时，5 分）。
`easy.` / `normal.` / `hard.` 改变容错额度。

完整说明、命令表、演示脚本与排错：[`docs/USAGE.md`](docs/USAGE.md)。
每条命令的代价、成功与失败原句（逐条手册）：[`docs/OPERATIONS.md`](docs/OPERATIONS.md)。
答辩用的一页预案（含 25 个预演问题）：[`docs/PRESENTATION.md`](docs/PRESENTATION.md)。
手机上看的中英对照版（可离线）：<https://starlt111.github.io/the-last-loop/viva.html>

### 浏览器界面（可选）

提交的是文本版；浏览器前端放在旁边，不进 zip。在游戏里输入：

```
?- web.
```

然后打开 <http://127.0.0.1:8080/>（`web(8091)` 可换端口；8080 被占用时会自动往后挪）。除 SWI-Prolog 外不需要任何依赖：
页面由 `library(http/http_server)` 提供，每个按钮提交的命令字符串走的都是终端的同一个
`dispatch/1`，所以拒绝信息与终端一字不差。`webui.pl`、`webui.css`、`webui.js` 必须与游戏同
目录；缺了它们文本游戏照常运行，并会说明这一点。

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
| `run.sh` / `run.cmd` | 启动脚本，运行产物放 `$LASTLOOP_BUILD` |
| `tools/package_zip.py` | 生成 `JC4002-...` 提交用 zip |
| `build/` | 运行时产物：动态 problem 与规划器日志（不入库） |

### 测试

```
swipl -q tests/run_tests.pl
```

37 个 `plunit` 用例，半秒内跑完，不需要 Python 也不需要规划器。其中 25 个把知识库和
规则钉住：开局与 reset、列表库存与 4 kg 上限、移动与焊轨、扳手、焊点到期、胜利、三种
失败、动作校验器、problem 生成。另外 12 个把游戏与它自己的 PDDL 域对照：
`tests/pddl_domain.pl` 在测试时读取 `adversary_domain.pddl`，把物体上的**全部**动作实例
枚举一遍，检查"游戏判为合法"与"域的前置条件成立"逐条一致。有任一用例失败脚本就以非零
码退出，可以直接当打包前的闸门。

### 依赖

SWI-Prolog 9.2.x，Python 3.10+ 与 pyperplan 2.1。没有规划器也能玩，只是两个对手会退化成
BFS 反应式行为。
