# Operations manual · The Last Loop

**Language / 语言:** English · [中文](OPERATIONS.md)

> A command-by-command manual: how to type each command, whether it will be accepted, what it
> costs, what you see on success, and the exact line you get on failure.
> Installation, startup, layout and the troubleshooting summary live in [`USAGE.md`](USAGE.en.md);
> the design rationale is in [`PROJECT.en.md`](PROJECT.en.md); the verification log is in
> [`TESTLOG.md`](TESTLOG.md).

- Version: v1.8.0
- Tested with: SWI-Prolog 9.2.9 (x64, Windows 11), Python 3.12.16, pyperplan 2.1
- A run lasts 9-24 turns; a pyperplan call takes 0.3-0.6 s

---

## 1. Start (30 seconds)

```bash
cd <directory holding the five files>
python -m pip install pyperplan          # once; the only dependency besides SWI-Prolog
swipl -f lastloop.pl -g start
```

If `swipl` cannot find the interpreter that has pyperplan:

```bash
set LASTLOOP_PYTHON=C:\Python312\python.exe      # cmd
export LASTLOOP_PYTHON=/usr/bin/python3          # bash / zsh
```

Two launchers ship with the repository and keep the run-time files out of the source directory:

```bash
run.cmd          # Windows
./run.sh         # bash
```

When the title, command list, map and `>` prompt appear, you are in. To restart after a run, type
`start.` at the `?-` prompt; to leave, type `halt.`.

---

## 2. How to type a command

| Rule | Note |
|---|---|
| End with a full stop | `drive(l3).` works, `drive(l3)` is a syntax error |
| Arguments are atoms in brackets | `drive(l3).` `take(wrench).` `drop(lamp).` `clear(l1,l4).` |
| Bare words are commands too | `look.` `map.` `status.` `wait.` `restore.` `challenge.` `quit.` `help.` |
| Lower case | `Drive(l3).` is an unknown command |
| One at a time | Wait for the output before typing the next |
| A refused command is free | Rejections print one line and do not advance the turn |

---

## 3. Reading the screen

### 3.1 The command list printed at start

```
COMMANDS (a free command does not use up a turn)
drive(S).      drive one track to station S     [turn, 2 power]
...
Stations: l1 Central Junction, l2 Old Foundry, l3 Rolling Stock Depot,
l4 Night Market, l5 Substation.  Tracks are one-way.
```

`[turn, 2 power]` is the price; `[free]` means no turn is spent.

### 3.2 The map

```
        [l2] @                 -[l4]
          |  ---           ---  |
          ---  ---     ---  ---
              ---[l1] W---
        [l3]  S                -[l5]
```

Two triangles share `l1`, all of it one-way: `l1->l2->l3->l1` and `l1->l4->l5->l1`.
`@` is you, `W` the Warden, `S` the Scavenger; `xxx` marks a welded track.

### 3.3 The status line

```
[Turn 3/24 | power 21/28 | load 2/4 kg | at l1 | Warden hunt@l4 | Scavenger raid@l4 | setbacks 0/2]
```

| Field | Meaning |
|---|---|
| `Turn 3/24` | turn / limit (easy 30, normal 24, hard 20) |
| `power 21/28` | power left / cap (easy 32, normal 28, hard 16) |
| `load 2/4 kg` | load / capacity (always 4 kg) |
| `at l1` | your station |
| `Warden hunt@l4` | the car's current plan mode and position: `patrol`, `forage`, `hunt`, `raid`, `intercept`, `escape` |
| `setbacks 0/2` | seizures survived / allowed |

The whole line turns red while either car is hunting.

### 3.4 Other output

| Shape | Meaning |
|---|---|
| `[plan] 3 step(s), planned in 0.31 s for sealed(l1,l4): [...]` | the joint plan pyperplan just produced |
| `The joint plan is stale; ...` | preconditions broken, re-planning |
| `The planner cannot solve any of the goals in this world; the adversaries improvise.` | no solution, or no planner: BFS fallback |
| `Tempers: Warden methodical, Scavenger patient.` | printed by `status.` only |

---

## 4. Commands at a glance

### 4.1 Free (no turn)

| Command | Effect |
|---|---|
| `look.` | tracks, items, cars and your load at this station |
| `map.` | redraw the map |
| `status.` | status line, current plan and both tempers |
| `inventory.` | item-by-item load |
| `history.` | replay the event log |
| `help.` / `commands.` | print the command list again |
| `seed(N).` | pin the random seed |
| `easy.` / `normal.` / `hard.` | restart at that difficulty |
| `start(Tag).` | restart by difficulty or scenario (see §7) |
| `demo(win).` `demo(lose).` `demo(deadline).` `demo(recover).` | restart into a fixed demonstration |
| `colour(on).` / `colour(off).` (`color` also accepted) | ANSI colour on/off |
| `quit.` | abandon the run and return to `?-` |

