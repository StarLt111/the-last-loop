#!/usr/bin/env python3
"""Find a seed on which the 'stand still with the fuse' route loses.

Copies the game into dev/scan_game.pl with the lose seed patched and runs
dev/route_lose.txt.  Nothing in the real game is touched.
"""
import os
import re
import shutil
import subprocess
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SWIPL = os.path.join(os.path.dirname(GAME), 'swipl', 'bin', 'swipl.exe')
COPY = os.path.join(GAME, 'dev', 'scan_game.pl')


def build(seed):
    src = open(os.path.join(GAME, 'lastloop.pl'), encoding='utf-8').read()
    src = re.sub(r"scenario_setting\(lose,\s*\d+,",
                 "scenario_setting(lose, %d," % seed, src)
    open(COPY, 'w', encoding='utf-8', newline='\n').write(src)
    shutil.copyfile(os.path.join(GAME, 'adversary_domain.pddl'),
                    os.path.join(GAME, 'dev', 'adversary_domain.pddl'))


def run(seed):
    cmd = [SWIPL, '-q', '-f', COPY, '-g', 'start(lose)', '-t', 'halt']
    inp = open(os.path.join(GAME, 'dev', 'route_lose.txt'),
               encoding='utf-8').read()
    env = dict(os.environ)
    env.setdefault('LASTLOOP_PYTHON', r'D:\conda_envs\py312\python.exe')
    out = subprocess.run(cmd, cwd=os.path.join(GAME, 'dev'), input=inp,
                         capture_output=True, text=True, timeout=300, env=env)
    txt = out.stdout + out.stderr
    if 'YOU WIN' in txt:
        return 'win'
    if 'YOU LOSE' in txt:
        return 'lose'
    return 'open'


def main():
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for seed in range(lo, hi + 1):
        build(seed)
        print('%-8s %s' % ('seed %d' % seed, run(seed)))


if __name__ == '__main__':
    main()
