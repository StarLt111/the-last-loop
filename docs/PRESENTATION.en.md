# Viva plan · The Last Loop

**Language / 语言:** English · [中文](PRESENTATION.md)

> For the 10-minute oral (15 marks). The marking scheme cares about four things: how well you use
> the time, how well you explain the **motivation**, how well you explain the **sophistication of
> the adversary**, and whether you **demonstrate a win and a loss**. Questions can come at any
> moment.
>
> This file is written to be read aloud: a timeline, a script, a setup checklist, 25 likely
> questions with answers, and a recovery plan.
> **On a phone**: [viva.html](viva.html) (bilingual, collapsible, offline; or
> <https://starlt111.github.io/the-last-loop/viva.html>).

---

## 0. The one-minute version

> This is a PDDL-driven text adventure. The player drives the last inspection car and has 24 turns
> and 28 units of power to bring a ceramic fuse from the night market to the substation, while
> two runaway maintenance cars, a one-way loop, a wrench, and a four-kilogram load limit get in
> the way. The two cars are not scripted: their problem file is generated from the live world
> state every turn, solved by pyperplan, and each step is re-checked by Prolog before it is
> applied - **the planner proposes, the game disposes**. When a plan goes stale it is replaced;
> when no plan exists it falls back to a backup goal, and then to reactive behaviour, so the game
> remains playable with no planner at all. I will show a win and then a loss.

---

## 1. What the rubric rewards

| Wording | Turn it into |
|---|---|
| how well you make use of the allotted time | fill ten minutes; do not stop three minutes early |
| how well you explain the motivation behind your game | the first 90 seconds must justify the setting and the planner |
| how well you explain the sophistication of your game's adversary | at least two minutes, backed by something on screen |
| how well you demonstrate a winning and losing run | both, live |
| We may ask questions at any time | answer mid-demo; do not restart |

**Strategy**: four minutes talking, four minutes playing, two minutes answering.

---

## 2. Timeline

| Time | Content | Screen |
|---|---|---|
| 0:00-0:30 | who I am, one-sentence project | at the `?-` prompt |
| 0:30-1:40 | motivation: why this setting, why a planner | nothing |
| 1:40-2:30 | the interface and the economy | `start.` |
| 2:30-4:40 | winning run, four talking points | 13 commands, ends at `SCORE: 201` |
| 4:40-6:10 | losing run, `start(lose).` | the fuse is stolen, `extract`, `YOU LOSE` |
| 6:10-8:20 | the sophistication of the adversary | `status.`, one `[plan]` line |
| 8:20-9:20 | engineering and evidence: 37 tests, 130x5, 48 checks | spoken |
| 9:20-10:00 | close, then invite questions | back at `?-` |

---

## 3. Script

### 3.1 Opening (0:00-0:30)

> "I am __ and my project is **The Last Loop**. In one sentence: on a five-station one-way rail
> loop, the player has until midnight to carry a ceramic fuse to the substation, while two
> self-driving maintenance cars - the Warden and the Scavenger - are planned by PDDL and try to
> stop them."

### 3.2 Motivation (0:30-1:40) - the rubric's first item

1. **Why this setting.** A text adventure works on too little information and too few resources.
   A last train, a blackout and a fuse give two hard constraints at once: **power** (every step
   burns it) and **time** (the loop closes at midnight). The one-way loop makes detours
   irreversible, which is exactly what a planner can exploit.
2. **Why the adversary needs a planner.** If I wrote "the car follows you one station per turn",
   it would be a timer and the player would learn it in two turns. I wanted opponents with their
   own goals that compute - and then change their minds. PDDL plus pyperplan means I only declare
   **what the world is** and **what can be done**, and it finds plans I did not write.
3. **Why that matters to the player.** Plans can be broken. Weld my track and I cut the weld;
   take my fuse and I take it back. The player is reading an intention, not dodging a timer.

> Closing line: "So the knowledge representation here is not 'storing the game state'. It is
> **feeding one state to three consumers at once**: the player, the rules, and the planner."

### 3.3 Interface (1:40-2:30)

- The command list: `[turn, 2 power]` is the price, `[free]` costs no turn - the economy is
  transparent.
- The map: two triangles sharing `l1`, one-way; `xxx` is a weld; `@` me, `W` Warden, `S` Scavenger.
- The status line: `[Turn 3/24 | power 21/28 | load 2/4 kg | at l1 | Warden hunt@l4 | Scavenger
  raid@l4 | setbacks 0/2]` - point out that **it publishes both adversaries' plan modes**; I want
  the player to see what the cars are thinking.
- Win condition: `l5` + `fuse` + `wrench` + 1 unit of power.

### 3.4 Winning run (2:30-4:40)

```
clear(l2,l3).   drive(l3).  take(wrench).  clear(l3,l1).  drive(l1).
clear(l1,l4).   drive(l4).  drop(lamp).    take(fuse).    challenge.
clear(l4,l5).   drive(l5).  restore.
```

Four talking points, twenty seconds each:

1. "`clear(l2,l3).` currently does nothing and prints `The track l2 -> l3 is not welded.` - a
   refused command costs neither power nor a turn, so a script can sweep the welds blindly."
2. "After `take(wrench)` I have two kilograms left, which is why I must `drop(lamp)` first:
   wrench + fuse + lamp is five kilograms against a four-kilogram capacity."
3. At `take(fuse).` stop for a second: "`The fuse is live.  The Warden has seen it.` - the world
   changed, so both cars switch from `patrol/forage` to `hunt/raid` next turn."
4. At the end: "nine turns, fourteen units left, 201 points - the line has slack, but not much."

### 3.5 Losing run (4:40-6:10)

`start(lose).` then the same nine commands **without** `challenge.`, then six `wait.`

```
Scavenger pounces at l4 and rips the live fuse out of your car!
Scavenger leaves the loop at l5 with the fuse.  The line is lost.
```

> "Notice it does not celebrate where it stands: the goal changed from `has-fuse(s1)` to
> `escaped(s1)`, and it must reach the freight siding at `l5` to win. I had one more `challenge.`
> available and did not use it, so the run ends at 25 points. Using it is the 163-point recovery."

### 3.6 The adversary (6:10-8:20) - the marks are here

Four steps, each with something on screen:

1. **Input: a fresh problem every turn.** `write_problem/2` translates the live facts into PDDL:
   five stations, two cars, the player's car, where the fuse is, which tracks are welded, the
   exits. Nothing is hand-authored per level.
2. **Search: one joint goal.** The goal is `(and (WardenGoal) (ScavengerGoal))`, so pyperplan
   interleaves both cars in a single 3-6 step plan. On screen:
   `[plan] ... [cruise(w1,l5,l1), cruise(s1,l1,l4), seize(w1,p1,l4), pounce(s1,p1,l4)]` -
   the Warden takes the long way round to pin the player at the night market while the Scavenger
   cuts across to take the fuse from the same platform.
3. **Validation: the planner does not decide.** Every step goes through `legal/1`; if any
   precondition fails the whole plan is dropped and replaced. Demonstrate once: `drive(l4).` from
   `l2` gives `No track runs from l2 to l4; the loop is one-way.`
4. **Evolution: three goals, staleness, a budget.** Joint goal first, then either car alone
   (because the Warden can weld itself away from the player and make the joint goal
   unsatisfiable), then BFS improvisation. Re-planning is capped at two calls per turn.

Plus the tempers (30 seconds, audiences like this): each car draws `bold`, `patient` or
`methodical`, which decides which goal it tries first, and an idle car sweeps to an adjacent open
station with probability 0.55. Same seed, same run - I can prove that on the spot.

### 3.7 Engineering (8:20-9:20), spoken

> "Thirty-seven unit tests, under a second: twenty-five pin the rules, twelve compare `legal/1`
> with the PDDL preconditions instance by instance - 130 action instances over five world states,
> printing a counter-example on any disagreement. I mutated the code to check the tests bite:
> deleting `\+ sealed` from `legal(cruise(...))` turns three of them red. Before delivery I ran a
> 48-item checklist: smoke tests, seven seeds, the four demonstrations, the unit tests, a cold
> copy in a clean directory, the report word count and the ZIP contents. The report is 2,988 words
> with two figures and two tables."

### 3.8 Close (9:20-10:00)

> "Three things: one world state with three consumers; adversaries that compute, change their
> minds and collaborate; and evidence that the whole thing is reproducible and portable.
> I know the weakest link: `legal/1` and the domain are two descriptions held together by tests
> rather than derived from one another. Given another week I would derive one from the other."

---

## 4. Ten minutes before the viva

| Item | Action | Pass |
|---|---|---|
| Font size | 16-18 pt | the back row can read it |
| Colour | `colour(on).` | the map is coloured |
| Planner | `python -c "import pyperplan"` | no error; else `export LASTLOOP_PYTHON=...` |
| Dry run | `swipl -f lastloop.pl -g start` | the title and the command list appear |
| Clean | delete stale `build/*.soln` | the code deletes them, but do not gamble |
| Backup 1 | `transcript.txt` open in another tab | to walk through if the live run fails |
| Backup 2 | a 90-second recording | if the projector dies |
| Clock | phone stopwatch | you must be in the losing run by minute six |

---

## 5. Twenty-five likely questions

### A. Prolog and knowledge representation

1. **What does your KB represent?** Twenty-nine dynamic predicates, each answering one question;
   the planner, the rules and the UI each read the few they need.
2. **Why flat facts rather than one `state/1` structure?** Because the PDDL side needs to turn any
   predicate into an atom; `findall` over flat facts is a one-liner, and a nested term cannot be
   partially retracted.
3. **Why is the inventory a list?** Because items can be removed from the middle (the fuse is
   stolen) and the total weight must be summed; `select/3` plus `foldl` give both.
4. **Where is the randomness?** Weld selection, a per-turn `random_float` (signal fault, debris,
   a dropped battery), the Warden's patrol target, and the tempers. All from one seeded stream, so
   a fixed seed replays bit-for-bit.
5. **Where is the arithmetic?** Power accounting, weight, the score formula, weld expiry
   (`Exp is T + 3`), the turn limit.
6. **How is the map drawn?** A 15x50 character canvas is built cell by cell, then printed row by
   row - and painted per character when colour is on.

### B. PDDL and planning

7. **Why PDDL instead of Prolog rules?** Because I want to declare the world and let it search; I
   could only encode strategies I had already thought of.
8. **Which planner and which PDDL?** pyperplan 2.1, PDDL 1.2, typed STRIPS; `:typing` is the only
   construct beyond plain STRIPS.
9. **Are all five actions used?** Yes - in `transcript.txt` (623 lines, three sessions) the
   `[plan]` lines contain `cruise` 38, `cut_off` 13, `seize` 6, `pounce` 2 and `extract` 2; what
   actually executes is two welds, one seizure, two pounces and one extraction. `extract` only
   happens in the losing session, which is why the transcript has three sessions.
10. **Why is the player not modelled as PDDL actions?** The player is interpreted, not planned; a
    half-second planning delay per keystroke is not a game.
11. **Could `legal/1` and the domain disagree?** Yes, and that is the weakest link - two
    descriptions held together by twelve cross-checks over 130 instances and five worlds, plus a
    mutation test. The fix is to derive one from the other.
12. **Why `clear/2` instead of negative preconditions?** `sealed/2` is monotone; a "no weld" side
    condition would let the planner assume tracks stay open. A positive `clear/2` must be
    maintained by every effect.
13. **When does a plan go stale?** When the fuse changes hands, when a mode changes, or when the
    next step is illegal; `plan_valid/0` checks exactly those four things rather than replaying
    the whole plan.
14. **Re-planning is expensive - what do you do?** Two calls per turn maximum, three goals tried
    in order, then BFS improvisation.
15. **Can there really be no solution?** Yes: the Warden can weld itself away from the player and
    make the joint goal unsatisfiable. Pull the planner out live and the game prints "the
    adversaries improvise" every turn and stays playable.
16. **Is the collaboration scripted?** No - it falls out of one joint goal in one problem; no
    single step of that four-step plan makes sense for one car alone.
17. **Do the adversaries learn?** No. They re-plan every turn; that is reaction, not learning. The
    mode machine (`patrol/forage -> hunt/raid -> intercept/escape`) is what changes.

### C. Design

18. **Is difficulty just a health bar?** No - it changes the caps (32/28/16 power, 30/24/20 turns)
    and the number of tolerated seizures (3/2/0); the adversary logic is untouched.
19. **Does tolerance weaken the adversary?** It raises the value of avoiding it: a seizure costs
    four power and a strike, and `hard` still has zero tolerance, so "one mistake and you lose"
    is demonstrable at any time.
20. **Why does the fuse need a wrench?** So the load limit bites on the way back as well, and so
    that dropping the lamp becomes a real decision rather than decoration.
21. **Why does the Scavenger camp at `l4`?** Its forage goal is the station holding the fuse; that
    is why `challenge.` exists as the counter-move.
22. **Where is the "knowledge intensity"?** One fact set read by three consumers; every derived
    fact (who holds the fuse, which tracks are open, which mode a car is in) must be queryable
    rather than hidden in a branch.

### D. Engineering

23. **How do you know it runs elsewhere?** No absolute paths, a configurable interpreter, graceful
    degradation, and a cold-copy check in a directory with no spaces and no Chinese characters.
24. **What do the tests cover, and what not?** They cover the rules, `legal/1` versus the domain,
    the four endings, the deadline, weld expiry, load boundaries and determinism. They do not
    cover colour in a real terminal, path shapes outside Windows, or balance beyond ten turns.
25. **How did you fit 3,000 words?** Figures and tables are not counted, so Table 1 holds the
    action semantics, Table 2 the five verification runs, and the prose carries only mechanism and
    evidence.

---

## 6. When you do not know

1. "I did not do that; my choice was X, and the cost was Y."
2. "I do not remember the number, but here is how it is computed / where it is checked."
3. "If I rebuilt it I would do Z, because the current version breaks when W."

Never: "it does not matter", "the rubric does not ask for that", "it runs, that is enough".

---

## 7. Recovery

| Situation | Move |
|---|---|
| Planner missing or broken | "Let me pull the planner out - watch it improvise" (turn the accident into Q15) |
| No colour | "Colour is an optional layer; the logic does not depend on it" |
| The script derails | do not restart; narrate: "the plan changed - look at this `[plan]` line" |
| Minute six and no loss yet | `start(lose).`, then six `wait.` |
| "Add an action live" | yes: one `:action` in the domain, plus `atom_of`, `legal/1` and `write_problem/2` - say all three |
| Stuck for ten seconds | sip water, go to Q9 or Q16 |

---

## 8. Three evidence cards

1. Joint plan: `[plan] 4 step(s), planned in 0.41 s for and(sealed(l4,l5),escaped(s1)): [cruise(w1,l5,l1), cruise(s1,l1,l4), seize(w1,p1,l4), pounce(s1,p1,l4)]`
2. Winning tail: `Turns used: 9/24  Power left: 14  Replans: 7  Planner calls: 15` / `SCORE: 201`
3. Losing tail: `Scavenger pounces at l4 ...` -> `Scavenger leaves the loop at l5 with the fuse.` -> `YOU LOSE.`

---

## 9. One-liners

- Is the adversary smart? **"It is not smart, it computes - and what it computes is different every
  time."**
- What is the player fighting? **"A road that changes under them."**
- Hardest part? **"The sixty lines that translate the world into PDDL."**
- Weakest part? **"Two descriptions of the rules, held together by tests instead of by
  construction."**
