"""Drive the game through a scripted session and record it as a transcript.

The commands are echoed at each '> ' prompt so the result reads exactly like
an interactive terminal session.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
SWIPL = os.path.join(os.path.dirname(GAME), 'swipl', 'bin', 'swipl.exe')

script = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'demo.txt')
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'transcript.txt')

cmds = [line.strip() for line in open(script, encoding='utf-8') if line.strip()]

env = dict(os.environ)
env.setdefault('LASTLOOP_PYTHON', r'D:/conda_envs/py312/python.exe')
env['LASTLOOP_COLOR'] = '0'          # a transcript is plain text, never escape codes

proc = subprocess.Popen(
    [SWIPL, '-q', '-f', 'lastloop.pl', '-g', 'start', '-t', 'halt'],
    cwd=GAME, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT, bufsize=0, env=env)

out = []
buf = b''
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

text = ''.join(out)
text = text.replace('\r\n', '\n').rstrip() + '\n'
with open(target, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(text)
print('wrote %s (%d lines)' % (target, text.count('\n')))
