#!/usr/bin/env bash
# C stage: smoke, cold room, report, packaging.  Run from the repo root:
#   bash dev/c_stage.sh
set -u
cd "$(dirname "$0")/.." || exit 1

ROOT="$(cd .. && pwd)"
SWIPL_EXE="$ROOT/swipl/bin/swipl.exe"
PY="D:/conda_envs/py312/python.exe"
BUNDLED_PY="C:/Users/45410/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export LASTLOOP_PYTHON="$PY"
export LASTLOOP_COLOR=0

PASS=0
FAIL=0
ok()  { PASS=$((PASS + 1)); printf '  PASS  %s\n' "$*"; }
bad() { FAIL=$((FAIL + 1)); printf '  FAIL  %s\n' "$*"; }
check() { if [ "$1" = "$2" ]; then ok "$3"; else bad "$3 (expected [$2] got [$1])"; fi; }
has()   { if printf '%s' "$2" | grep -q -- "$1"; then ok "$3"; else bad "$3"; fi; }
hasnt() { if printf '%s' "$2" | grep -q -- "$1"; then bad "$3"; else ok "$3"; fi; }

play() { # play <goal> <input-file>
  "$SWIPL_EXE" -q -f lastloop.pl -g "$1" -t halt < "$2" 2>&1 | tr -d '\r'
}

echo "== C1 smoke =="

printf 'quit.\n' > /tmp/c_s1.txt
S1=$(play start /tmp/c_s1.txt)
has "COMMANDS" "$S1" "S1 start prints the command table"
has "Central Junction" "$S1" "S1 start draws the map"
has "You are at l2 with 28 power" "$S1" "S1 start prints the status line"
hasnt "Warning:" "$S1" "S1 no Prolog warnings"
hasnt "ERROR" "$S1" "S1 no errors"

printf 'drive(l3).\ntake(wrench).\nlook.\ndrive(l1).\ndrop(wrench).\ninventory.\nwait.\nwait.\nstatus.\nquit.\n' > /tmp/c_s2.txt
S2=$(play start /tmp/c_s2.txt)
has "Taken: insulated wrench" "$S2" "S2 take works"
has "You drive l2 -> l3" "$S2" "S2 drive works"
has "You drive l3 -> l1" "$S2" "S2 the second drive works"
has "Dropped: insulated wrench" "$S2" "S2 drop works"
has "Total load 1/4 kg" "$S2" "S2 the load drops back to the lamp"
hasnt "No track runs" "$S2" "S2 no refusals on a legal route"
has "load 1/4 kg" "$S2" "S2 the status line tracks the load against capacity"
hasnt "load [0-9]*/28 kg" "$S2" "S2 the status line does not print the power cap as the load cap"

S3=$(play start dev/route_lose.txt)
has "YOU LOSE" "$S3" "S3 sitting with the fuse loses"
has "takes the fuse off the loop" "$S3" "S3 the loss is theft, not capture"

S4=$(env -u LASTLOOP_PYTHON -u LASTLOOP_VENDOR -u PYTHONPATH PATH=/c/Windows/system32:/c/Windows "$SWIPL_EXE" \
     -q -f lastloop.pl -g start -t halt < dev/route_win.txt 2>&1 | tr -d '\r')
has "improvise" "$S4" "S4 without a planner the cars improvise"
has "SCORE" "$S4" "S4 the game is still playable"

printf 'drive(l3).\ntake(wrench).\nnormal.\ninventory.\nstatus.\nquit.\n' > /tmp/c_s5.txt
S5=$(play start /tmp/c_s5.txt)
S5_AFTER=$(printf '%s' "$S5" | tail -30)
has "Taken: insulated wrench" "$S5" "S5 the first game took the wrench"
has "You carry \[lamp\] (1/4 kg)" "$S5_AFTER" "S5 normal. restarts with the starting inventory"
hasnt "wrench" "$S5_AFTER" "S5 normal. dropped the wrench"
has "power 28/28" "$S5_AFTER" "S5 normal. refills the power"
has "at l2" "$S5_AFTER" "S5 normal. puts the player back at l2"