### 4.2 One turn

| Command | Power | Preconditions |
|---|---|---|
| `drive(S).` (also `go(S).` or just `S.`) | 2 | a track `here -> S`, not welded, power >= 2 |
| `take(I).` | 1 | item here, load stays within 4 kg, power >= 1 |
| `drop(I).` | 1 | item in the inventory, power >= 1 |
| `use(battery).` | 0 | a `battery` in the inventory (restores 4) |
| `clear(A,B).` | 2 | you stand at `A`, that track really is welded, you carry `wrench`, power >= 2 |
| `challenge.` | 2 | a car at your station holds the fuse, the load fits, power >= 2 |
| `restore.` | 1 | at `l5` with `fuse` and `wrench`, power >= 1 (wins) |
| `wait.` | 0 | nothing |

> A `clear(A,B).` on an un-welded track prints `The track l1 -> l4 is not welded.` and fails,
> so it costs neither power nor a turn - a script may try all three trunks blindly.

---

## 5. Command by command

### 5.1 `drive(S).`

| Output | Cause |
|---|---|
| `No track runs from l2 to l4; the loop is one-way.` | no such track (the loop is one-way) |
| `The track l1 -> l4 is welded shut.  You must wait it out.` | welded; wait it out or `clear(l1,l4).` |
| `Not enough power left in the traction battery to move.` | power < 2 |
| `You are already there.` | S is where you stand |

### 5.2 `take(I).`

| Output | Cause |
|---|---|
| `There is no such item (foo).` | only `lamp` `wrench` `fuse` `battery` exist |
| `There is no fuse here.  Perhaps it was already taken.` | not on this platform |
| `The insulated wrench weighs 2 kg; you already carry 3 kg and can take 1.` | would exceed 4 kg |
| `Not enough power to work the loading arm.` | power < 1 |
| `Taken: ceramic fuse (2 kg).  Load 4/4 kg.` | success; taking the fuse adds `The fuse is live.  The Warden has seen it.` |

### 5.3 `drop(I).`

| Output | Cause |
|---|---|
| `You are not carrying a fuse.` | not in the inventory |
| `Dropped: hand lamp (1 kg).  Load 1/4 kg.` | success |

### 5.4 `use(battery).`

| Output | Cause |
|---|---|
| `You have no spare battery.` | none carried (one on `l1`, one on `l3`) |
| `You plug in the spare battery: power 21 -> 25.` | success, +4 power, no turn |

### 5.5 `clear(A,B).`

| Output | Cause |
|---|---|
| `You are at l2, not at l1.` | you are not at `A` |
| `The track l2 -> l3 is not welded.` | nothing to cut (free) |
| `You need the insulated wrench to cut a weld.` | no `wrench` |
| `Not enough power to run the cutter.` | power < 2 |
| `You cut the weld off l1 -> l4 with the insulated wrench.` | success |

### 5.6 `challenge.`

| Output | Cause |
|---|---|
| `No car here is holding the fuse.` | nothing to take back (free) |
| `You have no room for the fuse (3/4 kg).  Drop something first.` | 2 kg does not fit |
| `Not enough power to chase it down.` | power < 2 |
| `You ram Scavenger and wrench the fuse back out of its cradle.` | success, then `Scavenger scuttles away to l3.` |

### 5.7 `restore.`

| Output | Cause |
|---|---|
| `The substation is at l5.  This is not it.` | not at `l5` |
| `You cannot restore power without the ceramic fuse.` | no `fuse` |
| `The fuse terminals are rusted solid; you need the insulated wrench.` | no `wrench` |
| `Not enough power to work the breaker.` | power < 1 |

Success ends the run:

```
  The fuse seats with a click.  The substation hums, and every
  lamp on the loop comes back on at once.  The last loop is alive.
  YOU WIN.  Power restored to the last loop.
```

---

## 6. What happens inside a turn

```
you type a turn command
  -> it is validated and resolved (power, inventory, position, event log)
  -> advance_turn/0:
       turns + 1
       -> expired welds disappear (a weld lives three turns)
       -> both cars recompute their mode from who holds the fuse
       -> the re-planning budget is reset (two calls per turn at most)
       -> the turn limit is checked -> deadline loss
       -> adversary phase: the joint plan, interleaved, one step per car
       -> one random event (below)
       -> the status line is printed
```

**Random events** (one `random_float` per turn):

| Range | Event |
|---|---|
| `p < 0.12` | signal fault: a random open track is welded for three turns |
| `p < 0.24` | track debris: -1 power |
| `p < 0.32` | forgotten battery pack: +2 power |
| otherwise | nothing |

