"""Trim 20-30 words from the report after the colour paragraph was added."""
import io
import sys

PATH = 'dev/make_report.py'

PAIRS = [
    (
        " 'fuse is, to which tracks have been welded, and to each other. A game lasts between ten and '\n"
        " 'twenty-four turns, and there are four ways to end it - one win and three losses. A seizure is '\n",
        " 'fuse is, to which tracks have been welded, and to each other. A game lasts ten to twenty-four '\n"
        " 'turns and ends one of four ways - one win, three losses. A seizure is '\n",
    ),
    (
        " 'compound '\n 'data structure: the state is a flat set of facts, which is what lets '\n"
        " 'the planner-facing code read it directly. reset_state/0 retracts all twenty-four predicates and '\n",
        " 'compound '\n 'structure: the state is a flat set of facts, which the planner-facing code reads '\n"
        " 'directly. reset_state/0 retracts all twenty-four predicates and '\n",
    ),
    (
        " 'happens to be - on a platform, in the player\\'s car or in the Scavenger\\'s. The goal block is '\n"
        " 'the joint goal. Each call writes to a fresh file, build/problem_N.pddl, so the solution file '\n"
        " 'that pyperplan writes next to it can never be confused with the previous one; the baseline '\n"
        " 'problem that the brief asks for is dumped once by start/0 into adversary_problem.pddl and is '\n"
        " 'the first problem of every game.')",
        " 'happens to be - on a platform, in the player\\'s car or in the Scavenger\\'s. The goal block is '\n"
        " 'the joint goal. Each call writes to a fresh file, build/problem_N.pddl, so the solution file '\n"
        " 'that pyperplan writes next to it can never be confused with the previous one; the baseline '\n"
        " 'problem the brief asks for is dumped by start/0 into adversary_problem.pddl, the first '\n"
        " 'problem of every game.')",
    ),
    (
        " 'The implementation was exercised on every code path that matters. Table 2 summarises five '\n"
        " 'runs; each was started from a fresh reset_state/0 and each was checked against the transcript '\n"
        " 'or the log that the run produced. The winning route is ten turns long and spends two welded '\n",
        " 'Every code path was exercised. Table 2 summarises five runs, each started from a fresh '\n"
        " 'reset_state/0 and checked against the transcript or log the run produced. The winning route '\n"
        " 'is ten turns long and spends two welded '\n",
    ),
]


def main():
    src = io.open(PATH, encoding='utf-8').read()
    for old, new in PAIRS:
        got = src.count(old)
        if got != 1:
            sys.exit('anchor found %d times: %r' % (got, old[:60]))
        src = src.replace(old, new, 1)
    io.open(PATH, 'w', encoding='utf-8', newline='\n').write(src)
    print('patched', PATH)


if __name__ == '__main__':
    main()
