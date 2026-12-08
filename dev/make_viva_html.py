# -*- coding: utf-8 -*-
"""Render docs/viva.html: a phone-first, bilingual viva sheet (offline, single file)."""
import io
import os

OUT = r'D:\Program Files\Develope\知识表示\TheLastLoop\docs\viva.html'

CSS = """
  :root {
    --fg: #1f2328; --muted: #59636e; --bg: #ffffff; --line: #d1d9e0;
    --accent: #0969da; --code: rgba(127,127,127,.12); --warn: #9a6700;
  }
  @media (prefers-color-scheme: dark) {
    :root { --fg: #e6edf3; --muted: #9198a1; --bg: #0d1117; --line: #3d444d;
            --accent: #4493f8; --warn: #d29922; }
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0 auto; max-width: 980px; padding: 18px 16px 96px;
    font: 17px/1.62 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans SC", sans-serif;
    color: var(--fg); background: var(--bg);
  }
  header { position: sticky; top: 0; z-index: 9; background: var(--bg);
           border-bottom: 1px solid var(--line); padding: 10px 0 8px; margin-bottom: 8px; }
  h1 { font-size: 20px; margin: 0; }
  .sub { color: var(--muted); font-size: 13px; margin: 2px 0 0; }
  .lang { display: flex; gap: 6px; margin-top: 8px; }
  .lang button {
    font: inherit; font-size: 14px; padding: 6px 13px; cursor: pointer;
    color: var(--fg); background: transparent; border: 1px solid var(--line); border-radius: 999px;
  }
  .lang button[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); font-weight: 600; }
  h2 { font-size: 17px; margin: 26px 0 8px; padding-top: 10px; border-top: 1px solid var(--line); }
  h2:first-of-type { border-top: 0; }
  p { margin: 8px 0; }
  .pair { display: grid; grid-template-columns: 1fr; gap: 6px; padding: 10px 0;
          border-bottom: 1px dashed var(--line); }
  @media (min-width: 860px) {
    .pair { grid-template-columns: 1fr 1fr; gap: 18px; }
  }
  .zh { }
  .en { color: var(--muted); font-size: 15px; }
  @media (min-width: 860px) { .en { font-size: 15px; padding-left: 18px; border-left: 1px solid var(--line); } }
  body.mode-zh .en { display: none; }
  body.mode-en .zh { display: none; }
  body.mode-en .en { color: var(--fg); border-left: 0; padding-left: 0; }
  code { font: 14px/1.45 ui-monospace, SFMono-Regular, Consolas, monospace;
         background: var(--code); padding: 1px 5px; border-radius: 5px; }
  pre { background: var(--code); padding: 10px 12px; border-radius: 8px; overflow-x: auto; margin: 8px 0; }
  pre { white-space: pre-wrap; }
  pre code { background: none; padding: 0; font-size: 13.5px; white-space: pre-wrap;
             word-break: break-word; }
  details { border: 1px solid var(--line); border-radius: 10px; padding: 2px 12px; margin: 8px 0; }
  details[open] { border-color: var(--accent); }
  summary { cursor: pointer; padding: 10px 0; font-weight: 600; }
  summary::marker { color: var(--accent); }
  .q { font-size: 16px; }
  .ans { padding-bottom: 8px; }
  .card { border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; margin: 10px 0; }
  .card h3 { font-size: 15px; margin: 0 0 4px; }
  .tag { display: inline-block; font-size: 12px; color: var(--accent);
         border: 1px solid var(--accent); border-radius: 999px; padding: 1px 8px; margin-right: 6px; }
  ul { padding-left: 20px; margin: 6px 0; }
  li { margin: 4px 0; }
  .note { color: var(--warn); font-size: 14px; }
  footer { margin-top: 40px; color: var(--muted); font-size: 13px; }
"""

JS = """
(function () {
  var KEY = "viva-lang";
  var buttons = document.querySelectorAll("[data-set-lang]");
  function apply(mode) {
    document.body.className = "mode-" + mode;
    buttons.forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-set-lang") === mode));
    });
    try { localStorage.setItem(KEY, mode); } catch (e) {}
  }
  buttons.forEach(function (b) {
    b.addEventListener("click", function () { apply(b.getAttribute("data-set-lang")); });
  });
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  apply(saved || "both");
})();
"""

