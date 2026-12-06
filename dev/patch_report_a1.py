import io

p = r'D:\Program Files\Develope\知识表示\TheLastLoop\dev\make_report.py'
s = io.open(p, encoding='utf-8').read()

edits = []

edits.append((
    "'midnight closes the line after twenty turns.')",
    "'midnight closes the line after twenty-four turns.')"))

edits.append((
    """ 'fuse is, to which tracks have been welded, and to each other. A game lasts between eight and '
 'twenty turns, and there are four ways to end it - one win and three losses.')""",
    """ 'fuse is, to which tracks have been welded, and to each other. A game lasts between ten and '
 'twenty-four turns, and there are four ways to end it - one win and three losses. A seizure is '
 'not the end of a run: the car is towed back to Central Junction, the fuse drops where it was '
 'taken, four units of power are gone and a strike goes on the record, so the inspector can make '
 'a mistake and still win - until the strikes run out, and a difficulty setting decides how many '
 'there are.')"""))

edits.append((
    """ 'the map. Commands are typed with a full stop, as in drive(l3). or take(fuse).; look, map, '
 'status, inventory, history and seed(N) are free and do not consume a turn, while drive, '
 'take, drop, restore and use(battery) do.')""",
    """ 'the map. Commands are typed with a full stop, as in drive(l3). or take(fuse).; look, map, '
 'status, inventory, history, seed(N), easy./normal./hard. and start(Tag) are free and do not '
 'consume a turn, while drive, take, drop, restore, clear(A,B), challenge and use(battery) do. '
 'start(win), start(lose), start(recover) and start(deadline) replay the four fixed '
 'demonstrations of Section 5 from their own seed.')"""))

edits.append((
    """ 'plan and the world it was made for), plan_source/1, replans/1, turn_budget/1 and log/1 (the '
 'event history replayed by history.). Nothing is stored in the Prolog database as a compound '""",
    """ 'plan and the world it was made for), plan_source/1, replans/1, turn_budget/1 and log/1 (the '
 'event history replayed by history.), plus the six facts that parameterise a run: difficulty/1, '
 'power_cap/1, turn_limit/1, strike_limit/1, strikes/1 and scenario/1. Nothing is stored in the '
 'Prolog database as a compound '"""))

edits.append((
    "reset_state/0 retracts all eighteen predicates and ",
    "reset_state/0 retracts all twenty-four predicates and "))

edits.append((
    """ 'Actions are priced by a single table, cost(drive,2), cost(take,1), cost(drop,1), '
 'cost(restore,1), cost(use,0) and cost(wait,0), and every turn action pays its price out of '""",
    """ 'Actions are priced by a single table, cost(drive,2), cost(take,1), cost(drop,1), '
 'cost(restore,1), cost(use,0), cost(wait,0), cost(clear,2) and cost(challenge,2), and every '
 'turn action pays its price out of '"""))

edits.append((
    " 'checks the twenty-turn deadline, then runs the adversary phase, one random event and the '",
    " 'checks the twenty-four-turn deadline, then runs the adversary phase, one random event and the '"))

edits.append((
    """ 'the final state: a win is worth 100 plus four points per unit of power left plus three points '
 'for every turn under the limit (the reference winning run scores 140), while the three losses '
 'score 25, 15 and 5.')""",
    """ 'the final state: a win is worth 100 plus four points per unit of power left plus three points '
 'for every turn under the limit, minus five per strike on the record (the reference winning run '
 'scores 198), while the three losses score 25, 15 and 5.')"""))

edits.append((
    " 'start/0 always begins from seed 20261206, which is what makes the transcript reproducible.')",
    " 'start/0 always begins from seed 9, the seed of the win demonstration, which is what makes '\n"
    " 'the transcript reproducible.')"))

edits.append((
    " '(turn twenty-one arrived with the loop still dark).",
    " '(turn twenty-five arrived with the loop still dark)."))

edits.append((
    """para(
 'The implementation was exercised on every code path that matters. Table 2 summarises five '
 'runs; each was started from a fresh reset_state/0 and each was checked against the transcript '
 'or the log that the run produced. The winning route is eight turns long, which leaves one unit '
 'of power to spare, so the game is genuinely tight: spending one turn on anything unnecessary '
 '(including a single wasted drive) loses it.')""",
    """para(
 'The implementation was exercised on every code path that matters. Table 2 summarises five '
 'runs; each was started from a fresh reset_state/0 and each was checked against the transcript '
 'or the log that the run produced. The winning route is ten turns long and spends two welded '
 'tracks and one recapture on the way; it leaves fourteen units of power, which is what pays for '
 'the slack a player needs - forget the wrench, waste a drive or lose the fuse for good and the '
 'run is lost instead.')"""))

edits.append((
    """table([
 ['Run', 'Outcome', 'Turns', 'What it exercises'],
 ['wrench, fuse, substation', 'win, score 140', '8/20', 'plan, replan, joint goals, map'],
 ['idle with the fuse at l4', 'caught, score 15', '9/20', 'seize, staleness, replan'],
 ['idle again (seed 6)', 'fuse_lost, score 25', '13/20', 'pounce, extract, mode change'],
 ['twenty waits', 'deadline, score 5', '20/20', 'clock, welds expiring, fallback'],
 ['no planner on the machine', 'still playable', '-', 'reactivity, BFS, degradation'],
], widths=[5.0, 3.6, 1.8, 5.6], font_size=8.5)""",
    """table([
 ['Run', 'Outcome', 'Turns', 'What it exercises'],
 ['clean run (start(win))', 'win, score 198', '10/24', 'joint plans, welds, recapture, map'],
 ['run after a seizure', 'win, score 166', '11/24', 'setback, strikes, replan, recovery'],
 ['idle with the fuse', 'fuse_lost, score 25', '9/24', 'pounce, extract, mode change'],
 ['sit still', 'deadline, score 5', '24/24', 'clock, welds expiring, fallback'],
 ['no planner on the machine', 'still playable', '-', 'reactivity, BFS, degradation'],
], widths=[5.0, 3.6, 1.8, 5.6], font_size=8.5)"""))

edits.append((
    "caption('Table 2: five runs covering the win, the three losses and the planner-free mode.')",
    "caption('Table 2: five runs covering two wins, two losses and the planner-free mode.')"))

edits.append((
    """para(
 'Planning costs between 0.44 and 0.53 seconds per call on the machine used here, and a winning '
 'game makes seven calls, so about three and a half of the eight turns\\' worth of wall-clock time '
 'is spent inside pyperplan.""",
    """para(
 'Planning costs between 0.30 and 0.63 seconds per call on the machine used here, and a winning '
 'game makes fifteen calls, about five seconds of wall-clock time spent inside pyperplan."""))

for old, new in edits:
    if old not in s:
        print('MISS:', old[:60].replace('\n', ' '))
    s = s.replace(old, new, 1)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched')
