#!/usr/bin/env python3
"""Scan seeds for the demonstration scenarios.

Copies the game to dev/scan_game.pl with the scenario seed patched, runs a
fixed route, and reports the outcome.  Nothing in the real game is touched.
"""
import os
import re
import subprocess
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SWIPL = os.path.join(os.path.dirname(GAME), 'swipl', 'bin', 'swipl.exe')

ROUTE = """drive(l3).
clear(l2,l3).
take(wrench).
drive(l1).
clear(l3,l1).
drive(l4).
clear(l1,l4).
drop(lamp).
take(fuse).
drive(l5).
clear(l4,l5).
restore.
"""


def build(seed):
    src = open(os.path.join(GAME, 'lastloop.pl'), encoding='utf-8').read()
    src = re.sub(r"scenario_setting\(win,\s*\d+,",
                 "scenario_setting(win, %d," % seed, src)
    src = re.sub(r"scenario_setting\(lose,\s*\d+,",
                 "scenario_setting(lose, %d," % seed, src)
    src = re.sub(r"scenario_setting\(deadline,\s*\d+,",
                 "scenario_setting(deadline, %d," % seed, src)
    path = os.path.join(GAME, 'dev', 'scan_game.pl')
    open(path, 'w', encoding='utf-8', newline='\n').write(src)
    # the copy lives in dev/, so the domain file has to live there too,
    # otherwise the planner is never reached and every adversary falls back
    dom = os.path.join(GAME, 'adversary_domain.pddl')
    copy_to = os.path.join(GAME, 'dev', 'adversary_domain.pddl')
    if os.path.exists(dom):
        open(copy_to, 'w', encoding='utf-8', newline='\n').write(
            open(dom, encoding='utf-8').read())
    return path


def run(seed, tag, route):
    game = build(seed)
    p = subprocess.run([SWIPL, '-q', '-f', game, '-g', 'start(%s)' % tag, '-t', 'halt'],
                       input=route, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=GAME)
    out = p.stdout + p.stderr
    if 'YOU WIN' in out:
        v = 'WIN'
    elif 'YOU LOSE' in out:
        v = 'LOSE'
    else:
        v = 'open'
    turns = re.search(r'Turns used: (\d+)/(\d+)', out)
    score = re.search(r'SCORE: (\d+)', out)
    cuts = out.count('You cut the weld')
    setbacks = out.count('survived (')
    return v, (turns.group(0) if turns else '-'), (score.group(1) if score else '-'), cuts, setbacks


if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else 'win'
    lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, 12)
    route = ROUTE
    if len(sys.argv) > 4:
        route = open(sys.argv[4], encoding='utf-8').read()
    for seed in range(lo, hi + 1):
        v, t, s, cuts, sez = run(seed, tag, route)
        print('seed %2d  %-5s %-18s score %-4s welds cut %d  setbacks %d'
              % (seed, v, t, s, cuts, sez))
