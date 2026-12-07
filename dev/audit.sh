#!/bin/bash
# Evidence dump for the compliance walk-through.
cd "D:/Program Files/Develope/知识表示/TheLastLoop" || exit 1
export LASTLOOP_PYTHON=D:/conda_envs/py312/python.exe
export LASTLOOP_COLOR=0
SW=../swipl/bin/swipl.exe

echo "=== 1. the five deliverables"
ls -l lastloop.pl adversary_domain.pddl adversary_problem.pddl transcript.txt report.pdf | awk '{print $5, $9}'

echo
echo "=== 2. the zip that would be submitted"
ls -l *.zip 2>/dev/null | awk '{print $5, $9}'
python tools/package_zip.py --programme CS --group 1 2>&1 | tail -3
unzip -l JC4002-CS-Group-1.zip | sed -n '3,12p'

echo
echo "=== 3. start/0 and the command list it prints"
printf 'quit.\n' | $SW -q -f lastloop.pl -g start -t halt 2>&1 | sed -n '/COMMANDS/,/Stations:/p' | head -24

echo
echo "=== 4. dynamic predicates declared"
grep -c "^:- dynamic" lastloop.pl
grep -n "^:- dynamic" lastloop.pl | head -4
awk '/^:- dynamic/{n++; for(i=1;i<=NF;i++) if ($i ~ /\/[0-9]$/) c++} END{print "dynamic declarations:", n, " predicates:", c}' lastloop.pl

echo
echo "=== 5. the domain as the planner sees it"
PYTHONPATH=../vendor python -m pyperplan adversary_domain.pddl adversary_problem.pddl 2>&1 | tail -12

echo
echo "=== 6. window/game start: is the default problem the one written now?"
$SW -q -f lastloop.pl -g "reset_state(win)" -t halt >/dev/null 2>&1
ls build/problem_1.pddl >/dev/null 2>&1 && echo "build/problem_1.pddl exists" || echo "no build/problem_1.pddl"
diff -q <(sed 's/[[:space:]]*$//' adversary_problem.pddl) <(sed 's/[[:space:]]*$//' build/problem_1.pddl) && echo "default problem == first problem of a game"

echo
echo "=== 7. the transcript"
wc -l transcript.txt | awk '{print $1, "lines"}'
grep -c "^> " transcript.txt | awk '{print $1, "command prompts"}'
echo -n "wins in transcript: "; grep -c "YOU WIN" transcript.txt
for a in cruise cut_off seize pounce extract; do printf "%-9s %s\n" "$a" "$(grep -c "$a" transcript.txt)"; done

echo
echo "=== 8. report facts"
"C:/Users/45410/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe" - <<'PY'
import docx
d = docx.Document('report.pdf'.replace('.pdf', '.docx'))
paras = [p for p in d.paragraphs]
words = sum(len(p.text.split()) for p in paras)
heads = [p.text for p in paras if p.style.name.startswith('Heading')]
imgs = len(d.inline_shapes)
print('words in paragraphs:', words)
print('headings:', len(heads), heads[:9])
print('inline images:', imgs, '| tables:', len(d.tables))
print('abstract present:', any('abstract' in p.text.lower()[:20] for p in paras))
print('word-count line:', [p.text for p in paras if p.text.startswith('Word count')])
PY

echo
echo "=== 9. portability: absolute paths baked into the game"
grep -nE "[A-Za-z]:/|/Users/|/home/" lastloop.pl | head -5
echo "(empty above means nothing machine-specific is hard-coded)"
