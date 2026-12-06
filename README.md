# The Last Loop

A text adventure in SWI-Prolog whose two adversaries are driven by a STRIPS planner
(pyperplan) invoked from Prolog at run time.

> **Coursework:** JC4002 Knowledge Representation — Group Assessment 2026/2027.
> See [`docs/PROJECT.md`](docs/PROJECT.md) for the requirement-by-requirement
> compliance notes and the list of known gaps.

## The game in one paragraph

23:47, the last loop of the night, and the substation has gone dark. You are the night
inspector, parked at the Old Foundry; the only spare fuse left is on the night-market
platform and it will not seat without the insulated wrench from the depot. Two
maintenance cars still run the loop: the Warden welds tracks shut and seizes vehicles,
the Scavenger wants the fuse for itself. Every move burns power, the car carries four
kilograms, and midnight closes the line after twenty turns.

## Quick start

```bash
pip install pyperplan                 # or point LASTLOOP_VENDOR at a directory holding pyperplan/
export LASTLOOP_PYTHON=$(which python) # only if the planner is not on the default interpreter
swipl -f lastloop.pl -g start
```

Then type, for example, `map.`, `look.`, `drive(l3).`, `take(wrench).`.
Winning route (8 turns):

```
drive(l3).  take(wrench).  drive(l1).  drive(l4).  drop(lamp).
take(fuse).  drive(l5).  restore.
```

Full instructions, command reference, demo scripts and troubleshooting:
[`docs/USAGE.md`](docs/USAGE.md).

## Layout

| Path | What it is |
|---|---|
| `lastloop.pl` | the game (entry point `start/0`) |
| `adversary_domain.pddl` | typed STRIPS domain, five actions |
| `adversary_problem.pddl` | baseline problem dumped at start-up |
| `transcript.txt` | a real, winning session |
| `report.pdf` / `report.docx` | the course report and its editable source |
| `docs/` | usage guide, project/compliance notes and the improvement plan |
| `dev/` | development scripts (record the transcript, build the report) |
| `tools/package_zip.py` | builds the `JC4002-...` submission zip |
| `build/` | runtime output: generated problems and the planner log (not tracked) |

## Requirements

SWI-Prolog 9.2.x and Python 3.10+ with pyperplan 2.1. Without the planner the game still
runs: the adversaries fall back to reactive BFS behaviour.