TIMELINE = [
    ("0:00–0:30", "自我介绍 + 一句话项目", "Who I am, one sentence about the project",
     "我是 __，项目叫 The Last Loop：五站单向环线上，午夜前把保险丝送到变电站，两辆 PDDL 驱动的维修车阻止你。",
     "I am __ and the project is The Last Loop: on a five-station one-way loop, carry a fuse to the substation before midnight while two PDDL-planned cars stop you."),
    ("0:30–1:40", "动机（评分表第一项）", "Motivation (the rubric's first item)",
     "三个层次：为什么这个题材（电力 + 时间两个硬约束）、为什么对手必须用规划器（否则就是定时器）、为什么这对玩家有意义（计划可以被破坏）。",
     "Three layers: why this setting (power and time as two hard constraints), why the adversary needs a planner (otherwise it is a timer), and why that matters to the player (plans can be broken)."),
    ("1:40–2:30", "界面与规则", "Interface and rules",
     "命令表的 [turn, 2 power] 是透明经济；地图两个三角环单向；状态行把两台车的模式直接暴露给玩家。",
     "The command list makes the economy transparent; the map is two one-way triangles; the status line publishes both adversaries' plan modes."),
    ("2:30–4:40", "赢局演示（13 行）", "Winning run (13 commands)",
     "边打边讲四点：被拒命令免费、负重 4 kg 逼出 drop(lamp)、拿保险丝后世界变了、201 分留了多少余量。",
     "Four talking points: a refused command is free, the 4 kg limit forces drop(lamp), taking the fuse changes the world, and 201 points leaves visible slack."),
    ("4:40–6:10", "输局演示 start(lose)", "Losing run start(lose)",
     "pounce 抢走 → 目标从 has-fuse(s1) 变成 escaped(s1) → 开到 l5 才 extract。没按 challenge 就是 25 分。",
     "pounce steals it, the goal changes from has-fuse(s1) to escaped(s1), and it must reach l5 to extract. Without challenge it ends at 25."),
    ("6:10–8:20", "对手的精巧", "The adversary",
     "输入（每回合现场生成 problem）→ 搜索（联合目标、交错计划）→ 校验（legal/1 说了算）→ 演化（三目标回退、过时检测、预算、BFS）。",
     "Input (a fresh problem every turn), search (one joint goal, interleaved plan), validation (legal/1 decides), evolution (three goals, staleness, budget, BFS)."),
    ("8:20–9:20", "工程与验证（口述）", "Engineering and evidence (spoken)",
     "37 个用例（25 钉规则 + 12 用 130 实例 × 5 世界对照 legal 与域）、变异测试会变红、48 项交付检查、报告 2988 词。",
     "37 tests (25 pin the rules, 12 compare legal/1 with the domain over 130 instances x 5 worlds), a mutation test that goes red, a 48-item delivery check, a 2,988-word report."),
    ("9:20–10:00", "收尾 + 递话", "Close and hand over",
     "三件事总结，然后主动说出最弱一环（两份规则靠测试对齐），把提问引到准备好的地方。",
     "Summarise three things, then name the weakest link yourself (two rule descriptions held together by tests) and steer the questions."),
]

SCRIPT = [
    ("开场", "Opening",
     "这是一个 PDDL 驱动的文字冒险。玩家是末班巡逻车的司机，要在 24 个回合、28 格电里，把夜市站台上的保险丝送到变电站，途中扳手、负重、单向环线和两辆失控的维修车都在挡路。",
     "This is a PDDL-driven text adventure. The player drives the last inspection car: 24 turns and 28 units of power to bring a fuse from the night market to the substation, past a wrench, a four-kilogram limit, a one-way loop and two runaway maintenance cars."),
    ("对手不是脚本", "The cars are not scripted",
     "两辆车的问题文件由 Prolog 每一回合从世界状态生成，交给 pyperplan 规划，再由 Prolog 逐条校验合法性 —— 规划器提议，游戏裁决。",
     "Their problem file is generated from the live world state every turn, solved by pyperplan, and every step is re-checked by Prolog: the planner proposes, the game disposes."),
    ("失效就换", "When a plan dies",
     "计划失效就重规划，无解就退到备份目标，再不行就让它们即兴行动 —— 所以没有规划器游戏也能玩。",
     "A stale plan is replaced, an unsolvable goal falls back to a backup, and a total failure falls back to reactive behaviour - so the game is playable with no planner at all."),
    ("为什么要规划器", "Why a planner",
     "如果我把对手写成每回合追玩家一格，那就是定时器，玩家两次就摸清。我要它有自己的目标、会算、算完会变卦。",
     "If the cars just followed the player one station per turn they would be a timer. I wanted opponents with their own goals that compute - and then change their minds."),
    ("知识表示在哪", "Where the KB is",
     "真正的知识表示不是把状态存起来，而是同一套事实同时喂给三个消费者：玩家、规则、规划器。",
     "The KB is not storage: it is one set of facts feeding three consumers at once - the player, the rules and the planner."),
    ("最弱一环", "The weakest link",
     "legal/1 和 PDDL 域是两份描述，靠 12 个跨世界用例对齐，而不是从一份生成另一份。",
     "legal/1 and the PDDL domain are two descriptions held together by twelve cross-checks, not derived from one another."),
]

