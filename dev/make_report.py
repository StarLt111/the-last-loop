# -*- coding: utf-8 -*-
"""Build report.docx (and the map figure) for The Last Loop."""
import os
import re
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
OUT = GAME

# ----------------------------------------------------------------- figure
def make_map_png(src, dst):
    lines = [l.rstrip('\r\n').rstrip() for l in open(src, encoding='utf-8')]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    font = ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf', 15)
    cw, ch = font.getbbox('M')[2] - font.getbbox('M')[0], 19
    pad = 10
    w = int(cw * max(len(l) for l in lines) + 2 * pad)
    h = int(ch * len(lines) + 2 * pad)
    img = Image.new('RGB', (w, h), 'white')
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        d.text((pad, pad + i * ch), line, fill='black', font=font)
    img.save(dst)
    return dst

MAP_PNG = os.path.join(HERE, 'fig1.png')
LOSE_PNG = os.path.join(HERE, 'fig2.png')

# ----------------------------------------------------------------- helpers
doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.4)
sec.right_margin = Cm(2.4)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.12

BODY = []          # counted words
CAPTIONS = []

def para(text, count=True, style_name=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         size=None, bold=False, italic=False, space_before=0, space_after=6):
    p = doc.add_paragraph(style=style_name) if style_name else doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if count:
        BODY.append(text)
    return p

def heading(text, size=13, space_before=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(size)
    r.font.name = 'Times New Roman'
    r.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
    BODY.append(text)
    return p

def code_block(text):
    for line in text.split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.left_indent = Cm(0.6)
        r = p.add_run(line if line else ' ')
        r.font.name = 'Consolas'
        r.font.size = Pt(8.5)

def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9)
    CAPTIONS.append(text)