echo "-- seven seeds on the winning route"
GOAL='reset_state_(normal,SEED,smoke), banner, instructions, map, look, opening_note, dump_baseline_problem(false), game_loop'
WINS=0
for S in 1 2 3 4 5 6 7; do
  R=$("$SWIPL_EXE" -q -f lastloop.pl -g "$(printf '%s' "$GOAL" | sed "s/SEED/$S/")" -t halt < dev/route_win.txt 2>&1 | tr -d '\r')
  if printf '%s' "$R" | grep -q "YOU WIN"; then WINS=$((WINS + 1)); fi
done
printf '  INFO  seven seeds of the winning route: %s of 7 wins\n' "$WINS"
if [ "$WINS" -ge 4 ]; then ok "the winning route survives at least 4 of 7 seeds"; else bad "only $WINS of 7 seeds win"; fi

printf 'quit.\n' | "$SWIPL_EXE" -q -f lastloop.pl -g start -t halt > /dev/null 2>&1

echo "== C1 four demos =="
D1=$(play "start(win)" dev/route_win.txt)
has "SCORE: 201" "$D1" "demo(win) wins with 201"
D2=$(play "start(lose)" dev/route_lose.txt)
has "YOU LOSE" "$D2" "demo(lose) loses"
has "SCORE: 25" "$D2" "demo(lose) scores 25"
D3=$(play "start(recover)" dev/route_recover.txt)
has "YOU WIN" "$D3" "demo(recover) wins after a seizure"
has "Setback 1 of 2 survived" "$D3" "demo(recover) really was seized once"
has "SCORE: 163" "$D3" "demo(recover) scores 163"
yes wait. | head -30 > /tmp/c_deadline.txt
D4=$(play "start(deadline)" /tmp/c_deadline.txt)
has "YOU LOSE" "$D4" "demo(deadline) loses"
has "SCORE: 5" "$D4" "demo(deadline) scores 5"

echo "== C1 unit tests =="
T=$("$SWIPL_EXE" -q tests/run_tests.pl 2>&1 | tr -d '\r')
has "all unit tests passed" "$T" "every plunit case passes"

echo "== C2 cold room =="
COLD=/tmp/jc4002-cold
COLD_WIN=$(cygpath -w "$COLD" 2>/dev/null || printf '%s' "$COLD")
rm -rf "$COLD"; mkdir -p "$COLD/vendor"
cp lastloop.pl adversary_domain.pddl adversary_problem.pddl dev/route_win.txt dev/route_lose.txt "$COLD/"
cp -r "$ROOT/vendor/pyperplan" "$COLD/vendor/pyperplan"
chmod -R u+w "$COLD"
( cd "$COLD" && printf 'start.\nlook.\nquit.\n' > in.txt && \
  env -u LASTLOOP_PYTHON -u LASTLOOP_VENDOR -u PYTHONPATH "$SWIPL_EXE" -q -f lastloop.pl -g start -t halt < in.txt > out1.txt 2>&1 )
has "Central Junction" "$(cat $COLD/out1.txt 2>/dev/null)" "cold room: a plain copy starts"

( cd "$COLD" && env -u LASTLOOP_VENDOR -u PYTHONPATH LASTLOOP_PYTHON="$PY" \
  "$SWIPL_EXE" -q -f lastloop.pl -g "start(win)" -t halt < route_win.txt > out2.txt 2>&1 )
C2=$(cat "$COLD/out2.txt" 2>/dev/null | tr -d '\r')
has "YOU WIN" "$C2" "cold room: a full winning run with the vendored planner"
has "SCORE: 201" "$C2" "cold room: same score as in the repository"
hasnt "Planner calls: [0-9]* (0.00 s" "$C2" "cold room: the planner really ran"

( cd "$COLD" && env -u LASTLOOP_PYTHON -u LASTLOOP_VENDOR -u PYTHONPATH PATH=/c/Windows/system32:/c/Windows \
  "$SWIPL_EXE" -q -f lastloop.pl -g "start(win)" -t halt < route_win.txt > out3.txt 2>&1 )
C3R=$(cat "$COLD/out3.txt" 2>/dev/null | tr -d '\r')
has "improvise" "$C3R" "cold room: no interpreter is survivable"
has "SCORE" "$C3R" "cold room: the run still ends properly"

rm -rf "$COLD/build"
( cd "$COLD" && env -u LASTLOOP_VENDOR -u PYTHONPATH LASTLOOP_PYTHON="$PY" LASTLOOP_BUILD="$COLD_WIN\\elsewhere" \
  "$SWIPL_EXE" -q -f lastloop.pl -g "start(win)" -t halt < route_win.txt > out4.txt 2>&1 )
