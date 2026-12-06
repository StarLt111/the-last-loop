"""Record several scripted sessions into one transcript file.

Session 1 keeps the full start-up banner; later sessions drop everything before the first
prompt so the file does not repeat the same thirty lines three times.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
SWIPL = os.path.join(os.path.dirname(GAME), 'swipl', 'bin', 'swipl.exe')

SESSIONS = [
    ('Session 1 - a clean win (start(win), seed 1)', 'route_win_full.txt'),
    ('Session 2 - caught once and still won (start(recover), seed 4)', 'route_recover_full.txt'),
    ('Session 3 - the Scavenger gets away with the fuse (start(lose), seed 2)', 'route_lose_full.txt'),
]


def run(script):
    cmds = [line.strip() for line in open(os.path.join(HERE, script), encoding='utf-8')
            if line.strip() and not line.startswith('#')]
    # A leading start(Tag). becomes the command line goal, so every session is a
    # clean start and no session restarts the game mid-session (a restart would
    # shift the seeded stream and make the numbers differ from the demo).
    goal = 'start'
    if cmds and cmds[0].startswith('start(') and cmds[0].endswith(').'):
        goal = cmds.pop(0)[:-1]
    env = dict(os.environ)
    env.setdefault('LASTLOOP_PYTHON', r'D:/conda_envs/py312/python.exe')
    env['LASTLOOP_COLOR'] = '0'      # a transcript is plain text, never escape codes
    proc = subprocess.Popen(
        [SWIPL, '-q', '-f', 'lastloop.pl', '-g', goal, '-t', 'halt'],
        cwd=GAME, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, bufsize=0, env=env)
    out, buf = [], b''
    while True:
        ch = proc.stdout.read(1)
        if not ch:
            break
        buf += ch
        if buf.endswith(b'\n> '):
            out.append(buf.decode('utf-8', 'replace'))
            buf = b''
            if not cmds:
                continue
            cmd = cmds.pop(0)
            out.append(cmd + '\n')
            proc.stdin.write((cmd + '\n').encode())
            proc.stdin.flush()
    out.append(buf.decode('utf-8', 'replace'))
    proc.wait()
    return ''.join(out).replace('\r\n', '\n').rstrip() + '\n'


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(GAME, 'transcript.txt')
    chunks = []
    for index, (title, script) in enumerate(SESSIONS):
        text = run(script)
        if index:
            marker = '\n> '
            cut = text.find(marker)
            text = text[cut + 1:] if cut > 0 else text
        rule = '=' * len(title)
        chunks.append('%s\n%s\n%s\n\n%s' % (rule, title, rule, text))
    body = '\n'.join(chunks)
    with open(target, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(body)
    print('wrote %s (%d lines, %d bytes)' % (target, body.count('\n'), len(body)))


if __name__ == '__main__':
    main()