**Tempers**: each car draws `bold` (joint plan first), `patient` (the other car's goal first) or
`methodical` (its own goal first). An idle car sweeps to an adjacent open station with
probability 0.55.

---

## 7. Endings, score, difficulty

| Ending | Trigger |
|---|---|
| `won` | `restore.` at `l5` with the fuse seated |
| `caught` | a `seize` after the last setback is spent |
| `fuse_lost` | the Scavenger executes `extract` at `l5` |
| `deadline` | the turn limit is passed |

A seizure: the fuse drops back on the platform where you were hit, you are towed to `l1`, four
units of power are gone and a strike is recorded; the Warden moves away so you can try again.

| Ending | Score |
|---|---|
| win | `100 + 4 x power left + 3 x (limit - turns used) - 5 x strikes` |
| `fuse_lost` | 25 |
| `caught` | 15 |
| `deadline` | 5 |

Reference: 201 (nine turns, 14 power left), 163 after one seizure, 25, 5.

| Difficulty | Cap | Start | Turn limit | Setbacks |
|---|---|---|---|---|
| `easy` | 32 | 32 | 30 | 3 |
| `normal` | 28 | 28 | 24 | 2 |
| `hard` | 16 | 16 | 20 | 0 |

| Scenario | Seed | Purpose |
|---|---|---|
| `win` | 1 | fixed winning line (201) |
| `lose` | 2 | take the fuse and sit still (25) |
| `recover` | 4 | survive a seizure, then win (163) |
| `deadline` | 6 | wait out the clock (5) |

---

## 8. The four demonstration scripts

### 8.1 Win (about a minute, 201 points)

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

### 8.2 Loss (25 points): `start(lose).` then the same nine lines without `challenge`, then six `wait.`

### 8.3 Recovery (163 points): `start(recover).`, play 8.1 up to `clear(l4,l5).`, add two `wait.`
turns until the Warden seizes you, then `clear(l1,l4). drive(l4). take(fuse). challenge. clear(l4,l5). drive(l5). restore.`

### 8.4 Deadline (5 points): `start(deadline).` then thirty `wait.`

Run a script non-interactively:

```bash
{ echo 'seed(7).'; cat demo.txt; } | swipl -q -f lastloop.pl -g start -t halt
```

---

## 9. Colour

| Environment | Default |
|---|---|
| Windows Terminal, VS Code, mintty, macOS Terminal, any real tty | on |
| plain `cmd.exe`, pipes, redirection | off (plain cmd does not read ANSI) |
| force on / off | `LASTLOOP_COLOR=1` / `=0`, or `colour(on).` / `colour(off).` |

Title cyan, `@` green, `W` red, `S` magenta, welds yellow, tracks dim, and the status line red
while a car is hunting.

---

## 10. Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `LASTLOOP_BUILD` | `<game>/build` | `problem_N.pddl`, `*.soln`, `planner.log` |
| `LASTLOOP_PYTHON` | `pyperplan`, `python`, `py` | interpreter that has pyperplan |
| `LASTLOOP_VENDOR` | up to four levels up for `vendor/` | pyperplan source directory |
| `LASTLOOP_COLOR` | auto | `0` / `1` |

On Windows `LASTLOOP_BUILD` must be a native path (`D:/llbuild`); an MSYS `/tmp/...` path is
rejected with one warning and the game falls back to `build/`.

---

## 11. Troubleshooting

| Symptom | Fix |
|---|---|
| `The planner cannot solve any of the goals ... improvise` every turn | pyperplan not found: `pip install pyperplan` or set `LASTLOOP_PYTHON` |
| A pause of a second or two at the start | normal: a re-plan costs 0.3-0.6 s |
| `Unknown command` | missing full stop, wrong case, typo (`help.` lists them) |
| Any `You cannot ...` refusal | see §5; the turn is not spent |
| Stuck | with no power you can only `wait.` or `use(battery).` |
| Garbled colour | `colour(off).` or `LASTLOOP_COLOR=0` |
| Why did planning fail | `build/planner.log` |

---

## 12. Appendix: the world

Stations `l1` Central Junction, `l2` Old Foundry, `l3` Rolling Stock Depot, `l4` Night Market,
`l5` Substation. Tracks (one-way) `l1->l2`, `l2->l3`, `l3->l1`, `l1->l4`, `l4->l5`, `l5->l1`.
Items: `lamp` 1 kg (carried), `wrench` 2 kg (`l3`), `fuse` 2 kg (`l4`), `battery` 1 kg (`l1` and
`l3`). Capacity 4 kg. Adversaries: `w1` Warden (`cruise`, `cut_off`, `seize`) and `s1` Scavenger
(`cruise`, `pounce`, `extract`), both planned by pyperplan on a joint problem and every step
re-checked by `legal/1` before it is applied.
