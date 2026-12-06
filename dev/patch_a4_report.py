"""A4: mention the unit tests in the report, inside the 3000-word budget."""
import io
import os
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(GAME, 'dev', 'make_report.py')

OLD = """ 'check by the staleness test in Section 4.5. Twelve seeds were checked: the same route wins or '
 'loses depending on whether a signal fault welds the night-market link, and no seed produced an '
 'exception, a planner hang or an illegal action.')"""

NEW = """ 'check by the staleness test in Section 4.5. Twelve seeds were checked: the same route wins or '
 'loses depending on whether a signal fault welds the night-market link, and none produced an '
 'exception, a planner hang or an illegal action. The rules themselves are pinned by twenty-four '
 'unit tests that need neither Python nor the planner.')"""


def main():
    with io.open(PATH, encoding='utf-8') as handle:
        text = handle.read()
    if text.count(OLD) != 1:
        print('MISS: anchor found %d times' % text.count(OLD))
        sys.exit(1)
    with io.open(PATH, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text.replace(OLD, NEW))
    print('patched dev/make_report.py')


if __name__ == '__main__':
    main()
