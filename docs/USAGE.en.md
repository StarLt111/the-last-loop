# The Last Loop — User Guide (English)

**Language / 语言:** English · [中文](USAGE.md)

Everything needed to install, run, demonstrate and debug the game. For one command at a time,
with its cost and its failure messages: [`OPERATIONS.en.md`](OPERATIONS.en.md).

---

## 1. Requirements

| Item | Version | Notes |
|---|---|---|
| SWI-Prolog | 9.2.x (tested 9.2.9, x64) | `swipl` on the PATH |
| Python | 3.10+ (tested 3.12) | only for the planner |
| pyperplan | 2.1 | STRIPS planner, run as a subprocess |

Nothing else is required. The game degrades gracefully: with no planner it prints one note
and the two cars switch to reactive breadth-first behaviour, so the adventure stays
playable.

## 2. Making sure the game finds the planner

The game looks for the interpreter in this order:

1. `pyperplan` as an executable on the PATH;
2. `LASTLOOP_PYTHON`;
3. `PYTHON`;
4. `python` on the PATH;
5. `py`.

The pyperplan package is found as `LASTLOOP_VENDOR`, or else a `vendor/` directory beside
the game directory or up to three levels above it.

```bash
# A: pyperplan installed in the default interpreter
pip install pyperplan

# B: a vendor directory (what the repository layout assumes)
export LASTLOOP_VENDOR=/path/to/vendor      # contains pyperplan/

# C: a specific interpreter
export LASTLOOP_PYTHON=/usr/bin/python3
```

The first call prints `[planner] python(...)` once, which tells you which backend was
cached for the rest of the run.

## 3. Starting and restarting

```bash
swipl -f lastloop.pl -g start      # straight into the game
```

```
?- [lastloop].
true.
?- start.
```

- `start.` always resets first: command list, map, opening description.
- `start(win).` `start(lose).` `start(recover).` `start(deadline).` open a fixed
  demonstration; `start(easy).` and friends open a difficulty.
- `reset_state.` gives a clean second game without printing the banner again.
- Restarting inside a running session (`easy.`, `demo(win).`, ...) reseeds the dice and runs the
  same initialisation as `swipl ... -g "start(Tag)"`, so a scenario plays out identically from
  either entry point.
- `quit.` leaves the loop.

### Running without writing into the checkout

`swipl -f lastloop.pl -g start` writes two things next to the game: the generated
problem files (`build/problem_N.pddl` plus the `.soln` pyperplan leaves behind) and
`build/planner.log`. On Windows the variable wants a **native** path (`D:/llbuild`); an MSYS
path such as `/tmp/...` cannot be resolved by the Windows build of SWI, and the game warns once
and falls back to `build/` next to the source. Point `LASTLOOP_BUILD` somewhere else and they go
there instead, so
the game also runs from a read-only copy of the source tree:

```bash
LASTLOOP_BUILD=/tmp/lastloop swipl -f lastloop.pl -g start
```

`./run.sh` (POSIX) and `run.cmd` (Windows) do exactly that, with a default of
`<temp>/lastloop-build`; anything you pass on the command line is forwarded to swipl.
If the directory cannot be created the game says so once and falls back to `build/`
next to the game.

### 3.1 When it will not start

| Symptom | Cause | What to do |
|---|---|---|
| Double-clicking `run.cmd` flashes a window and nothing else | the script could not find an interpreter and simply exited | the current `run.cmd` prints the reason and waits for a key; install SWI or drop in a portable copy |
| `'swipl' is not recognized as an internal or external command` | no SWI-Prolog on the Windows `PATH` | tick *add to PATH* when installing, or do not touch `PATH` at all and use `run.cmd`, which also looks in `swipl\`, `vendor\swipl\`, `..\swipl\` and the default install directories |
| The game starts, but every turn says `the adversaries improvise` | no Python with pyperplan was found | `set LASTLOOP_PYTHON=C:\Python312\python.exe`, where `import pyperplan` must succeed - see §2.4 |

To check the two interpreters without starting the game:

```bash
swipl --version          # or "C:\Program Files\swipl\bin\swipl.exe" --version
python -c "import pyperplan; print(pyperplan.__version__)"
```

## 4. Reading the screen

```
[12] @                -[14]
 |  ---            ---  |
 |     ---      ---     |
 |        -[11] W       |
 |     ---      ---     |
 |  ---            ---  |
