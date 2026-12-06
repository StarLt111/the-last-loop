# 改进事项优先级 · The Last Loop

> 输入：`ASSESSMENT.md` 的 I1–I14（按评分表复核出的可改进点）。
> 本文档回答两个问题：**先改哪个、为什么是它**，以及 **具体怎么改**。
> 排序依据见第 1 节；每条给出"为什么值得改（失分机制）"和"怎么改（可执行步骤）"。

---

## 1. 排序方法

对每一条按三个维度打分，名次 = `失分上限 × 确定性 ÷ 工时`：

| 维度 | 含义 |
|---|---|
| **失分上限** | 不改最多能丢多少分（含"封顶规则"造成的悬崖式失分） |
| **确定性** | 该风险真实发生的概率（评卷环境、材料可核对性） |
| **工时** | 从开始到可验收的小时数 |

由此得到四个梯队：

| 梯队 | 判据 | 事项 |
|---|---|---|
| **P0 封顶风险** | 不改可能让总分从 100 直接掉到 40 或 0 | 排名 1–3 |
| **P1 主要失分** | 直接对应评分表采分问句，且现在证据缺失 | 排名 4–7 |
| **P2 稳妥性** | 不影响"能不能得分"，影响"会不会被扣" | 排名 8–12 |
| **P3 加分** | 主观项，投入产出比低但天花板高 | 排名 13–14 |

---

## 2. 排序总表

| 排名 | ID | 事项 | 为什么关键（一句话） | 工时 | 挽回 |
|---|---|---|---|---|---|
| 1 | I6 | 提交前重打包（组号/文件名） | 命名不合规 = 直接 0 分，且零成本 | 5 min | 避免归零 |
| 2 | I7 | 干净机器可运行性验证 | "跑不起来最多 40 分"，当前只在本机验证过 | 40 min | 保护 40 分池 |
| 3 | I4 | 报告声明 PDDL 版本与能力清单 | 评分表写明"缺失本节 0 分" | 15 min | +0.5～1 |
| 4 | I1 | oral 全套准备（slides+排练） | 15 分权重，现状 0 分，且是唯一能"现场救回来"的分 | 3 h | +6～12 |
| 5 | I2 | 失败局截图，证明 5 动作都被用 | 评分表明问"是否都在游戏里用到"，材料里查不到 `extract` | 40 min | +1.5～2 |
| 6 | I3 | 修正报告与 transcript 的矛盾 | 材料自相矛盾会连带毁掉其它描述的可信度 | 10 min | +0.5 |
| 7 | I5 | 报告补分工说明 | 作业是四人小组，无交代会被追问资格 | 20 min | +1 |
| 8 | I9 | 演示稳定性（scenario/difficulty） | 保护第 4 名的收益不现场翻车 | 2 h | 保护 +6～12 |
| 9 | I8 | transcript 覆盖 5 个动作 | 与 I2 互补；直接回应"是否都被用到" | 30 min | +0.5～1 |
| 10 | I10 | 词数余量 | 补内容后极易破 3000，格式违规扣分 | 15 min | 避免扣分 |
| 11 | I13 | 加一张真实终端截图 | 评分表要"界面表现"，字符图不如终端截图直观 | 15 min | +0.5 |
| 12 | I12 | 难度放宽 | 评卷人试玩必输会影响观感与"creativity"判断 | 20 min | +0.5 |
| 13 | I11 | ANSI 彩色 / Web 界面 | (a) 30 分里有"界面"一项，且"缺创意会扣分" | 1–5 h | +1～3 |
| 14 | I14 | 提交检查表 | 只是把 1–13 的结果确认一遍 | 5 min | 避免低级失分 |

> 注意排序不是"哪个分多先做哪个"：I1 的 15 分局第一梯队之外排第 4，因为它
> **可以晚做、不能不做**；而 I6/I7/I4 只要 1 小时就能把"悬崖"填平，先做是纯粹的保险。

---

## 3. P0 · 封顶风险（第 1–3 名）

### 第 1 名 · I6 提交前重打包（5 分钟）

**为什么**

评分表开头就是三条硬规则：整个作业必须是**一个 ZIP**、命名必须是
`JC4002-[PROGRAMME]-Group-[GROUP_NO].zip`、**缺任何一个文件直接 0 分**。
这三条不看代码质量、不给答辩机会——现在压缩包里躺着的还是 `CS` 和 `Group-1` 占位，
一旦原样上传，任何代码努力都不作数。它排第一不是因为重要，是因为**它决定其它 13 条算不算数**。

**怎么做**

```bash
cd TheLastLoop
python tools/package_zip.py --programme AI --group 7    # 换成你的 programme 与组号
# 校验：文件名、文件数、PDF 可打开
unzip -l ../JC4002-AI-Group-7.zip
```

