"""Build the five-file submission zip the brief asks for.

    python dev/make_submission.py [--group 1] [--out dist/submission]

The archive holds exactly the five files named in the assessment, at the top
level, with the game source named after the game: lastloop.pl, adversary_domain.pddl,
adversary_problem.pddl, transcript.txt, report.pdf.  A copy of the unpacked folder
is left next to the zip so the contents can be checked without opening the archive.
"""
import argparse
import os
import shutil
import sys
import zipfile

FILES = [
    'lastloop.pl',
    'adversary_domain.pddl',
    'adversary_problem.pddl',
    'transcript.txt',
    'report.pdf',
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--group', default='1', help='group number that goes into the file name')
    ap.add_argument('--out', default='dist/submission', help='where the zip and folder are written')
    args = ap.parse_args()

    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(here)

    missing = [f for f in FILES if not os.path.isfile(f)]
    if missing:
        print('missing: ' + ', '.join(missing))
        return 1

    folder = os.path.join(here, args.out, 'JC4002-CS-Group-' + args.group)
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    os.makedirs(folder)
    for name in FILES:
        shutil.copy2(name, os.path.join(folder, name))

    name = 'JC4002-CS-Group-%s.zip' % args.group
    path = os.path.join(here, args.out, name)
    if os.path.exists(path):
        os.remove(path)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in FILES:
            z.write(os.path.join(folder, f), f)

    print('wrote %s (%.0f KB)' % (name, os.path.getsize(path) / 1024))
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            print('  %-28s %8.1f KB' % (info.filename, info.file_size / 1024))
    total = sum(i.file_size for i in zipfile.ZipFile(path).infolist())
    print('unpacked total %.0f KB, %d files' % (total / 1024, len(FILES)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