DEMO = [
    ("赢局 13 行（expect SCORE 201）", "Winning run (expect SCORE 201)",
     "clear(l2,l3).  drive(l3).  take(wrench).  clear(l3,l1).  drive(l1).\n"
     "clear(l1,l4).  drive(l4).  drop(lamp).   take(fuse).    challenge.\n"
     "clear(l4,l5).  drive(l5).  restore."),
    ("输局（expect SCORE 25）", "Losing run (expect SCORE 25)",
     "start(lose).\n"
     "clear(l2,l3).  drive(l3).  take(wrench).  clear(l3,l1).  drive(l1).\n"
     "clear(l1,l4).  drive(l4).  drop(lamp).   take(fuse).\n"
     "wait.  wait.  wait.  wait.  wait.  wait."),
]

QA = [
    ("你的知识表示到底表示了什么？", "What does your KB represent?",
     "29 个动态谓词，每个只回答一个问题；规划器、规则、界面各读自己需要的那几个。",
     "29 dynamic predicates, each answering one question; the planner, the rules and the UI each read the few they need."),
    ("为什么不用一个大 state/1 结构？", "Why not one state/1 structure?",
     "PDDL 那边要把任意谓词读成原子，扁平事实 findall 一行就够；嵌套结构每次都要解包，还无法只改一条轨道。",
     "The PDDL side has to turn any predicate into an atom; findall over flat facts is one line, and a nested term cannot be partially retracted."),
    ("库存为什么用列表？", "Why is the inventory a list?",
     "因为要从中间抽走一件（保险丝被抢）还要算总重：select/3 抽走、foldl 求和、和 capacity(4) 比较。",
     "Because an item can be taken from the middle (the fuse is stolen) and the total weight must be summed."),
    ("随机性会不会让评分觉得你靠运气？", "Does randomness make it luck-based?",
     "四个来源全部走同一个种子流，固定种子逐位可复现，所以随机性是设计变量，不是不可靠性。",
     "All four sources draw from one seeded stream, so a fixed seed replays bit-for-bit: randomness is a design variable, not unreliability."),
    ("算术用在哪？", "Where is the arithmetic?",
     "电力结算、负重求和、分数公式、焊点到期（Exp is T + 3）、回合上限。",
     "Power accounting, weight, the score formula, weld expiry (Exp is T + 3), the turn limit."),
    ("地图是怎么画的？", "How is the map drawn?",
     "先建 15x50 字符画布，逐格写轨道、标签、车辆标记，再逐行输出；开颜色后逐字符上色。",
     "A 15x50 character canvas is built cell by cell, then printed row by row, and painted per character when colour is on."),
    ("为什么用 PDDL 而不是 Prolog 规则？", "Why PDDL instead of Prolog rules?",
     "因为我想声明世界、让它自己搜；写成规则只能表达我已经想到的策略。",
     "Because I want to declare the world and let it search; rules only encode strategies I already thought of."),
    ("哪个规划器、哪个版本、什么 PDDL？", "Which planner, which PDDL?",
     "pyperplan 2.1、PDDL 1.2、typed STRIPS；超出 STRIPS 的只有 :typing。",
     "pyperplan 2.1, PDDL 1.2, typed STRIPS; :typing is the only construct beyond plain STRIPS."),
    ("五个动作都用上了吗？", "Are all five actions used?",
     "是。623 行 transcript 的 [plan] 行里 cruise 38、cut-off 13、seize 6、pounce 2、extract 2；实际执行焊轨 2、抓人 1、抢走 2、带离 1。",
     "Yes: in the 623-line transcript the plan lines contain cruise 38, cut-off 13, seize 6, pounce 2, extract 2; what executes is two welds, one seizure, two pounces, one extraction."),
    ("为什么不给玩家建模 PDDL 动作？", "Why is the player not modelled in PDDL?",
     "玩家是被解释的，不是被规划的；每次输入等 0.5 秒规划不是游戏。",
     "The player is interpreted, not planned; half a second of planning per keystroke is not a game."),
    ("legal/1 和域会不会不一致？", "Can legal/1 and the domain disagree?",
     "会，这是最弱一环。但有 12 个用例对 130 个实例 × 5 个世界逐条比对，删掉 \\+ sealed 会让 3 个用例变红。",
     "Yes - it is the weakest link. Twelve tests compare 130 instances over five worlds, and deleting \\+ sealed turns three of them red."),
    ("为什么用 clear/2 而不是负前置？", "Why clear/2 instead of negative preconditions?",
     "sealed 是单调的；允许\"不存在焊点\"会让规划器假设轨道永远通畅。正事实必须由每个效果显式维护。",
     "sealed is monotone; a no-weld side condition would let the planner assume tracks stay open. A positive fact must be maintained by every effect."),
    ("计划什么时候过时？", "When does a plan go stale?",
     "保险丝换手、模式切换、下一步非法 —— plan_valid/0 只查这四项，不做全量重放。",
     "When the fuse changes hands, a mode changes, or the next step is illegal - four checks, no full replay."),
    ("重规划很贵，怎么办？", "Re-planning is expensive?",
     "每回合最多 2 次、三个目标依次尝试、失败切 BFS 即兴。",
     "Two calls per turn, three goals tried in order, then BFS improvisation."),
    ("无解真的存在吗？", "Can it really be unsolvable?",
     "存在：Warden 可以把自己焊在外面，联合目标不可满足。拔掉规划器现场就能看到 improvise 提示。",
     "Yes: the Warden can weld itself away and make the joint goal unsatisfiable. Pull the planner out and the improvise line appears every turn."),
    ("协作是不是写死的顺序？", "Is the collaboration scripted?",
     "不是顺序，是同一个目标：两台车在同一个 problem 里必须共同满足 and(WardenGoal, ScavengerGoal)。",
     "Not an order - one goal: both cars must satisfy and(WardenGoal, ScavengerGoal) in one problem."),
    ("对手会学习吗？", "Do the adversaries learn?",
     "不会。它们每回合重规划，这是反应不是学习；会变的是模式状态机。",
     "No. They re-plan every turn - reaction, not learning; what changes is the mode machine."),
    ("难度是不是给玩家加血条？", "Is difficulty just a health bar?",
     "不是：改的是电量/回合上限与容错次数（3/2/0），对手逻辑一行没改；hard 是 0 次容错。",
     "No: it changes power and turn caps and the number of tolerated seizures (3/2/0); the adversary logic is untouched, and hard has zero tolerance."),
    ("容错会不会削弱对手？", "Does tolerance weaken the adversary?",
     "它提高了避开对手的价值：一次被抓扣 4 电记一次走神，两次就输。",
     "It raises the value of avoiding them: a seizure costs four power and a strike, and two end the run."),
    ("保险丝为什么还要扳手？", "Why does the fuse need a wrench?",
     "让负重约束在回程也咬人，并让 drop(lamp) 变成真决策而不是装饰。",
     "So the load limit bites on the way back, and dropping the lamp becomes a decision rather than decoration."),
    ("Scavenger 为什么总在 l4？", "Why does the Scavenger camp at l4?",
     "它的 forage 目标就是保险丝所在的站；所以才有 challenge 这个对抗手段。",
     "Its forage goal is the station holding the fuse; that is why challenge exists as the counter-move."),
    ("你怎么保证换台电脑能跑？", "How do you know it runs elsewhere?",
     "源码无绝对路径、解释器可配置、找不到规划器就降级；冷机副本在无中文无空格的目录跑通过。",
     "No absolute paths, a configurable interpreter, graceful degradation, and a cold copy in a directory with no spaces or Chinese characters."),
    ("测试覆盖了什么、没覆盖什么？", "What do the tests cover, and what not?",
     "覆盖规则、legal 与域、四种结局、时限、焊点到期、负重边界、确定性；不覆盖真终端颜色、非 Windows 路径、十回合以上平衡。",
     "They cover the rules, legal versus the domain, the four endings, the deadline, weld expiry, load boundaries and determinism; not colour in a real terminal, non-Windows paths, or long-run balance."),
    ("3000 词怎么塞下这么多？", "How did you fit 3,000 words?",
     "图表不计字数：动作语义进表 1，五次验证进表 2，地图与失败局进两张图。",
     "Figures and tables are not counted: action semantics in Table 1, five runs in Table 2, the map and the loss in two figures."),
    ("这个项目最硬/最弱的部分？", "Hardest and weakest part?",
     "最硬：把世界翻译成 PDDL 的那 60 行。最弱：两份规则靠测试对齐，不靠生成。",
     "Hardest: the sixty lines that translate the world into PDDL. Weakest: two rule descriptions aligned by tests rather than by construction."),
]