三项验收：① 文件名匹配 `^JC4002-(CS|AI|BMIS)-Group-[0-9]+\.zip$`；
② 恰好 5 个文件（`lastloop.pl`、`adversary_domain.pddl`、`adversary_problem.pddl`、
`transcript.txt`、`report.pdf`）；③ `report.pdf` 能正常打开且页数 ≥5。

**验收**：上面三条全过，并把最终文件名记进提交记录。

---

### 第 2 名 · I7 干净机器可运行性验证（40 分钟）

**为什么**

评分表有一条悬崖式规则：**"At most 40 marks will be awarded if the program does not run"**
（跑不起来最多 40 分，即使 oral 讲了）。我们的程序在本机能跑，但依赖两个外部条件：
SWI-Prolog 与 pyperplan。评卷人大概率在自己的机器上解压运行——他可能没有 pyperplan，
甚至没有把 Python 加到 PATH。届时游戏**不会崩**（我们做了降级），但对手会退化成 BFS，
评卷人看到的是"没有规划器"的游戏，40 分的 PDDL 部分会被判为没实现。

这一条是目前**唯一可能把 100 分变成 40 分**的技术风险，所以排在所有"加分"之前。

**怎么做**

1. 把整个 `TheLastLoop/` 复制到一个**路径不含中文空格**的临时目录（如 `D:\tmp\lastloop-test`）。
2. 清掉所有本地环境变量：`env -u LASTLOOP_PYTHON -u LASTLOOP_VENDOR -u PYTHONPATH bash`。
3. 按 `USAGE.md` 第 12 节的 7 步走一遍：版本 → pyperplan 可用 → 启动三屏 → `map.` →
   `drive(l3).`（确认出现 `[planner]` 与 `[plan]`）→ 完整赢局 → `start.` 重开。
4. 再故意**不装 pyperplan** 跑一次，确认：能进游戏、对手退化为 BFS、能打到结局、不抛异常。
5. 把两次结果写进 `docs/TESTLOG.md`（日期、OS、版本、每步输出摘要、结论）。

**验收**：`TESTLOG.md` 里两条链路（有规划器 / 无规划器）都走到底，且没有未捕获异常。
**同时要做**：确认报告 §2 的安装说明在评卷人视角下是可执行的（`pip install pyperplan` 一行能解决）。

---

### 第 3 名 · I4 报告声明 PDDL 版本与能力清单（15 分钟）

**为什么**

评分表原文：*"If you decide to use different tools and more complex PDDL (e.g. temporal actions,
numeric fluents, or conditional effects), specify them in details (e.g. tool name, tool version,
PDDL version, capabilities included in your game) in your report. **Missing this information
will merit 0 marks for this section.**"*

我们用 pyperplan（推荐路径）没错，但域文件里用了 `:typing`
（`(:types station vehicle - object …)`），严格说已超出"纯 STRIPS"。评卷人若认为
"你用了超纲特性却没声明"，这一节（40 分池）可以给 0。补一句话的成本是 15 分钟，
风险敞口是 40 分，这是全表**性价比最高的一条**。

**怎么做**

在报告 §4.1 第一段末尾补一句（约 35 词）：

> The domain is written in PDDL 1.2 at the STRIPS level. The only construct beyond plain
> STRIPS is `:typing`; numeric fluents, conditional effects, durative actions, quantified
> preconditions and derived predicates are not used. The planner is pyperplan 2.1 (Python 3.12),
> invoked as `python -m pyperplan <domain> <problem>`.

同时把这句话的等价中文写进 `PROJECT.md` 对照表 A8，保持文档一致。
**注意**：补完要重新统计词数（见第 10 名 I10）。

**验收**：报告里能搜到 `PDDL 1.2` 与 `:typing`；能力清单四项齐全。

---

## 4. P1 · 主要失分（第 4–7 名）

### 第 4 名 · I1 oral 全套准备（3 小时）

**为什么**

15 分，占总评 3.75 个百分点，**现在一分没有**。更关键的是它的性质：这是唯一"现场可救"
的分数——代码已经写好了，讲得好与讲得差之间差 6 分以上。评分表对它有三条硬要求：
10 分钟、讲清动机与对手的复杂度、**现场演示赢一局和输一局**。随机场次意味着没有第二次机会。

它排在第 4 而不是第 1，是因为**可以晚做**（最后几天做都行），但绝不能不做。

**怎么做**

1. **slides 10 页**（用 `office-pptx` 生成，或直接手写 Markdown 转 PDF）：
   ①标题 ②一句话动机 ③地图与目标 ④架构图（状态→problem→planner→校验→执行→重规划）
   ⑤动态事实与库存 ⑥五个动作表 ⑦模式演化图 ⑧联合计划实例（贴 transcript 里那条 6 步计划）
   ⑨现场演示 ⑩局限与展望。