def table(rows, widths=None, font_size=8.5, head=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ''
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.space_before = Pt(1)
            r = p.add_run(cell_text)
            r.font.size = Pt(font_size)
            r.font.name = 'Times New Roman'
            if i == 0 and head:
                r.bold = True
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    return t

# ----------------------------------------------------------------- content
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
r = p.add_run('The Last Loop')
r.bold = True
r.font.size = Pt(20)

para('A PDDL-driven text adventure in SWI-Prolog', count=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, space_after=2)
para('JC4002 Knowledge Representation - Group Assessment 2026/2027',
     count=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=10, space_after=14)

# ---- 1
heading('1  The Game', space_before=2)
para(
 'The Last Loop is a single-player text adventure set at 23:47 on a five-station one-way rail '
 'loop whose substation has gone dark. The player is the night inspector; their inspection car '
 'sits at the Old Foundry (l2), and the only spare ceramic fuse left on the loop is on the '
 'night-market platform at l4. To put the loop back on the grid the inspector must reach l4, '
 'pick up the fuse, carry it round the loop and seat it in the substation at l5 - and the fuse '
 'will not seat without the insulated wrench that is lying on the depot platform at l3. Nothing '
 'on the loop is free: every move burns power, the car can carry only four kilograms, and '
 'midnight closes the line after twenty-four turns.')
para(
 'Two autonomous maintenance cars are still running, and neither of them is on the inspector\'s '
 'side. The Warden welds tracks shut and seizes vehicles; the Scavenger wants the fuse for '
 'itself and will rip it out of the inspector\'s car and leave the loop with it. Both cars are '
 'controlled by a STRIPS planner (pyperplan) that is invoked from Prolog every time the world '
 'moves out from under their plan, so the adversaries are not scripted: they react to where the '
 'fuse is, to which tracks have been welded, and to each other. A game lasts ten to twenty-four '
 'turns and ends one of four ways - one win, three losses. A seizure is '
 'not the end of a run: the car is towed back to Central Junction, the fuse drops where it was '
 'taken, four units of power are gone and a strike goes on the record, so a mistake costs a lot '
 'but does not end the run until the strikes run out.')

# ---- 2
heading('2  Running the Game')
para(
 'The game needs SWI-Prolog (developed and tested with 9.2.9, x64) and Python 3.10 or newer '
 'with pyperplan 2.1 installed. The game file and the domain file live in one directory; the '
 'planner package may sit in a vendor/ directory beside the game directory or up to three levels '
 'above it, or its location may be given directly. Two things have to be set up before the first '
 'move: the interpreter that has pyperplan must be named, either by putting it on the PATH or by '
 'exporting LASTLOOP_PYTHON (for example LASTLOOP_PYTHON=/usr/bin/python3), and, if pyperplan is '
 'not installed in that interpreter, the directory that contains it has to be reachable - as '
 'vendor/ near the game or through LASTLOOP_VENDOR - so that the game can put it on PYTHONPATH '
 'for the planner process. If neither is found the '
 'game does not fail: it prints a note and the two cars fall back to reactive behaviour, so the '
 'adventure stays playable without any planner at all.')
para(
 'The game is started with  swipl -f lastloop.pl -g start  (or ./run.sh) or, from the Prolog '
 'prompt, by consulting the file and typing start. Calling reset_state/0 and then start. gives a clean '
 'second game; start/0 itself always resets first, prints the command list and draws '
 'the map. Generated problems and the planner log go to $LASTLOOP_BUILD, so the checkout can '
 'be read-only. Commands are typed with a full stop, as in drive(l3). or take(fuse).; look, map, '
 'status, inventory, history, colour(on/off), seed(N), easy./normal./hard. and start(Tag) are '
 'free and do not '
 'consume a turn, while drive, take, drop, restore, clear(A,B), challenge and use(battery) do. '
 'start(win|lose|recover|deadline) replays the fixed demonstrations of Section 5.')

# ---- 3
heading('3  The Prolog Knowledge Base')
heading('3.1  Dynamic facts', size=11, space_before=8)
para(
 'Every piece of mutable state is a dynamic fact asserted and retracted during play: here/1 '
 '(where the player is), at/2 (which item is on which platform), inventory/1 (the player\'s '
 'list), av_at/2 and av_mode/2 (adversary position and current plan mode), av_holds/2 (a car '
 'that has taken the fuse), sealed/3 (a welded track together with the turn on which the weld '
 'cools), turns/1, energy/1, score/1, game_over/1, plan/1 and plan_ctx/1 (the current joint '
 'plan and the world it was made for), plan_source/1, replans/1, turn_budget/1 and log/1 (the '
 'event history replayed by history.), plus six facts that parameterise a run (difficulty/1, '
 'power_cap/1, turn_limit/1, strike_limit/1, strikes/1, scenario/1). Nothing is a '
 'compound '
 'structure: the state is a flat set of facts the planner-facing code reads '
 'directly. reset_state/0 retracts them all and '
 're-asserts the initial world, and it also re-seeds the random number generator, so a fresh '
 'game is bit-for-bit reproducible.')

heading('3.2  Inventory, weight and arithmetic', size=11, space_before=8)
para(
 'The inventory is a genuine list, not a flag: inventory/1 holds a list of item atoms, take/1 '
 'inserts at the front, drop/1 uses select/3, and the fuse is stolen by removing exactly one '
 'element from the middle of that list. Weights are facts, item(fuse,2,\'ceramic fuse\') and so '
 'on, and the arithmetic that matters is computed rather than stored: total_weight/1 folds '
 'over the list with foldl/4, carrying/2 compares the total with capacity(4) before a take is '
 'allowed, and the drop is refused if the item is not carried. So the winning route drops the '
 'hand lamp at l4 first: wrench, fuse and lamp are five kilograms against a limit of four.')

heading('3.3  The turn economy', size=11, space_before=8)
para(
 'Actions are priced by a single table, cost(drive,2), cost(take,1), cost(drop,1), '
 'cost(restore,1), cost(use,0), cost(wait,0), cost(clear,2) and cost(challenge,2), and every '
 'turn action pays its price out of '
 'energy/1 before advance_turn/0 runs. advance_turn/0 is the whole game clock: it increments '
 'turns/1, lets welds expire (sealed/3 stores an expiry turn and expire_seals/0 removes the ones '
 'that have cooled), updates the two adversary modes, resets the per-turn replanning budget, '
 'checks the twenty-four-turn deadline, then runs the adversary phase, one random event and the '
 'status line. Running out of power is not an instant loss but a trap: a car with no '
 'power can still wait but cannot drive, so the deadline arrives first. Scoring is arithmetic on '
 'the final state: a win is worth 100 plus four points per unit of power left plus three points '
 'for every turn under the limit, minus five per strike on the record (the reference winning run '
 'scores 201), while the three losses score 25, 15 and 5.')

heading('3.4  Uncertainty', size=11, space_before=8)
para(
 'Chance enters in four places. Each car draws a temper per run, and a car whose plan is used '
 'up sweeps on with probability 0.55. Every turn draws random_float/1 once and, below 0.12, welds a '
 'randomly chosen open track shut for three turns (a signal fault); below 0.24 it takes a unit '
 'of power away (track debris); below 0.32 it restores two units once (a forgotten battery '
 'pack); otherwise nothing happens. The Warden\'s patrol target, when it has no fuse to chase, '
 'is drawn with random_member/2 from the stations it is not standing at. Because the draws go '
 'through SWI-Prolog\'s global random state, seed/1 fixes the dice for a demonstration and '
 'start/0 always begins from seed 1, the seed of the win demonstration, which is what makes '
 'the transcript reproducible.')

heading('3.5  The interface', size=11, space_before=8)
para(
 'The map is drawn, not printed: map/0 allocates a fifteen-by-fifty character canvas with '
 'blank_canvas/3, walks the six tracks with edge_cells/4 to lay down the two triangles that meet '
 'at Central Junction, draws each station label from its coordinates with place_label/5, and '
 'then stamps @ for the player, W for the Warden and S for the Scavenger on top. Welded tracks '
 'are drawn as x. The result is the picture in Figure 1, which is regenerated from the live '
 'state every time it is called, so a player can watch the Warden cut the loop in half. The '
 'status line under each turn reports turn, power, load, position, both adversary modes and the strikes left; '
 'look/0 describes the platform, its items, the open tracks and who else is standing there; '
 'history/0 replays the event log. The canvas is painted rather than printed: every marker and '
 'every welded sleeper carries its own attribute, the status line turns red the moment either car '
 'hunts, and the escapes are only written where the terminal is known to understand them, so a '
 'redirected transcript stays plain text.')

doc.add_picture(MAP_PNG, width=Cm(9.6))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption('Figure 1: the screen a player gets from start. - the map, the track legend, the '
        'status line and the output of look/0, captured from a Windows terminal with colour on. '
        'Two one-way triangles share Central Junction (l1); the player (@) starts at Old Foundry '
        '(l2), the Warden (W) at l1 and the Scavenger (S) at the depot (l3).')

heading('3.6  Winning and losing', size=11, space_before=8)
para(
 'game_over/1 carries the reason, and ending/1 turns it into prose: won (the fuse is seated at '
 'l5 with the wrench in hand), caught (the Warden executed seize next to the player), fuse_lost '
 '(the Scavenger took the fuse and executed extract at the substation siding) and deadline '
 '(turn twenty-five arrived with the loop still dark). The three losses are deliberately not '
 'contradictory: seize and extract both set game_over/1 at most once because each checks for an '
 'existing reason first, and the deadline check only runs when no other ending has fired.')

# ---- 4
heading('4  The PDDL Adversaries')
heading('4.1  The domain', size=11, space_before=8)
para(
 'The adversary domain is PDDL 1.2 typed STRIPS, five actions (Table 1). The only construct '
 'beyond plain STRIPS is :typing - there are no numeric fluents, no conditional effects, no '
 'durative actions and no quantified preconditions. Types are station, vehicle, '
 'av and mv - vehicle, and warden and scavenger - av, so the Warden can only seize and cut off '
 'while the Scavenger can only pounce and extract; the planner therefore cannot invent a '
 'capability that the narrative does not have. Negative preconditions are avoided by carrying a '
 'positive clear/2 predicate for every open track, and the Warden\'s weld is the monotone '
 'predicate sealed/2, which no action ever deletes: a plan may close a track but never re-opens '
 'one. has-fuse/1, escaped/1 and exit/1 give the planner a symbolic view of the fuse and of the '
 'only way off the loop.')

table([
 ['Action', 'Parameters', 'Precondition', 'Effect'],
 ['cruise', '?v - av, ?from ?to - station', 'at(?v,?from), link(?from,?to), clear(?from,?to)',
  'at(?v,?to), not at(?v,?from)'],
 ['cut-off', '?w - warden, ?a ?b - station', 'at(?w,?a), link(?a,?b), clear(?a,?b)',
  'sealed(?a,?b), not clear(?a,?b)'],
 ['seize', '?w - warden, ?p - mv, ?s - station', 'at(?w,?s), at(?p,?s)',
  'caught(?p)'],
 ['pounce', '?s - scavenger, ?p - mv, ?x - station', 'at(?s,?x), at(?p,?x), has-fuse(?p)',
  'has-fuse(?s), not has-fuse(?p)'],
 ['extract', '?s - scavenger, ?x - station', 'at(?s,?x), exit(?x), has-fuse(?s)',
  'escaped(?s), not at(?s,?x), not has-fuse(?s)'],
], widths=[1.8, 4.2, 5.6, 4.4], font_size=8)
caption('Table 1: the five STRIPS actions of adversary_domain.pddl and what each one does to the '
        'world.''')

heading('4.2  Generating the problem', size=11, space_before=8)
para(
 'The problem is never edited by hand. write_problem/2 serialises the live Prolog state into '
 'PDDL: the objects block is the five stations, w1 as a warden, s1 as a scavenger and p1 as the '
 'player\'s car; the init block is every link, every track that is not currently welded (as '
 'clear/2), the position of both cars and of the player, exit(l5), and the fuse wherever it '
 'happens to be - on a platform, in the player\'s car or in the Scavenger\'s. The goal block is '
 'the joint goal. Each call writes to a fresh file, build/problem_N.pddl, so the solution file '
 'that pyperplan writes next to it can never be confused with the previous one; the baseline '
 'problem the brief asks for is written once by start/0 into adversary_problem.pddl.')

heading('4.3  The planner bridge', size=11, space_before=8)
para(
 'solve/2 runs pyperplan with process_create/3 and process_wait/2, wrapped in '
 'call_with_time_limit/2 and catch/3 so that a missing interpreter, a crashed planner or a '
 'time-out all degrade into a failed plan rather than an exception. Backends are tried in order: '
 'a pyperplan executable on the PATH, then python or py from LASTLOOP_PYTHON, PYTHON or the '
 'PATH, and the first one that works is cached in planner_backend/1 for the rest of the game. '
 'The solution file is a list of PDDL s-expressions, not Prolog terms, so the game contains a '
 'small tokeniser and recursive-descent reader (scan_tokens/2, sexp_parse/3) that turns '
 '(cut-off w1 l1 l2) into cut_off(w1,l1,l2). The .soln file is deleted before every run, which '
 'removes the known defect of the supplied pyperplan_runner.pl, where a stale solution would be '
 'read back as if it were fresh.')

heading('4.4  Executing and validating a plan', size=11, space_before=8)
para(
 'A joint plan is executed interleaved, one step per adversary per turn: execute_round/4 walks '
 'the plan, skips any step whose actor has already moved this turn, and applies the first step '
 'of each car. Before a step is applied it is checked against the live world by legal/1, which '
 're-implements every precondition of the domain in Prolog - a cruise needs the car to be where '
 'the plan thinks it is, a real track and an unwelded one; a cut-off needs the same; a seize '
 'needs the Warden and the player to be at the same station; a pounce needs the Scavenger next '
 'to a player who is actually carrying the fuse; an extract needs the fuse and the substation '
 'siding. If any check fails the whole round is abandoned as stale, the plan is dropped and the '
 'adversaries re-plan. This is the action-validity mechanism the brief asks for: the planner '
 'proposes and the game disposes.')

heading('4.5  Staleness, backup plans and no solution', size=11, space_before=8)
para(
 'Re-planning is expensive, so a plan is kept while it is still believable. plan_valid/0 accepts '
 'the current plan when it is non-empty, the fuse has not changed hands, neither adversary has '
 'been forced into a new mode, and its next step is still legal; anything else counts as '
 'obsolete and triggers a fresh planning call. The per-turn budget of two calls (turn_budget/1, '
 'spent by spend_budget/1 and counted in replans/1) keeps a pathological world from stalling the '
 'game.')
para(
 'When the world does need a plan, goal_candidates/1 offers the planner three goals in order: '
 'the joint goal and(WardenGoal, ScavengerGoal), then the Warden\'s goal alone, then the '
 'Scavenger\'s. A welded track can genuinely make the joint goal unachievable - the Warden can '
 'cut itself off from the player - so falling back to one adversary\'s goal keeps at least one '
 'car intelligent instead of freezing both. If all three calls fail, or the budget is gone, the '
 'game prints that the adversaries improvise and switches to fallback_round/0: the Warden heads '
 'for the player (or a random patrol station) and seizes if it arrives, while the Scavenger heads '
 'for the fuse and drives to l5 to extract once it holds it. Route finding there is a '
 'breadth-first search over the open tracks (bfs/3), so even with no planner the cars keep moving.')

heading('4.6  Plan dynamics and collaboration', size=11, space_before=8)
para(
 'The adversaries evolve because their goals change with the world, and the change of goal is '
 'what forces a new plan. update_modes/0 keeps a small state machine: with the fuse still on a '
 'platform the Warden is in patrol and the Scavenger in forage; the moment the player picks the '
 'fuse up they switch to hunt and raid; if the Scavenger takes the fuse they switch again, to '
 'intercept and escape. In the transcript the same two cars first plan for and(sealed(l1,l2), '
 'at(s1,l4)), then for and(sealed(l1,l4), at(s1,l4)), then for and(sealed(l4,l5), at(s1,l4)): '
 'the Warden shuts a different link each time and the Scavenger walks towards the fuse. Once the '
 'fuse is in the player\'s car the goals become caught(p1) and has-fuse(s1), and in the losing '
 'run they end as escaped(s1). The switch is visible and changes the plan '
 'length, the targets and the order of moves.')
para(
 'Collaboration falls out of the joint goal rather than out of a script: because both adversaries '
 'are planned for in one problem, pyperplan produces plans in which one car\'s move depends on '
 'the other\'s, for example cruise(w1,l5,l1), cruise(w1,l1,l4), cruise(s1,l3,l1), '
 'cruise(s1,l1,l4), seize(w1,p1,l4), pounce(s1,p1,l4): the Warden drives the long way round to '
 'pin the player down at the night market while the Scavenger cuts across to take the fuse from '
 'the same platform. Neither of those six steps makes sense for one car alone, which is exactly '
 'the property the marking scheme asks for.')

# ---- 5
heading('5  Evaluation')
para(
 'Every code path was exercised. Table 2 summarises five runs, each started from a fresh '
 'reset_state/0 and checked against its log. Thirty-seven unit '
 'tests back it up: twenty-five pin the rules, twelve compare legal/1 with the domain over '
 'every action instance. The winning route '
 'is nine turns long and spends two welded '
 'tracks and one recapture on the way; it leaves fourteen units of power, which is what pays for '
 'the slack a player needs - forget the wrench, waste a drive or lose the fuse for good and the '
 'run is lost instead. Figure 2 is the tail of the losing run: the joint plan is replaced and '
 'extract takes the fuse off the loop.')

table([
 ['Run', 'Outcome', 'Turns', 'What it exercises'],
 ['clean run (start(win))', 'win, score 201', '9/24', 'joint plans, welds, recapture, sweeps'],
 ['run after a seizure', 'win, score 163', '12/24', 'setback, strikes, replan, recovery'],
 ['idle with the fuse', 'fuse_lost, score 25', '9/24', 'pounce, extract, mode change'],
 ['sit still', 'deadline, score 5', '24/24', 'clock, welds expiring, fallback'],
 ['no planner on the machine', 'still playable', '-', 'reactivity, BFS, degradation'],
], widths=[5.0, 3.6, 1.8, 5.6], font_size=8.5)
caption('Table 2: five runs covering two wins, two losses and the planner-free mode.')

doc.add_picture(LOSE_PNG, width=Cm(10.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption('Figure 2: the closing turns of start(lose). The Scavenger has already pounced; here the '
        'joint plan and(sealed(l4,l5),escaped(s1)) is replaced, the Warden drives on, and extract '
        'takes the fuse off the loop at l5 - which is what the losing condition is built on.')

para(
 'Planning costs 0.30 to 0.63 seconds per call, and a winning game makes fifteen calls, about five '
 'seconds inside pyperplan: the price of a fresh joint plan whenever the world changes, kept in '
 'check by the staleness test in Section 4.5. Twelve seeds were checked: the same route wins or '
 'loses depending on whether a signal fault welds the night-market link, and none produced an '
 'exception, a planner hang or an illegal action.')

# ---- 6
heading('6  Limitations and Future Work')
para(
 'The main weakness is that there are two descriptions of the same rules: the PDDL domain and '
 'the Prolog legal/1 predicate. They agree today, and the twelve instance tests keep them '
 'honest, but a change to one still has to be mirrored in the other by hand. Secondly, the '
 'difficulty is knife-edge by design; a novice may lose '
 'the first game to a weld they did not see coming, and a larger power budget would soften that '
 'without touching the planner. Thirdly, the interface is still text only; a browser console '
 'ships beside the game as an optional extra, but it is not part of the submission and folding '
 'it in is the next step. Finally, the '
 'theft ending depends on where the Warden is, so it is rarer than the other two.')

# ---- 7
heading('7  References')
refs = [
 '[1] R. E. Fikes and N. J. Nilsson. 1971. STRIPS: A new approach to the application of theorem '
 'proving to problem solving. Artificial Intelligence 2, 3-4 (1971), 189-208.',
 '[2] Malte Helmert. 2006. The Fast Downward planning system. Journal of Artificial Intelligence '
 'Research 26 (2006), 191-246.',
 '[3] Drew McDermott, Malik Ghallab, Adele Howe, Craig Knoblock, Ashwin Ram, Manuela Veloso, '
 'Daniel Weld, and David Wilkins. 1998. PDDL - The Planning Domain Definition Language. '
 'Technical Report CVC TR-98-003, Yale Center for Computational Vision and Control.',
 '[4] Yusra Alkhazraji, Matthias Frorath, Markus Grutzner, Malte Helmert, Thomas Liebetraut, '
 'Robert Mattmuller, Manuela Ortlieb, Jendrik Seipp, Tobias Springenberg, Philip Stahl, and Jan '
 'Wulfing. 2020. Pyperplan (version 2.1) [Computer software]. Retrieved from '
 'https://github.com/aibasel/pyperplan',
 '[5] Jan Wielemaker, Tom Schrijvers, Markus Triska, and Torbjorn Lager. 2012. SWI-Prolog. '
 'Theory and Practice of Logic Programming 12, 1-2 (2012), 67-96.',
]
for ref in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)
    r = p.add_run(ref)
    r.font.size = Pt(9.5)

# word count
words = sum(len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.]*", t)) for t in BODY)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(16)
r = p.add_run('Word count: %d (excluding references, figures, tables and captions).' % words)
r.italic = True
r.font.size = Pt(9.5)

os.makedirs(OUT, exist_ok=True)
doc.save(os.path.join(OUT, 'report.docx'))
print('words:', words)
print('saved', os.path.join(OUT, 'report.docx'))
