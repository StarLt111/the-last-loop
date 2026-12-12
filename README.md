# The Last Loop

<!-- dsh:lang-switcher:start -->
<p align="center">
  <b>English</b>
  ·
  <a href="./README.zh-CN.md">简体中文</a>
</p>
<!-- dsh:lang-switcher:end -->

A text adventure in SWI-Prolog whose two adversaries are driven by a STRIPS planner
(pyperplan) invoked from Prolog at run time.

> **Coursework:** JC4002 Knowledge Representation — Group Assessment 2026/2027.
> Requirement-by-requirement notes: [`docs/PROJECT.en.md`](docs/PROJECT.en.md)

![A coloured session](docs/images/session.png)

### The game in one paragraph

23:47, the last loop of the night, and the substation has gone dark. You are the night
inspector, parked at the Old Foundry; the only spare fuse left is on the night-market
platform and it will not seat without the insulated wrench from the depot. Two
maintenance cars still run the loop: the Warden welds tracks shut and seizes vehicles,
the Scavenger wants the fuse for itself. Every move burns power, the car carries four
kilograms, and midnight closes the line after twenty-four turns. A seizure costs the fuse,
four units of power and a strike, so you can make a mistake and still win — the difficulty
decides how many strikes you get.

### Quick start

```bash
pip install pyperplan                  # or point LASTLOOP_VENDOR at a directory holding pyperplan/
export LASTLOOP_PYTHON=$(which python) # only if the planner is not on the default interpreter
./run.sh                               # or: swipl -f lastloop.pl -g start
```

`run.sh` (POSIX) and `run.cmd` (Windows) keep the run-time files out of the checkout by
pointing `LASTLOOP_BUILD` at a directory under the temp area.  They also find the
interpreter themselves: `swipl` on `PATH` first, then a portable copy in `swipl/` or
`vendor/swipl/` (next to the game, or one level up), then the usual install locations.  If
none is found they say so and wait for a key instead of closing the window.

**Windows, the short version:** double-click `run.cmd`.  If it reports that SWI-Prolog is
missing, install it from <https://www.swi-prolog.org/download/stable> (tick *add to PATH*),
or unpack the portable build into `vendor\swipl\` next to `lastloop.pl`.

Then type `map.`, `look.`, `drive(l3).`, `take(wrench).` …

Winning route (9 turns, 201 points, reproduces exactly):

```
clear(l2,l3). drive(l3). take(wrench). clear(l3,l1). drive(l1). clear(l1,l4).
drive(l4). drop(lamp). take(fuse). challenge. clear(l4,l5). drive(l5). restore.
```

### Portable demo pack (nothing to install)

The release asset [`TheLastLoop-Portable-win64-v1.9.5.zip`](https://github.com/StarLt111/the-last-loop/releases/download/v1.9.5/TheLastLoop-Portable-win64-v1.9.2.zip)
is a 27 MB folder for an x64 Windows machine with no SWI-Prolog and no Python: it carries
both run times, the game, the optional browser page and the report. Unzip it anywhere and

- double-click `TheLastLoop.cmd` - the text game (`drive(l3).`, `look.`, `quit.`);
- double-click `TheLastLoop-Web.cmd` - the same game plus the browser page on
  <http://127.0.0.1:8080/>. The launcher waits for the port to answer before it opens the
  browser, and if the tab does not appear the address is printed in the game window.

Nothing is downloaded at run time: the launchers pin `LASTLOOP_SWIPL`, `LASTLOOP_PYTHON`
and `LASTLOOP_BUILD` themselves.

The four fixed demonstrations: `start(win)` (win, 201), `start(lose)` (the Scavenger takes
the fuse, 25), `start(recover)` (survive a seizure and still win, 163), `start(deadline)`
(never leave the platform, 5). `easy.` / `normal.` / `hard.` change the tolerance.

Full instructions, command reference, demo scripts and troubleshooting:
[`docs/USAGE.en.md`](docs/USAGE.en.md). Every command, with its cost and the exact line it
prints when it is refused: [`docs/OPERATIONS.en.md`](docs/OPERATIONS.en.md). For the ten-minute
viva, with 25 rehearsed questions: [`docs/PRESENTATION.en.md`](docs/PRESENTATION.en.md).
A phone-sized bilingual sheet (works offline):
<https://starlt111.github.io/the-last-loop/viva.html>

### Browser interface (optional)

The text game is the submission; the browser front end sits beside it and is not zipped.
From inside the game:

```
?- web.
```

then open <http://127.0.0.1:8080/> (`web(8091)` picks another port; a taken port moves the
interface on by itself). It needs nothing beyond
SWI-Prolog: the page comes from `library(http/http_server)`, and every button posts the same
command string to the same `dispatch/1` the terminal uses, so a refusal reads identically.
`webui.pl`, `webui.css` and `webui.js` have to sit next to the game; without them the text
game is unaffected and still says so.

### Layout

| Path | What it is |
|---|---|
| `lastloop.pl` | the game (entry point `start/0`) |
| `adversary_domain.pddl` | typed STRIPS domain, five actions |
| `adversary_problem.pddl` | baseline problem dumped at start-up |
| `transcript.txt` | a real, winning session |
| `report.pdf` / `report.docx` | the course report and its editable source |
| `docs/` | usage guide, project/compliance notes, improvement plan |
| `dev/` | development scripts (record the transcript, build the report, scan seeds) |
| `tests/` | `plunit` regression tests (`swipl -q tests/run_tests.pl`) |
| `run.sh` / `run.cmd` | start scripts; keep run-time files in `$LASTLOOP_BUILD` |
| `tools/package_zip.py` | builds the `JC4002-...` submission zip |
| `build/` | runtime output: generated problems and the planner log (not tracked) |

### Tests

```
swipl -q tests/run_tests.pl
```

Thirty-seven `plunit` cases, under half a second, no Python and no planner. Twenty-five of
them pin the knowledge base and the rules: the fresh world and its reset, the list
inventory and its four-kilogram limit, movement and welded tracks, the wrench, a weld
cooling off, the win, the three ways to lose, the action validator and the problem writer.
The other twelve compare the game with its own PDDL domain — `tests/pddl_domain.pl` reads
`adversary_domain.pddl` at test time and every action instance over the object alphabet is
checked to be legal in the game exactly when the domain's precondition holds. The script
exits non-zero on the first failure, so it can gate packaging.

### Requirements

SWI-Prolog 9.2.x and Python 3.10+ with pyperplan 2.1. Without the planner the game still
runs: the adversaries fall back to reactive BFS behaviour.
