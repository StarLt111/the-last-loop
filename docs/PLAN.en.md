# Improvement Plan — The Last Loop

**Language / 语言:** English · [中文](PLAN.md)

The work that is left, in the order that protects the most marks per hour.
Full reasoning and the Chinese edition: [`PLAN.md`](PLAN.md).

---

## 1. Milestones

| Milestone | Content | Tasks | Time |
|---|---|---|---|
| **M1 submittable** | the five files exist, package checks out | T01–T03, T06 | ≈ 3.5 h |
| **M2 presentable** | can survive the viva | T04, T05 | ≈ 5 h |
| **M3 v1.1** | quality: rules in one place, tests, portable build | T07–T09 | ≈ 5.5 h |
| **M4 bonus** | web front end, difficulty presets | T10, T11 | ≈ 7 h |

## 2. Tasks

| Id | Task | Why | Est. |
|---|---|---|---|
| T01 | re-package with the real group number (`tools/package_zip.py`) | a wrong zip name is a formal violation | 10 min |
| T02 | write the division of work (or the solo statement) into the report | the brief says "group of four" | 20 min |
| T03 | cold-machine run-through + `docs/TESTLOG.md` | proves it runs on another machine | 40 min |
| T04 | 10-minute viva pack: outline, live win, live loss, Q&A | 15 marks are currently unprepared | 3 h |
| T05 | `scenario/1` + `difficulty/1` | a demonstration must not depend on luck | **done in 1.1.0** |
| T06 | three small report fixes (PDDL version, division, word budget) | 0-mark risk if the PDDL version is missing | 30 min |
| T07 | single source of truth for the rules (domain → `legal/1`) | two descriptions drift apart | 3 h |
| T08 | `plunit` suite, 12 cases | regression by eye does not scale | 2 h |
| T09 | `run.sh` + `requirements.txt` + `LASTLOOP_BUILD` | portability | 1 h |
| T10 | web front end over the same KB | bonus marks in the brief | 5 h |
| T11 | difficulty presets tuned per audience | nicer first contact | 40 min |
| T12 | `CHANGELOG.md` + `v1.1` tag | release hygiene | **done in 1.1.0** |

## 3. Calendars

**Half a day (6 h)** — T01 → T06 → T04 → T03.

**A full day (11 h)** — T01 → T06 → T04 → T02 → T07 → T08 → T09 → T03 → T05 → T12.

## 4. Branch and commit conventions

- branches: `feat/…`, `fix/…`, `docs/…`, `test/…`, `build/…`
- commits: Conventional Commits (`feat(game): …`), one logical change per commit
- releases: annotated tag `vX.Y.Z`, `CHANGELOG.md` updated in the same commit
- before pushing: `git status` clean, smokes green, `dev/make_report.py` word count ≤ 3000

## 5. Risks

| Id | Risk | Mitigation |
|---|---|---|
| R1 | a marker's machine has no pyperplan | the game degrades; the guide says how to install it |
| R2 | the report exceeds 3000 words | 2 words of headroom left; trim before adding |
| R3 | the live demonstration picks a bad seed | use `start(win)` / `start(lose)` — fixed seeds |
| R4 | the viva asks "where is this in the code?" | line-level pointers in `PROJECT.md` |
| R5 | the PDDL and the Prolog rules drift | T07, or a comparison test |

## 6. Definition of done

1. all five files in the zip, named correctly;
2. the game runs on a machine that has never seen it;
3. a winning run and a losing run both reproduce from a fixed command;
4. the report states the tool names and versions;
5. `CHANGELOG.md` and the tag match what is in the zip.
