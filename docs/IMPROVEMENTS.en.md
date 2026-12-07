# Prioritised Improvements — The Last Loop

**Language / 语言:** English · [中文](IMPROVEMENTS.md)

Ordered in three stages: **program → documents → packaging and verification**. The order
is deliberate: material produced before the program is final has to be thrown away, and a
zip is only worth building once nothing else is going to change.

Ranking rule: *lost marks × certainty ÷ hours*.

---

## Stage A — the program (8–9 h)

| Id | Item | Why | Hours |
|---|---|---|---|
| **A1 ✅** | tolerance and fixed demonstrations (`difficulty_setting/5`, `scenario_setting/4`, `setback/1`, `clear/2`, `challenge`) | the viva needs a guaranteed win *and* a guaranteed loss; without tolerance a single mistake ended the run, and without `challenge` the game could not be won at all | done |
| A2 ✅ | `seize` and `extract` reachable in normal play, and shown in the transcript | the brief asks whether every action is used | done |
| **A3 ✅** | colour (ANSI) or web interface | 30-mark interface item | done (colour) / 5 for the web UI |
| **A4 ✅** | `plunit` suite, 37 cases | regression safety before the viva | done in 1.3.0 |
| **A5 ✅** | `legal/1` vs the PDDL preconditions, instance by instance (12 cases) | removes the "two copies of the rules" weakness the report itself admits | done in 1.4.0 |
| A5 | one source of truth for the rules | `legal/1` and the PDDL preconditions can drift | 1 |
| **A6 ✅** | `LASTLOOP_BUILD` + `run.sh` | the game must run from a read-only or foreign directory | done in 1.5.0 |
| **A7 ✅** | tempers and idle sweeps (`temper/2`, `idle_round/0`) | replay value, and "uncertainty in the adversaries' decisions" | done in 1.6.0 |

## Stage B — the documents (≈ 2.5 h)

| Id | Item | Why | Hours |
|---|---|---|---|
| B1 | state the PDDL dialect/version in the report | the brief says missing tool/version information merits 0 for that section | 0.25 |
| B2 | division of work (or the solo statement) | the brief is a group assessment | 0.3 |
| B3 | re-record the transcript so it exercises all five actions | evidence for the "are they all used" question | 0.5 |
| B4 | a figure for the losing run | the report should show a loss as well as a win | 0.7 |
| B5 | real terminal screenshots instead of the rendered map | credibility | 0.25 |
| B6 | keep the word count under 3000 after every edit | a hard limit | 0.7 |

## Stage C — packaging and verification (≈ 2.5 h)

| Id | Item | Why | Hours |
|---|---|---|---|
| C1 | smoke regression (5 checks + seed sweep) | catch what A1–A7 broke | 1 |
| C2 | cold-machine run-through + `TESTLOG.md` | "please ensure your program runs on different computers" | 0.7 |
| C3 | final report check (pages, words, figure numbering) | formatting marks | 0.25 |
| C4 | re-package with the real programme/group, verify the five files | a wrong name is a formal violation | 0.2 |
| C5 | checklist, tag, push | release hygiene | 0.2 |

**Status: C1-C5 are done (v1.8.0). One command - `bash dev/c_stage.sh` - runs all 48 assertions; see `docs/TESTLOG.md`.**

## Dependencies

```
A1 ✅ ─► A2 ✅ ─► B3 ─► B4
A1 ─► A4 ─► A5
A3 ─► B5
A1..A7 ─► B1, B2, B6 ─► C1 ─► C2 ─► C3 ─► C4 ─► C5
```

The oral sits between B and C: prepare it after the documents, because it has to describe
the version that is actually submitted.

## Note on verification

Verification is not a single step at the end. Run the five-minute smoke after every A item;
C2 is the *cold-machine* run, not the first run.