2. **逐字稿**：按 `PLAN.md` §1 的 10 分钟结构写，每段标注秒数；重点准备两个必答题——
   "为什么用联合目标而不是分别规划两次？"（答案：协作动作 `seize`+`pounce` 同回合才有意义，
   分别规划会各自最优却互相拆台）和"如果规划器超时怎么办？"（答案：每回合 2 次预算 + 三级降级 + BFS）。
3. **排练两轮并录像**：第一轮卡时间（目标 8:30–9:30，留缓冲），第二轮只看录像里的口头禅和小动作。
4. **演示脚本固定**：上场前先 `seed(20261206).` 跑一次赢局热身（同时预热 Python，避免首步卡 2 秒），
   再正式演示。

**验收**：掐表 ≤9 分钟；两局演示各 ≤3 分钟且必现；两个必答题能脱稿答完。

---

### 第 5 名 · I2 失败局截图，证明 5 个动作都被用到（40 分钟）

**为什么**

评分表 Plan Executions 的第一问就是 *"How many PDDL actions have you implemented?
**Are they all being used in your game?**"*。而我们唯一的公开材料 `transcript.txt` 是成功局，
里面 `extract` 出现 **0 次**、`cut-off` 只出现在 `[plan]` 行、**没有一次真正焊上的执行记录**。
评卷人只能看到 3 个动作真的发生了，很可能按 3/5 折算这 20 分。

这 40 分钟买的是"证据"，不是"功能"——功能早就有，只是没让人看见。

**怎么做**

1. 跑一局必现"保险丝被抢"的对局（`seed(6)` 或 `seed(11)`），把终端输出存成文本。
2. 用与 Figure 1 相同的渲染方式（PIL + `C:\Windows\Fonts\consola.ttf`）把它渲成图片
   `dev/fig_lost.png`，在 `dev/make_report.py` 里作为 **Figure 2** 插入 §4.5 末尾。
3. 图注写清它证明了什么：*"A losing session: `pounce` transfers the fuse, `extract` removes
   the Scavenger from the loop, and the executed `cut-off` welds a track (line 3)."*
4. **关键**：图不计入 3000 词，所以这一步不消耗词数预算。

**验收**：Figure 2 里能肉眼看到 `pounce`、`extract`（以及一次 `cut-off` 执行行）三个动作名；
报告与 transcript 合起来覆盖全部 5 个动作。

---

### 第 6 名 · I3 修正报告与 transcript 的矛盾（10 分钟）

**为什么**

报告 §4.6 现在写着："In the transcript the same two cars plan for … and finally, **after the fuse
is stolen**, for `escaped(s1)`."——但 transcript 是一局**保险丝从未被抢走**的成功局，
里面没有这条计划。评卷人只要对照一次就会发现问题。

它排在 I2 之后（因为 I2 做完后这句话可以改成"见 Figure 2"），但**必须改**：评分表对学术诚信
的措辞极重（"Plagiarism … will result in forfeiture of the entire grade"），一处对不上的描述
足以让评卷人怀疑其它所有描述。

**怎么做**

把该句改为：

> In the session shown in Figure 2 the same two cars first plan for
> `and(sealed(l4,l5), at(s1,l3))`, then for `and(caught(p1), has-fuse(s1))`, and once the fuse
> has changed hands, for `escaped(s1)`.

**验收**：报告里每一条"transcript 里有 X"的说法，都能在 `transcript.txt` 或 Figure 2 中找到。

---

### 第 7 名 · I5 报告补分工说明（20 分钟）

**为什么**

评分表把这门作业定义为 *"a group (of four) assignment; **failing to join a group means that you
give up your right to get a mark**"*。现在报告里没有任何团队信息，评卷人无法判断这是
个人完成、小组完成、还是"应组队而未组队"。这不是技术分，是**资格分**，属于"不问自明但会被问"的那类。

**怎么做**

在报告 §1 之后加一个 3 行的 `Team contributions` 小节：

- 四人小组：列四人 × 负责模块（KB / PDDL / 报告 / 演示）表格；
- 个人完成：写明"submitted individually; all design, implementation, testing and writing by the author"，
  并在答辩时主动说明。

**验收**：报告里能一眼看到分工；词数仍在预算内（表格文字不计入正文词数，用表格更省字）。

---

## 5. P2 · 稳妥性（第 8–12 名）

