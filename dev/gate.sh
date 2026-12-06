#!/bin/bash
# Final A7 gate: the unit tests plus the four fixed demonstrations.
cd "D:/Program Files/Develope/知识表示/TheLastLoop" || exit 1
export LASTLOOP_PYTHON=D:/conda_envs/py312/python.exe
export LASTLOOP_COLOR=0
SW=../swipl/bin/swipl.exe

echo "== tests"
$SW -q tests/run_tests.pl 2>/dev/null | tail -2

run_demo () {
  local tag="$1" goal="$2" route="$3"
  local out
  if [ -n "$route" ]; then
    out=$($SW -q -f lastloop.pl -g "$goal" -t halt < "$route" 2>&1)
  else
    out=$(seq 1 30 | sed 's/.*/wait./' | $SW -q -f lastloop.pl -g "$goal" -t halt 2>&1)
  fi
  printf '%-8s %-10s %-22s %s\n' \
    "$tag" \
    "$(echo "$out" | grep -oE 'YOU (WIN|LOSE)' | head -1)" \
    "$(echo "$out" | grep -oE 'Turns used: [0-9]+/[0-9]+' | head -1)" \
    "$(echo "$out" | grep -oE 'SCORE: [0-9]+' | head -1)"
}

echo "== demonstrations"
run_demo win     "start(win)"     dev/route_win.txt
run_demo lose    "start(lose)"    dev/route_lose.txt
run_demo recover "start(recover)" dev/route_recover.txt
run_demo deadline "start(deadline)" ""