RECOVERY = [
    ("规划器没装/报错", "Planner missing or broken",
     "直接把事故变成演示：\"现在我拔掉规划器，你看它退化成即兴\"。",
     "Turn the accident into the demo: \"let me pull the planner out - watch it improvise\"."),
    ("终端没颜色", "No colour",
     "一句\"颜色是可选层，逻辑不依赖它\"，继续。",
     "One line: \"colour is an optional layer\", and carry on."),
    ("脚本跑歪", "The script derails",
     "不重开，顺着讲：\"计划变了 —— 正好，你看这条 [plan] 行\"。",
     "Do not restart; narrate: \"the plan changed - look at this [plan] line\"."),
    ("6 分钟还没演输局", "Minute six, no loss yet",
     "立刻 start(lose). 然后六个 wait.。",
     "start(lose). then six wait."),
    ("被要求现场加个动作", "Asked to add an action live",
     "可以：域里加一条 :action，再改 atom_of、legal/1、write_problem/2 三处 —— 三处都要说出来。",
     "Yes: one :action in the domain, plus atom_of, legal/1 and write_problem/2 - name all three."),
    ("卡住 10 秒", "Stuck for ten seconds",
     "喝水，转去 Q9（五个动作的证据）或 Q16（协作）—— 这两条最能撑场。",
     "Sip water, go to Q9 (the five actions) or Q16 (collaboration) - those two carry the room."),
]

