# JC4002 — submission checked against the marking scheme

**Language:** English · [中文](ASSESSMENT.md)

> Source: `JC4002_2026-2027_Assessment.pdf` (4 pages, 2026/2027).
> This document answers every question the brief asks and gives the evidence for it.
> Last line-by-line run: **2026-12-07** (v1.6.1); the commands are in the evidence column.

---

## 1. How the marks are made up

| Item | Marks | What is asked |
|---|---|---|
| (a) Prolog and KB | 30 | dynamic facts, win/lose rules, list inventory, randomness, arithmetic, interface |
| (b)(a) Plan Executions | 20 | how many actions, are they all used, action validation, illegal / no-solution strategies |
| (b)(b) Plan Dynamics | 20 | does the adversary evolve, several unique adversaries, do they collaborate through the plan |
| (c) Transcript | 5 | a real record of a successful run |
| (d) Report | 10 | structure and formatting rules |
| (e) Oral | 15 | ten minutes: motivation, adversary, a win, a loss |
| Fallback | — | a program that does not run caps you at 40; **it must run on other machines** |

---

## 2. Line-by-line check (2026-12-07)

### 2.1 (a) Prolog and KB — 30

| Question in the brief | Evidence | Verdict |
|---|---|---|
| Dynamic facts, managed correctly? | 29 `dynamic` declarations; `reset_state/0` retracts everything and rebuilds; the `world` unit (4 tests) pins rebuild, difficulty, scenario seed | ✅ |
| Rules for winning and losing? | one win (`restore` → `won`) and three losses (`caught`, `fuse_lost`, `deadline`), each driven by the `endings` unit (5 tests) | ✅ |
| Complex inventory using lists? | `inventory/1` is a real list; `take` appends, `drop` uses `select/3`, a theft removes one element from the middle; the `inventory` unit (4 tests) | ✅ |
| Randomness in the adversaries, the environment and the game? | three layers: `random_event/0` (welds, power, batteries), `random_member` patrol picks plus a per-run `temper` and a 55% idle sweep, and `seed(N)` for reproducibility | ✅ |
| Arithmetic? | `total_weight/1` over `foldl/4`, `carrying/2` against `capacity(4)`, the cost table, the turn limit, `compute_score/1` | ✅ |
| Decent interface? | `map/0` draws the loop into a 15×50 canvas every time (`@`, `W`, `S`, `x`), plus `status`, `look`, `history` and optional ANSI colour | ✅ |

### 2.2 (b)(a) Plan Executions — 20

| Question | Evidence | Verdict |
|---|---|---|
| How many PDDL actions? | five: `cruise`, `cut-off`, `seize`, `pounce`, `extract` (PDDL 1.2 typed STRIPS) | ✅ |
| Are they all used? | `transcript.txt` (623 lines, three sessions): across the `[plan]` lines, `cruise` 38, `cut-off` 13, `seize` 6, `pounce` 2, `extract` 2; actually executed: two welds, one seizure, two pounces, one extraction | ✅ |
| Action validation before applying? | `legal/1` restates every domain precondition; `execute_round/4` validates each step; `tests/test_domain_sync.pl` compares **130 instances across 5 worlds** against the domain file (12 tests) | ✅ |
| Strategies for illegal actions or "no solution"? | three goal candidates (joint → one adversary → the other), a two-call replanning budget per turn, then `fallback_round/0` (BFS + reactive); with no planner at all the game prints "the adversaries improvise" and keeps playing | ✅ |

### 2.3 (b)(b) Plan Dynamics — 20

| Question | Evidence | Verdict |
|---|---|---|
| Does the adversary evolve its grand plan? | `update_modes/0`: patrol → hunt/raid → intercept → escape, with goals recomputed from who holds the fuse; `temper` reorders what gets planned first | ✅ |
| Several unique adversaries? | Warden (`cut-off`, `seize`) and Scavenger (`pounce`, `extract`); the types make the capabilities non-interchangeable | ✅ |
| Do they collaborate through the plan? | one joint goal in one problem; pyperplan returns interleaved plans and the transcript shows joint goals such as `and(sealed(l3,l1),at(s1,l4))` | ✅ |

### 2.4 (c) Transcript — 5

623 lines, three sessions: `start(win)` **win, 201**, `start(recover)` caught once but **win, 163**, `start(lose)` **loss, 25**.
Every command and every response is in there, and the first session is a complete win — which is what "show a successful run" asks for.

### 2.5 (d) Report — 10

