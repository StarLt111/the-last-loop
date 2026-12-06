"""A3: mention the colour layer in the report, and pay for it by tightening elsewhere."""
import io
import sys

PATH = 'dev/make_report.py'

PAIRS = [
    (
        " 'status, inventory, history, seed(N), easy./normal./hard. and start(Tag) are free and do not '\n",
        " 'status, inventory, history, colour(on/off), seed(N), easy./normal./hard. and start(Tag) are '\n"
        " 'free and do not '\n",
    ),
    (
        " 'history/0 replays the event log.')",
        " 'history/0 replays the event log. The canvas is painted rather than printed: every marker and '\n"
        " 'every welded sleeper carries its own attribute, the status line turns red the moment either car '\n"
        " 'hunts, and the escapes are only written where the terminal is known to understand them, so a '\n"
        " 'redirected transcript stays plain text.')",
    ),
    (
        " 'Planning costs between 0.30 and 0.63 seconds per call on the machine used here, and a winning '\n"
        " 'game makes fifteen calls, about five seconds inside pyperplan. That is the price of a fresh '\n"
        " 'joint plan whenever the world changes, and the staleness test in Section 4.5 keeps it from being '\n"
        " 'paid on every turn. Robustness was checked across twelve seeds: the same route wins or loses '\n"
        " 'depending on whether a signal fault welds the night-market link, which is the intended effect of '\n"
        " 'the uncertainty, and no seed produced an '\n"
        " 'exception, a planner hang or an illegal action.')",
        " 'Planning costs 0.30 to 0.63 seconds per call, and a winning game makes fifteen calls, about five '\n"
        " 'seconds inside pyperplan: the price of a fresh joint plan whenever the world changes, kept in '\n"
        " 'check by the staleness test in Section 4.5. Twelve seeds were checked: the same route wins or '\n"
        " 'loses depending on whether a signal fault welds the night-market link, and no seed produced an '\n"
        " 'exception, a planner hang or an illegal action.')",
    ),
    (
        " 'remove the duplication. Secondly, the difficulty is knife-edge by design; a novice may lose '\n"
        " 'the first game to a weld they did not see coming, and an explicit hint (the map already marks '\n"
        " 'welds) or a slightly larger power budget would soften that without touching the planner. '\n"
        " 'Thirdly, the interface is text only; the natural next step is a web front end over the same '\n"
        " 'knowledge base, which the brief lists as bonus work. Finally, the Scavenger\\'s extract is '",
        " 'remove the duplication. Secondly, the difficulty is knife-edge by design; a novice may lose '\n"
        " 'the first game to a weld they did not see coming, and a larger power budget would soften that '\n"
        " 'without touching the planner. Thirdly, the interface is still text only; the next step is a '\n"
        " 'web front end over the same knowledge base, which the brief lists as bonus work. Finally, the '\n"
        " 'Scavenger\\'s extract is '",
    ),
]


def main():
    src = io.open(PATH, encoding='utf-8').read()
    for old, new in PAIRS:
        got = src.count(old)
        if got != 1:
            sys.exit('anchor found %d times: %r' % (got, old[:70]))
        src = src.replace(old, new, 1)
    io.open(PATH, 'w', encoding='utf-8', newline='\n').write(src)
    print('patched', PATH)


if __name__ == '__main__':
    main()