CHECK = [
    ("字号 16–18 pt，最后一排能看清", "Font 16-18 pt so the back row can read"),
    ("colour(on). 确认地图有颜色", "colour(on). and check the map is coloured"),
    ("python -c \"import pyperplan\" 无报错", "python -c \"import pyperplan\" runs clean"),
    ("预跑一次 swipl -f lastloop.pl -g start", "Dry run swipl -f lastloop.pl -g start"),
    ("删掉 build/ 里旧 .soln", "Delete stale build/*.soln"),
    ("transcript.txt 开在另一个标签页", "transcript.txt open in another tab"),
    ("90 秒录屏备好", "A 90-second recording ready"),
    ("手机秒表：6 分钟必须进输局", "Phone stopwatch: in the losing run by minute six"),
]

LINES = [
    ("对手聪明吗？", "Is the adversary smart?", "\"它不是聪明，它是会算 —— 聪明的是它算的东西每次都不同。\"",
     "\"It is not smart, it computes - and what it computes is different every time.\""),
    ("玩家在对抗什么？", "What is the player fighting?", "\"一条会变的路。\"", "\"A road that changes under them.\""),
    ("最硬的代码？", "Hardest code?", "\"把世界翻译成 PDDL 的那 60 行。\"", "\"The sixty lines that translate the world into PDDL.\""),
]


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def pair(zh, en, cls=""):
    return ('<div class="pair %s"><div class="zh">%s</div><div class="en">%s</div></div>'
            % (cls, zh, en))