| 排名 | ID | 为什么 | 怎么做 | 验收 |
|---|---|---|---|---|
| 8 | **I9** 演示稳定性 | I1 排练时会发现"抢走结局靠运气"，现场翻车等于把 15 分打回 6 分 | 加 `scenario(fuse_lost).`（把 Scavenger 放 l4、Warden 放 l3 并固定种子）与 `difficulty(easy).`（`start_energy` 18），在 `start/0` 里读一次 | `scenario(fuse_lost).` 后 2 回合内必现 `pounce`+`extract`；easy 档完美路线剩电 ≥3 |
| 9 | **I8** transcript 覆盖 5 动作 | 与 I2 互补：图片是"证明"，transcript 是"主材料"，两者都弱则风险叠加 | 重录一局：在 Warden 焊轨后 `wait.` 一回合再走，让 `welds the track … shut` 真的落在 transcript 里 | `grep -c extract transcript.txt` ≥1（若走附录路线则看 Figure 2） |
| 10 | **I10** 词数余量 | 现在是 2868/3000，余量 132；I3/I4/I5 补完必超 | 补内容前先删 §3.3 与 §4.5 的重复句；能做成图的（如 transcript 节选）一律做成图（图不计词数） | 终稿 2900–2990，文末词数与本机统计一致 |
| 11 | **I13** 真实终端截图 | 评分表在 (a) 里要"界面的表现"，现在 Figure 1 是字符地图的艺术化渲染，不像"玩家看到的界面" | 截一张开局三屏的终端图（或用 PIL 渲染真实输出），作为 Figure 1，原字符图降为 Figure 1b 或并入 | 报告里有 1 张能看清提示符、命令、地图的终端截图 |
| 12 | **I12** 难度放宽 | 评卷人试玩若必输，会直接影响"这游戏好不好玩"的主观判断（评分表："If your game seems to lack creativity and interest, you may lose points"） | `start_energy` 14→16（或加 easy 档），报告里注明"normal 档为答辩用，easy 档供试玩" | 首次试玩 5 分钟内能通关一次 |

---

## 6. P3 · 加分（第 13–14 名）

| 排名 | ID | 为什么 | 怎么做 | 验收 |
|---|---|---|---|---|
| 13 | **I11** 界面升级 | 评分表 (a) 明确写 "web interface"；作业提示里也说"push beyond the scope … will likely get bonus marks"。但它是主观加分，且 5 小时是全部事项里最贵的 | 轻量版：给地图/状态行加 ANSI 颜色（1 h，`~s` 包转义序列即可）；完整版：`library(http/http_server)` 起一个 300 行的 Web 前端（5 h），`GET /` 出页面、`POST /cmd` 执行命令 | 轻量：终端有颜色且不破坏 `transcript.txt`（渲染时关色）；完整：手机浏览器能通关一局 |
| 14 | **I14** 提交检查表 | 前十项都做完后，唯一还剩的风险是"漏勾一项" | 照 `PLAN.md` §4 逐项打勾，最后 `git status` 干净、tag 已推 | 全部勾选 |

---

## 7. 两种执行日历

### 7.1 只有 2.5 小时（先填悬崖）

| 顺序 | 事项 | 累计 |
|---|---|---|
| 1 | I6 重打包 + 校验 | 10 min |
| 2 | I4 补 PDDL 版本 | 25 min |
| 3 | I3 修矛盾句 | 35 min |
| 4 | I5 补分工 | 55 min |
| 5 | I7 干净机器复跑 + TESTLOG | 1 h 35 min |
| 6 | I2 失败局截图 + I13 终端截图 | 2 h 55 min |

结果：从 **70–76** 抬到 **75–80**，且"归零/封顶"风险清零。

### 7.2 一整天（8 小时，冲 82+）

| 时段 | 事项 |
|---|---|
| 09:00–09:30 | I6、I14（打包与检查表） |
| 09:30–10:30 | I4、I3、I5（三处报告修订） |
| 10:30–11:30 | I7 干净机器复跑 |
| 11:30–12:30 | I2、I13（两张图）+ I10 词数 |
| 13:30–15:30 | I9 演示稳定性改造 |
| 15:30–18:00 | I1 slides + 逐字稿 + 第一轮排练 |
| 18:00–18:30 | I8 transcript 重录（若走图片路线可省） |
| 18:30–19:00 | 终稿复算词数、重打包、tag |

---

## 8. 与其他文档的关系

| 文档 | 关系 |
|---|---|
| `ASSESSMENT.md` | 给出 I1–I14 的**原始清单与逐块评分**；本文档只负责**排序与执行细节** |
| `PLAN.md` | 按里程碑排期（M1 可提交 / M2 可答辩 / M3 工程 / M4 加分）；本文档名次与 M1–M2 基本重合 |
| `PROJECT.md` §6 | G1–G12 是实现差距；本文档的 I2/I3/I8/I13 是**证据差距**，不在 G 清单里 |
