"""Scan seeds for the four fixed demonstrations and print the outcome.

    python dev/pin_seeds.py win 1 20
    python dev/pin_seeds.py lose 1 15
    python dev/pin_seeds.py recover 1 15
    python dev/pin_seeds.py deadline 1 8

The game is copied to dev/scan_game.pl with the seed of the requested scenario
replaced, then played with the route file dev/route_<tag>.txt (a plain list of
commands; deadline uses a column of waits).
"""
import os
import re
import shutil
import subprocess
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = os.path.join(GAME, 'dev')
SWIPL = os.path.join(os.path.dirname(GAME), 'swipl', 'bin', 'swipl.exe')


def route(tag):
    path = os.path.join(DEV, 'route_%s.txt' % tag)
    if os.path.exists(path):
        return open(path, encoding='utf-8').read().splitlines()
    if tag == 'deadline':
        return ['wait.'] * 30
    raise SystemExit('no route for %s' % tag)


def build(seed):
    src = open(os.path.join(GAME, 'lastloop.pl'), encoding='utf-8').read()
    out = re.sub(r"scenario_setting\(win,\s*\d+",
                 "scenario_setting(win, %d" % seed, src)
    assert out != src or 'scenario_setting(win, %d' % seed in src
    copy = os.path.join(DEV, 'scan_game.pl')
    open(copy, 'w', encoding='utf-8', newline='\n').write(out)
    # the copy lives in dev/, so the domain has to sit next to it or every
    # planner call fails and the adversaries silently fall back to BFS
    shutil.copyfile(os.path.join(GAME, 'adversary_domain.pddl'),
                    os.path.join(DEV, 'adversary_domain.pddl'))
    return copy


def play(copy, tag, commands):
    env = dict(os.environ)
    env['LASTLOOP_COLOR'] = '0'
    env.setdefault('LASTLOOP_PYTHON', sys.executable)
    res = subprocess.run([SWIPL, '-q', '-f', copy, '-g', 'start(win)', '-t', 'halt'],
                         input='\n'.join(commands) + '\n', text=True,
                         capture_output=True, env=env, cwd=GAME, timeout=180)
    text = res.stdout + res.stderr
    tail = text[-600:]
    score = re.search(r'SCORE: (\d+)', text)
    turns = re.search(r'Turns used: (\d+)/(\d+)', text)
    if 'YOU WIN' in tail:
        outcome = 'WIN'
    elif 'takes the fuse' in tail or 'rips the live fuse' in tail:
        outcome = 'fuse_lost'
    elif 'clamps onto' in tail or 'seized' in tail:
        outcome = 'caught'
    elif 'loop closes' in tail or 'never' in tail:
        outcome = 'deadline'
    else:
        outcome = 'open'
    setback = 'Setback 1 of' in text
    return '%s%s score=%s turns=%s' % (
        outcome, '+setback' if setback else '',
        score.group(1) if score else '?',
        turns.group(1) if turns else '?')


def main():
    tag = sys.argv[1]
    lo, hi = int(sys.argv[2]), int(sys.argv[3])
    commands = route(tag)
    for seed in range(lo, hi + 1):
        copy = build(seed)
        try:
            print('%-10s seed %-3d %s' % (tag, seed, play(copy, tag, commands)))
        except subprocess.TimeoutExpired:
            print('%-10s seed %-3d TIMEOUT' % (tag, seed))
        sys.stdout.flush()


if __name__ == '__main__':
    main()