def build():
    parts = []
    parts.append('<!doctype html>')
    parts.append('<html lang="zh-CN">')
    parts.append('<head>')
    parts.append('<meta charset="utf-8">')
    parts.append('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
    parts.append('<meta name="color-scheme" content="light dark">')
    parts.append('<title>The Last Loop - 答辩预案 / Viva plan</title>')
    parts.append('<style>%s</style>' % CSS)
    parts.append('</head>')
    parts.append('<body class="mode-both">')

    parts.append('<header>')
    parts.append('<h1>The Last Loop · 答辩预案 <span class="sub">Viva plan</span></h1>')
    parts.append('<p class="sub">JC4002 · 10 分钟口语答辩 · 15 分 · 手机版（可离线）</p>')
    parts.append('<nav class="lang" aria-label="Language">'
                 '<button type="button" data-set-lang="both">双语 Both</button>'
                 '<button type="button" data-set-lang="zh">中文</button>'
                 '<button type="button" data-set-lang="en">English</button>'
                 '</nav>')
    parts.append('</header>')

    parts.append('<main>')

    # 30 seconds
    parts.append('<h2>30 秒版 · The 30-second version</h2>')
    parts.append(pair(
        "这是一个 PDDL 驱动的文字冒险：五站单向环线、24 个回合、28 格电，"
        "把夜市站台的保险丝送到变电站；两辆失控的维修车由 pyperplan 规划，"
        "每一步都由 Prolog 的 <code>legal/1</code> 复核 —— 规划器提议，游戏裁决。",
        "A PDDL-driven text adventure: five one-way stations, 24 turns and 28 units of power to "
        "carry a fuse from the night market to the substation, while two runaway cars are planned "
        "by pyperplan and every step is re-checked by <code>legal/1</code> - the planner proposes, "
        "the game disposes."))

    # timeline
    parts.append('<h2>时间轴 · Timeline</h2>')
    for t, zh_t, en_t, zh, en in TIMELINE:
        parts.append('<div class="card"><h3><span class="tag">%s</span>%s / %s</h3>%s</div>'
                     % (t, zh_t, en_t, pair(zh, en)))

    # script
    parts.append('<h2>要说的六句话 · Six things to say</h2>')
    for zh_t, en_t, zh, en in SCRIPT:
        parts.append('<div class="card"><h3>%s / %s</h3>%s</div>' % (zh_t, en_t, pair(zh, en)))

    # demos
    parts.append('<h2>演示命令 · Demo commands</h2>')
    for zh_t, en_t, code in DEMO:
        parts.append('<div class="card"><h3>%s / %s</h3><pre><code>%s</code></pre></div>'
                     % (zh_t, en_t, esc(code)))

    # QA
    parts.append('<h2>25 个预演问题 · 25 rehearsed questions</h2>')
    for i, (zh_q, en_q, zh_a, en_a) in enumerate(QA, 1):
        parts.append('<details><summary><span class="q">%d. %s / %s</span></summary>'
                     '<div class="ans">%s</div></details>'
                     % (i, zh_q, en_q, pair(zh_a, en_a)))

    # recovery
    parts.append('<h2>翻车预案 · Recovery</h2>')
    for zh_t, en_t, zh, en in RECOVERY:
        parts.append('<div class="card"><h3>%s / %s</h3>%s</div>' % (zh_t, en_t, pair(zh, en)))

    # checklist
    parts.append('<h2>上场前 10 分钟 · Ten minutes before</h2>')
    parts.append('<ul>')
    for zh, en in CHECK:
        parts.append('<li><span class="zh">%s</span><span class="en"> / %s</span></li>' % (zh, en))
    parts.append('</ul>')

    # one-liners
    parts.append('<h2>一句话备答 · One-liners</h2>')
    for zh_t, en_t, zh, en in LINES:
        parts.append('<div class="card"><h3>%s / %s</h3>%s</div>' % (zh_t, en_t, pair(zh, en)))

    parts.append('<footer>'
                 'The Last Loop v1.8.0 · 完整版见 docs/PRESENTATION.md（382 行）· '
                 'Full version: docs/PRESENTATION.en.md'
                 '</footer>')
    parts.append('</main>')
    parts.append('<script>%s</script>' % JS)
    parts.append('</body></html>')
    return '\n'.join(parts)


def main():
    html = build()
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(html)
    print('wrote', OUT, len(html), 'chars', os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
