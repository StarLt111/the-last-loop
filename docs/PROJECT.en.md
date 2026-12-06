# Project Notes — The Last Loop

**Language / 语言:** English · [中文](PROJECT.md)

How this submission maps onto the JC4002 group assessment, what is done, what is missing,
and what changed. Both language editions are edited by hand and kept in step; the Chinese
edition carries the longer prose.

---

## 1. What the brief asks for

`JC4002_2026-2027_Assessment.pdf`, four pages, 25 % of the module:

| Item | Marks | What it wants |
|---|---|---|
| (a) Prolog and KB | 30 | dynamic facts managed correctly; win *and* lose rules; a real inventory (lists); randomness/uncertainty in the adversaries, the world or the game; arithmetic over the KB; a decent interface (drawn map, location info, web UI) |
| (b)(a) Plan executions | 20 | how many PDDL actions, are they all used, action validation of the plan against the world, handling of illegal actions and of "no solution" |
| (b)(b) Plan dynamics | 20 | adversaries evolving their plan to make the player lose, multiple distinct adversaries, adversaries collaborating through the generated plan |
| (c) Transcript | 5 | a real run of the program, winning |
| (d) Report | 10 | ≤ 3000 words, justified, no abstract, numbered sections, at least one figure/table, ACM references |
| (e) Oral | 15 | 10 minutes, random slot, demonstrate a winning **and** a losing run |

Plus five files, all required (a missing file is 0 for the item): `game_name.pl`,
`adversary_domain.pddl`, `adversary_problem.pddl`, `transcript.txt`, `report.pdf`.

## 2. Deliverables

| File | Where | State |
|---|---|---|
| `lastloop.pl` | repository root | entry point `start/0`, prints the command list, draws the map |
| `adversary_domain.pddl` | root | typed STRIPS, 5 actions |
| `adversary_problem.pddl` | root | baseline, dumped by `start/0` |
| `transcript.txt` | root | three real sessions: a 9-turn win (201), a win after a seizure (163) and a loss (25); all five actions appear |
| `report.pdf` | root | 6 pages, 2998 words |

Packaging: `python tools/package_zip.py --programme CS --group 1`.
Portability: `LASTLOOP_BUILD` moves every run-time artefact out of the checkout (the generated problems, the pyperplan `.soln` files and `planner.log`), so the game runs from a read-only copy of the source tree; `run.sh` (POSIX) and `run.cmd` (Windows) default it to `<temp>/lastloop-build`. An unusable directory is reported once and the game falls back to `build/`.
Tempers: each run both cars draw `bold`, `patient` or `methodical`, which decides the order in which the three goals are offered to the planner; a car whose plan is used up sweeps to a neighbouring station with probability 0.55. Both draws come from the global random stream, so a fixed seed stays reproducible.

Regression tests: `swipl -q tests/run_tests.pl` (37 `plunit` cases - 25 for the rules, 12 that hold `legal/1` against the PDDL preconditions of every action instance in five worlds; non-zero exit on failure).

## 3. Compliance, item by item

### (a) Prolog and KB — 30 marks

| Requirement | Where | How |
|---|---|---|
| dynamic facts | whole file | 24 dynamic predicates asserted/retracted during play; `reset_state/0` retracts all of them and re-asserts the initial world |
| win and lose rules | `finish_game/0`, `ending/1` | one win (`restore` at l5 with fuse + wrench) and three losses (caught, fuse stolen and extracted, deadline); each sets `game_over/1` at most once |
| inventory as lists | `take/1`, `drop/1`, `challenge` | `inventory/1` holds a list of atoms, `select/3` removes the middle element, `inventory_weight/2` folds with `foldl/4` and compares against `capacity/1` |
| arithmetic | `compute_score/1`, `setback/1`, cost table | power spent per action, score from power and turns minus strikes, weight sums |
| randomness | `random_event/0`, `warden_target/1` | three weighted events per turn (weld, debris, battery) plus random patrol targets, all driven by `set_rand`/`seed/1` |
| interface | `map/0`, `look/0`, `status_edge/0`, `history/0` | the map is *drawn* on a 15×50 canvas with `edge_cells/4` + `place_label/5`, not hardcoded; since 1.2.0 it is painted per character (`paint/1` + `cell_style/2` + `esc_open/1`) and the status line turns red while either car hunts (`status_style/1`) |

### (b)(a) Plan executions — 20 marks

