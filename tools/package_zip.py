#!/usr/bin/env python3
"""Package the five submission files into the JC4002 zip.

Usage:
    python tools/package_zip.py                 # JC4002-CS-Group-1.zip in the parent dir
    python tools/package_zip.py --programme AI --group 7 --out .

The zip contains exactly the files the brief asks for:
    lastloop.pl, adversary_domain.pddl, adversary_problem.pddl,
    transcript.txt, report.pdf
"""
import argparse
import os
import sys
import zipfile

FILES = [
    'lastloop.pl',
    'adversary_domain.pddl',
    'adversary_problem.pddl',
    'transcript.txt',
    'report.pdf',
]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--programme', default='CS', help='CS, AI or BMIS (default: CS)')
    ap.add_argument('--group', default='1', help='group number (default: 1)')
    ap.add_argument('--out', default=os.path.dirname(ROOT),
                    help='output directory (default: the directory above the repo)')
    args = ap.parse_args(argv)

    missing = [f for f in FILES if not os.path.isfile(os.path.join(ROOT, f))]
    if missing:
        sys.exit('missing file(s): ' + ', '.join(missing))

    name = 'JC4002-%s-Group-%s.zip' % (args.programme, args.group)
    target = os.path.join(args.out, name)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in FILES:
            z.write(os.path.join(ROOT, f), f)

    print('wrote %s (%d bytes)' % (target, os.path.getsize(target)))
    with zipfile.ZipFile(target) as z:
        for info in z.infolist():
            print('  %-28s %8d' % (info.filename, info.file_size))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