[13]  S              -[15]
```

| Symbol | Meaning |
|---|---|
| `@` | you |
| `W` | the Warden |
| `S` | the Scavenger |
| `x` | a welded (closed) track |
| `[l1]` … | station: Central Junction, Old Foundry, Depot, Night Market, Substation |

Tracks run `l1→l2→l3→l1` and `l1→l4→l5→l1`, one way only.

The status line under every turn:

```
[Turn 4/24 | power 20/28 | load 3/4 kg | at l4 | Warden hunt@l1 | Scavenger raid@l3 | setbacks 0/2]
```

Colours: you are a green `@`, the Warden a red `W`, the Scavenger a magenta `S`, a welded
track a yellow `x`; station numbers are white and the track itself is dim grey. The whole
status line turns red as soon as either car switches to hunt or raid, and stays dim while
both are still patrolling. Colour is only switched on where the terminal is known to
understand ANSI sequences (Windows Terminal, ConEmu, ANSICON, the VS Code terminal, or any
Unix terminal); a plain `cmd.exe` window stays plain instead of printing garbage. In the portable
pack, `Start-TheLastLoop.cmd` switches the console into ANSI mode first (via `vt-on.ps1`, i.e.
`ENABLE_VIRTUAL_TERMINAL_PROCESSING`) and only then turns colour on; if that call fails the game
runs plain but still runs. Forcing `colour(on).` also repaints the map and the status line, so the
change is visible at once; if escapes such as `[1;36m` still show up literally, the window cannot
render them - open the same `.cmd` in Windows Terminal.
Redirected output (for example when `transcript.txt` is generated) is always plain.

## 5. Commands

Every command ends with a full stop. Case does not matter.

| Command | Effect | Turn? | Power |
|---|---|---|---|
| `drive(l3).` | move one station (also `go(l3).` or just `l3.`) | yes | 2 |
| `take(wrench).` | pick an item up (refused if it does not fit) | yes | 1 |
| `drop(lamp).` | put an item down | yes | 1 |
| `clear(l1,l4).` | cut a weld with the wrench, standing at the start station | yes | 2 |
| `challenge.` | take the fuse back from a car on this platform | yes | 2 |
| `restore.` | seat the fuse at l5 (**the winning move**) | yes | 1 |
| `wait.` | pass a turn (the adversaries still move) | yes | 0 |
| `use(battery).` | spend a spare battery, +4 power | yes | 0 |
| `look.` `map.` `status.` `inventory.` `history.` | describe, redraw, report, list, replay | no | 0 |
| `colour.` `colour(on).` `colour(off).` | report or force the colour setting | no | 0 |
| `seed(42).` | set the random seed | no | 0 |
| `easy.` `normal.` `hard.` | change difficulty and restart | no | — |
| `start(Tag).` `demo(Tag).` | replay a demonstration | no | — |
| `help.` / `commands.` | print the command list again | no | 0 |
| `quit.` | leave the loop | no | — |

## 6. Rules

- Carry limit **4 kg**: fuse 2, wrench 2, hand lamp 1, battery 1.
- Power and turn limits depend on the difficulty:

| Difficulty | Power cap | Starting power | Turn limit | Strikes allowed |
|---|---|---|---|---|
| `easy` | 32 | 32 | 30 | 3 |
| `normal` (default) | 28 | 28 | 24 | 2 |
| `hard` | 16 | 16 | 20 | 0 |

- A seizure is a **setback**, not an ending: the fuse drops where it was taken, you are
  towed to l1, you lose 4 power and one strike. The run ends when the strikes are gone.
- Running out of power is not an instant loss either — a car with no power can still
  `wait.` but cannot drive, so the clock usually gets you first.
- You win by `restore.` at l5 holding the fuse **and** the wrench.

### The tempers (1.6.0)

Each run the two cars draw a temper. It only changes which goal is handed to the planner
first; the rules never change.

| Temper | Offered first | How it looks |
|---|---|---|
| `bold` | the joint plan | the two cars close on you together |
| `patient` | the other car's goal | one moves, the other follows |
| `methodical` | its own goal | each car works alone |

`status.` prints `Tempers: Warden methodical, Scavenger bold.` A car whose plan is used up has
a 55% chance of sweeping to a neighbouring station, so a car with nothing to do still moves.

## 7. Demonstrations (fixed, repeatable)

| Demo | Command | Outcome |
|---|---|---|
| clean win | `start(win).` | 9 turns, 201 points |
| loss by theft | `start(lose).` | take the fuse and stand still; the Scavenger pounces and `extract`s at l5 (25) |
| win after a mistake | `start(recover).` | one seizure survived, 12 turns, 163 points |
| loss by deadline | `start(deadline).` | `wait.` 24 times (5) |

The winning route, reproducible from a plain `start.`:

```
clear(l2,l3). drive(l3). take(wrench). clear(l3,l1). drive(l1). clear(l1,l4).
drive(l4). drop(lamp). take(fuse). challenge. clear(l4,l5). drive(l5). restore.
```

Why it works: the Warden welds the main line in the first turns, so the wrench has to be
collected first and used as a crowbar; the Scavenger camps on the fuse platform, so the
fuse must be taken and immediately won back with `challenge`; the hand lamp has to be
dropped before the fuse so that wrench + fuse fit in the 4 kg car.

## 8. Tuning

| What | Where |
|---|---|
| difficulty values | `difficulty_setting/5` |
| demonstration seeds | `scenario_setting/4` |
| prices | `cost/2` |
| item weights | `item/2`, `capacity/1` |
| random events | `random_event/0` |
| turn limit / power cap | read from `turn_limit/1`, `power_cap/1` |
| planner timeout | `call_planner/4`, `call_with_time_limit/2` |
| replan budget | `turn_budget/1` |

## 9. Talking about the planner (for the viva)

- The planner is a **subprocess**, not a library: `process_create/3` + `process_wait/2`,
  wrapped in a timeout and a `catch/3`. A missing interpreter, a crash or a timeout all
  degrade to a failed plan instead of an exception.
- The problem file is **generated from the live state** every time the world changes
  (`write_problem/2`), into a fresh file, and the stale `.soln` is deleted first.
- The planner's answer is **not trusted**: every step is checked with `legal/1` against
  the real world before it is applied; an illegal step abandons the plan and forces a
  replan.
- Plans are kept while they are still believable (`plan_valid/0`) and dropped when they
  are not; there is a budget of two replans per turn, after which the game falls back to
  reactive BFS so that it can never stall.

## 10. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `The planner cannot solve any of the goals…` every turn | planner not found | check `[planner] …` line, set `LASTLOOP_PYTHON` / `LASTLOOP_VENDOR` |
| `Unknown procedure: drive/1` | missing full stop, or Prolog read the term as a goal | type `drive(l3).` inside the `> ` prompt |
| game ends immediately after `restore.` | no wrench, or you are not at l5 | `inventory.`, `look.` |
| `That is too much to carry.` | 4 kg limit | `drop(lamp).` first |
| nothing happens on `clear(…)` | that track is not welded, or you are not at the start station | `map.`, `look.` |
| the game feels impossible | the main line is welded and you skipped the wrench | restart, or `clear(…)` back |

## 10.5 Unit tests

Run these after touching a rule; it is much faster than replaying a whole run.

```bash
cd TheLastLoop
swipl -q tests/run_tests.pl
```

Thirty-seven tests in six blocks: `world` (fresh facts, a clean `reset_state/0`, the three
difficulty settings, scenario seeds), `inventory` (the list, the four-kilogram refusal that
costs no power, the fuse being pulled out of the middle), `movement` (two power per drive,
refused tracks, `clear` with the wrench, a weld expiring), `endings` (the win, the three
losses, the strike budget), `planner_side` (`legal/1` rejecting a stale step, the goal
set, the generated problem, same-seed replay), and `domain_sync` (twelve cases that hold
`legal/1` and the PDDL preconditions against each other). No Python and no planner are
involved, the suite finishes in under half a second, and the process exits non-zero on
failure:

The `domain_sync` block is the machine check behind "one source of truth for the rules".
`tests/pddl_domain.pl` reads `adversary_domain.pddl` at test time with a small
s-expression reader (no libraries), then enumerates every action instance over the object
alphabet - two cars over five stations for `cruise` and `cut-off`, two cars over five
stations and three stations for `seize`, `pounce` and `extract`, 130 instances per world -
and asserts, in five different worlds (opening, the player holding the fuse, a welded
link, the Scavenger holding the fuse, the game over),

```
legal(Instance)  <=>  the instance satisfies that action's precondition in the domain
```

If `legal/1` and the domain ever drift apart, that block goes red.

```bash
swipl -q tests/run_tests.pl && python tools/package_zip.py
```

Note when writing new tests: plunit compiles test bodies into the unit's own module, so a
bare `assertz` lands there and the game's predicates never see it. Everything that touches
the database is written `user:assertz(...)` / `user:retract(...)`.

### 10.9 Browser interface (optional)

`web.` (or `web(8091).`) inside the game starts a local page:

```prolog
?- web.
  The Last Loop is being served at http://127.0.0.1:8080/
```

Open that address for the map, the status bar and the command log; type `drive(l3).`,
`take(wrench).` as usual, or use the buttons for `map.`, `look.`, `status.`, `inventory.`,
`history.` and `demo(win)`/`demo(lose)`. The server is SWI's own
`library(http/http_server)`: no extra dependency, and it is only a front end — the rules,
the dice, the planner calls and the referee all stay in Prolog, and every command travels
through the same `dispatch/1` as the terminal.

`webui.pl`, `webui.css` and `webui.js` must sit next to `lastloop.pl`. Without them the text
game is unaffected and `web.` just says so. Those three files are not part of the five-file
submission.

## 11. Files

```
lastloop.pl              the game
adversary_domain.pddl    the STRIPS domain (five actions)
adversary_problem.pddl   baseline problem, dumped at start-up
transcript.txt           three real sessions (win, win after a seizure, loss)
report.pdf / .docx       the course report
docs/                    this guide, project notes, improvement plan
dev/                     development scripts
tools/package_zip.py     builds the submission zip
build/                   runtime output (generated problems, planner log)
```

## 12. Moving to another machine (5-minute check)

1. `swipl --version` reports 9.2.x.
2. `python -c "import pyperplan"` works, or `vendor/pyperplan` exists.
3. Start the game: banner, command list and map all appear.
4. `status.` prints a sane status line.
5. Run the winning route above; expect `YOU WIN … SCORE: 201`.
6. Rename `vendor/pyperplan` temporarily: the game must still run (reactive mode).
7. Restore it and run `start(lose)`; expect a loss by theft.