| Requirement | Evidence | Verdict |
|---|---|---|
| ≤3000 words, word count at the end | **2999** words, `Word count: 2999 (excluding references, figures, tables and captions)` | ✅ (one word of headroom) |
| Justified text | every body paragraph is `ALIGN_JUSTIFY` | ✅ |
| No abstract | none | ✅ |
| Consistent section headers | seven numbered sections | ✅ |
| At least one figure or table | Figure 1, Table 1, Table 2 | ✅ |
| ACM references | five, uniform style | ✅ |
| Name, one-paragraph description, how to run with parameters | §1 and §2 (`LASTLOOP_PYTHON`, `LASTLOOP_VENDOR`, `LASTLOOP_BUILD`) | ✅ |
| Every Prolog technique: what and where | §3.1–3.5 name `here/1`, `inventory/1`, `cost/2`, `random_event/0`, `map/0` | ✅ |
| Every planner/PDDL technique: what and where | §4.2–4.6 name `write_problem/2`, `solve/2`, `legal/1`, `plan_valid/0`, `update_modes/0`, `goal_candidates/1` | ✅ |
| Tool and version (otherwise 0 for this section) | SWI-Prolog 9.2.9 x64, pyperplan 2.1, Python 3.10+, **PDDL 1.2** | ✅ |

### 2.6 (e) Oral — 15

**Not prepared yet** (worth 0 as it stands). The ten-minute structure is in `PLAN.md` (T04).

### 2.7 Hard clauses

| Clause | Status |
|---|---|
| Five files, compliant ZIP name | ✅ `JC4002-CS-Group-1.zip` (403 KB) holds exactly the five files; **the group number and programme are still placeholders and must be set before submission** |
| The program runs | ✅ on this machine and on a clean copy in `/tmp/portable2` (full win, 201) |
| Commands listed at start | ✅ `start/0` prints a 20-row command table, then the map |
| Runs on other machines | ✅ no absolute paths; `LASTLOOP_BUILD` makes a read-only checkout work; without pyperplan it degrades but stays playable |
| Reproducible | ✅ with `PYTHONHASHSEED=0`, three runs of the same command produce identical `[plan]` lines and identical output once timings are stripped |

---

## 3. Two real bugs found and fixed on 2026-12-07

1. **`replan/0` failed silently.** When `try_goals/2` returned `none` (no planner, or all three goals unsolvable), the inner if-then-else in `replan/0` only handled `holds` and `actions/2`, so the whole predicate failed: the "the adversaries improvise" message the report promised (and the fallback hand-over) never happened. A `Outcome \== none` guard fixes it; the message now prints once per turn and the fallback is set explicitly.
2. **Reproducibility was not real.** Three runs of the same command produced *different plans* — `cruise(w1,…)` and `cruise(s1,…)` swapped — and the execution order changed with them. pyperplan's search order depends on Python hash randomisation. `planner_env/1` now pins `PYTHONHASHSEED=0`, and three runs are byte-identical once timings are stripped.

Also fixed: §3.1 of the report claimed "retracts all twenty-four predicates" (27 `retractall`, 23 listed) → "retracts them all"; §4.1 now states **PDDL 1.2**.

---

## 4. What is left

| Item | Risk | Action |
|---|---|---|
| Oral not prepared | −15 | highest priority; three hours gets 11–13 |
| Group number / programme placeholders | non-compliant name | `python tools/package_zip.py --programme <CS/AI/BMIS> --group <N>` |
| The marker's machine may have no pyperplan | adversaries fall back to reactive, PDDL behaviour invisible | §2 of the report explains the install; demo on this machine; `vendor/` is **not** shipped because the brief allows five files |
| One word of headroom in the report | any edit can cross 3000 | rerun `dev/make_report.py` and check the trailer |

---

## 5. Estimated score (conservative)

| Item | Max | Estimate |
|---|---|---|
| (a) Prolog & KB | 30 | 27–29 |
| Plan Executions | 20 | 16–18 |
| Plan Dynamics | 20 | 17–19 |
| Transcript | 5 | 5 |
| Report | 10 | 8–9 |
| **Subtotal** | **85** | **73–80** |
| (e) Oral | 15 | 0 → 11–13 once T04 is done |
| **Total** | **100** | **73–80 → 84–93** |

---

## 6. How this relates to the other documents

- `PROJECT.en.md` — what exists and what the gaps are (G1–G12).
- `IMPROVEMENTS.en.md` — the A/B/C work plan.
- This document — **the marking scheme, line by line, with evidence**: what the work is worth and why.