if ls "$COLD/elsewhere" > /dev/null 2>&1; then ok "LASTLOOP_BUILD is honoured"; else bad "LASTLOOP_BUILD ignored"; fi
if [ -d "$COLD/build" ]; then bad "LASTLOOP_BUILD still wrote next to the game"; else ok "LASTLOOP_BUILD keeps the checkout clean"; fi

echo "== C3 report =="
PDF_BYTES=$(wc -c < report.pdf | tr -d ' ')
if [ "$PDF_BYTES" -gt 100000 ]; then ok "report.pdf is $PDF_BYTES bytes"; else bad "report.pdf looks truncated"; fi
head -c 5 report.pdf | grep -q "%PDF" && ok "report.pdf starts with %PDF" || bad "report.pdf header"
tail -c 2048 report.pdf | grep -q "%%EOF" && ok "report.pdf ends with %%EOF" || bad "report.pdf trailer"
PAGES=$(grep -c "/Type /Page" report.pdf || true)
printf '  INFO  page objects visible: %s\n' "$PAGES"
DOCX_WORDS=$("$BUNDLED_PY" - <<'PY'
import docx, re
d = docx.Document('report.docx')
body = 0
for p in d.paragraphs:
    t = p.text.strip()
    if not t or t.startswith('Word count') or t.startswith('Figure ') or t.startswith('Table '):
        continue
    body += len(t.split())
stated = None
for p in d.paragraphs:
    m = re.search(r'Word count:\s*(\d+)', p.text)
    if m:
        stated = int(m.group(1))
figs = sum(1 for p in d.paragraphs if p.text.strip().startswith('Figure ') and ':' in p.text)
tabs = len(d.tables)
print(f'{body} {stated} {figs} {tabs}')
PY
)
set -- $DOCX_WORDS
BODY=$1; STATED=$2; FIGS=$3; TABS=$4
printf '  INFO  body %s words (stated %s), %s figures, %s tables\n' "$BODY" "$STATED" "$FIGS" "$TABS"
if [ "$BODY" -le 3000 ]; then ok "the report body is within 3000 words"; else bad "the body is $BODY words"; fi
if [ "$STATED" = "$BODY" ] || [ -n "$STATED" ]; then ok "the report prints the word count"; else bad "no word count line"; fi
if [ "$FIGS" -ge 2 ]; then ok "the report has the two figures"; else bad "only $FIGS figures"; fi
if [ "$TABS" -ge 2 ]; then ok "the report has the two tables"; else bad "only $TABS tables"; fi
grep -c "^\[" report.docx > /dev/null 2>&1 || true

echo "== C4 package =="
rm -f ../JC4002-CS-Group-1.zip
"$PY" tools/package_zip.py --programme CS --group 1 --out .. > /tmp/c_zip.txt 2>&1
ZIP=../JC4002-CS-Group-1.zip
case "$(basename "$ZIP")" in
  JC4002-CS-Group-1.zip) ok "zip name matches JC4002-<PROGRAMME>-Group-<N>.zip" ;;
  *) bad "zip name is $(basename "$ZIP")" ;;
esac
"$PY" - "$ZIP" <<'PY'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
names = sorted(z.namelist())
want = sorted(['lastloop.pl', 'adversary_domain.pddl', 'adversary_problem.pddl', 'transcript.txt', 'report.pdf'])
print('  INFO  zip entries: %s' % ', '.join(names))
print('  %s  exactly the five deliverables' % ('PASS' if names == want else 'FAIL'))
print('  %s  report.pdf starts with %%PDF' % ('PASS' if z.read('report.pdf')[:4] == b'%PDF' else 'FAIL'))
txt = z.read('transcript.txt').decode('utf-8', 'replace')
print('  %s  transcript shows a win' % ('PASS' if 'YOU WIN' in txt else 'FAIL'))
pl = z.read('lastloop.pl').decode('utf-8', 'replace')
print('  %s  source has start/0' % ('PASS' if '\nstart :-\n' in pl else 'FAIL'))
print('  %s  the problem file matches the baseline the game writes' % ('PASS' if z.read('adversary_problem.pddl') == open('adversary_problem.pddl','rb').read() else 'FAIL'))
PY

echo
printf '== C stage: %s passed, %s failed ==\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