- Five actions, all reachable: `cruise` (movement), `cut-off` (the Warden welds a link),
  `seize` (the Warden catches the player), `pounce` (the Scavenger takes the fuse),
  `extract` (the Scavenger leaves the loop with it). All five appear in `transcript.txt`:
  `cruise` and `pounce` in every session, `cut-off` seven times as a weld, `seize` when the
  Warden catches the player in session 2, `extract` when the Scavenger leaves in session 3.
- Validation: `legal/1` re-implements every precondition in Prolog and is checked before
  each step; an illegal step abandons the round and forces a replan.
- No solution: `goal_candidates/1` tries the joint goal, then each adversary's goal alone,
  then a reactive fallback; the replan budget prevents pathological worlds.

### (b)(b) Plan dynamics — 20 marks

- `update_modes/0` is a state machine: patrol/forage → hunt/raid → intercept/escape.
- Two adversaries with different capabilities, planned in **one** problem, so the planner
  produces interleaved, mutually dependent plans (see the report, §4.6).
- Plans are re-planned when the world stops matching them (`plan_valid/0`).

### (c) Transcript — 5 marks

`transcript.txt` is a real session with the commands typed and the responses, including
the map, the status line, the planner decisions and the win.

### (d) Report — 10 marks

6 pages, 2998 words, justified text, no abstract, numbered sections, one figure (the map)
and two tables (actions, runs), ACM-style references.

### (e) Oral — 15 marks

Not yet prepared; see `PLAN.md`, task T04.

## 4. Gaps (honest list)

Priority: P0 affects the mark, P1 affects the viva or maintenance, P2 is optional.

| Id | Gap | Priority | Plan |
|---|---|---|---|
| G1 | the zip name and the programme/group number are placeholders | P0 | re-package with `python tools/package_zip.py --programme AI --group 7` before submitting |
| G2 | a solo submission of a four-person brief; the report has no division of work | P0 | either add a division table or explain it at the viva |
| G3 | the report is 2998 words, **2** under the 3000 limit | P0 | every addition has to delete the same number of words; re-run `dev/make_report.py` to check |
| G4 | the `vendor/` route depends on this machine's layout; a marker without pyperplan gets the planner-free mode | P1 | the guide says `pip install pyperplan`; ship `vendor/pyperplan` beside the zip |
| G5 | the PDDL preconditions and the Prolog `legal/1` are two descriptions of one rule | P1 | generate `legal/1` from the domain, or let the interpreter be the single judge |
| G6 | no oral material at all (15 marks) | P0 | 10-minute outline: motivation 1 min → architecture 2 → live win 3 → live loss 1.5 → planner/evolution 2 → Q&A |
| G7 | — (closed in 1.1.1: session 3 of the transcript executes `extract`, so all five actions are visible) | closed | see `IMPROVEMENTS.en.md` A2 |
| G8 | — (closed in 1.1.0: `difficulty_setting/5` gives three tolerance tiers, `normal` allows two seizures) | closed | see `IMPROVEMENTS.en.md` A1 |
| G9 | text-only interface (a web UI is bonus work) | P2 | `library(http/http_server)` on top of the same KB |
| G10 | no automated tests, only scripted smokes | P2 | rewrite `dev/` inputs as `plunit` tests |
| G11 ✅ | `build/` is written inside the game directory | **closed in 1.5.0**: `LASTLOOP_BUILD` redirects it; `run.sh`/`run.cmd` default to the temp area | | none |
| G12 | no learning component (not required) | — | not planned |

## 5. Self-assessment

See [`ASSESSMENT.en.md`](ASSESSMENT.en.md) for the item-by-item review against the brief
(estimated 70–76 of 100 as it stands, 81–89 once the oral is prepared and the material
gaps are closed).

## 6. Change log of this document

| Date | Change |
|---|---|
| 2026-12-06 | first version, after the game could be played end to end |
| 2026-12-07 | 1.1.0: difficulty tiers, four fixed demonstrations, `clear/2`, `challenge`, survivable seizures |
| 2026-12-07 | 1.1.1: three real sessions in the transcript, so all five PDDL actions are visible |
| 2026-12-07 | 1.2.0: colour layer (`hi/3`, `paint/1`, `status_style/1`), `colour(on/off).`, `LASTLOOP_COLOR` |
| — | known issue: restarting inside a session reseeds and can shift the run by one random event (a few points); a fresh session is bit-for-bit reproducible |
