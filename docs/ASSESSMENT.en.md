# Review Against the Marking Scheme

**Language / 语言:** English · [中文](ASSESSMENT.md)

Item-by-item reading of `JC4002_2026-2027_Assessment.pdf` against what is in the
repository. Numbers are estimates, not marks; they exist to rank the remaining work.

---

## 1. How the marks are computed

30 (Prolog/KB) + 20 (plan executions) + 20 (plan dynamics) + 5 (transcript) +
10 (report) + 15 (oral) = 100.

## 2. (a) Prolog and KB — 30

| The brief asks | Evidence | Verdict |
|---|---|---|
| dynamic facts managed correctly | 24 dynamic predicates, `reset_state/0` retracts all and re-asserts | met |
| rules for winning and losing | `finish_game/0` + `ending/1`, one win and three losses, mutually exclusive | met |
| complex inventory (lists) | `inventory/1` list, `select/3` removal, weight fold, 4 kg capacity | met |
| randomness / uncertainty | weighted random events, random patrol targets, seeded | met |
| arithmetic over the KB | power economy, score formula, weight sums | met |
| decent interface | drawn 15×50 map, status line, `look`, `history`; since 1.2.0 painted per character (`paint/1`/`cell_style/2`/`esc_open/1`) with a status line that turns red while either car hunts | met, coloured text, no web UI |

**Estimate: 26.5–28 / 30.** The two lost points are interface ambition (no web UI) and the
complexity of the inventory (one capacity dimension). The colour layer closed the weakest
part of the first one.

## 3. (b)(a) Plan executions — 20

| The brief asks | Evidence | Verdict |
|---|---|---|
| how many PDDL actions | 5, typed STRIPS | met |
| are they all used | `transcript.txt` holds three sessions: 17 `cruise`, 13 `cut_off`, 6 `seize`, 8 `pounce` and 2 `extract` plan steps, with the weld, the rip and the escape all narrated | met since 1.1.1 |
| action validation | `legal/1` re-checks every precondition before each step | met |
| is the validator itself trustworthy? | the key branches (stale position, welded track, `extract` without the fuse) are pinned by the 24 cases in `tests/test_lastloop.pl`, and 12 more hold `legal/1` against the domain's preconditions over 130 action instances per world; the whole suite runs in under 0.5 s | met |
| illegal action strategies | plan abandoned, replan, budget | met |
| "no solution" strategies | three-level goal fallback + reactive BFS | met |

**Estimate: 17–18 / 20.**

## 4. (b)(b) Plan dynamics — 20

| The brief asks | Evidence | Verdict |
|---|---|---|
| adversary changes its plan to make the player lose | `update_modes/0` patrol/forage → hunt/raid → intercept/escape | met |
| several distinct adversaries | Warden (seize, cut-off) and Scavenger (pounce, extract) | met |
| adversaries collaborate through the plan | one joint problem; interleaved steps in the transcript | met |

**Estimate: 17–18 / 20.** The state machine has only three states; a reviewer may call it
shallow next to a full HTN or contingent plan.

## 5. (c) Transcript — 5

Winning run, commands and responses, map and status lines, planner decisions.
**5 / 5.**

## 6. (d) Report — 10

| The brief asks | State |
|---|---|
| name, one paragraph about the game, one about running it | met |
| every Prolog technique with where/how | met |
| every planner technique with where/how | met |
| ≤ 3000 words with a counter | 2998 |
| justified, no abstract, numbered sections | met |
| at least one figure/table | Figure 1, Tables 1–2 |
| ACM references | 5 entries |

**Estimate: 8–9 / 10.** Still missing: the PDDL/dialect version statement, and a division
of work.

## 7. (e) Oral — 15

Nothing prepared: no outline, no rehearsal, no slides.
**0 / 15 as it stands; 10–12 with the T04 pack.**

## 8. Total

| Stage | Estimate |
|---|---|
| as it stands | **70–76 / 100** |
| after the material gaps (T01–T06) | **81–89 / 100** |

## 9. What to fix, in order

The staged list lives in [`IMPROVEMENTS.en.md`](IMPROVEMENTS.en.md): program first
(A1–A7), then documents (B1–B7), then packaging and verification (C1–C5).

Closed since the first review: the report no longer quotes plans the transcript does not
contain (1.1.0), and `extract` is demonstrable (`start(lose)`).
Still open and worth marks: the PDDL version statement, the division of work, the oral.
