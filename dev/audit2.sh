#!/bin/bash
# Live evidence for the marking scheme: validation, staleness, degradation.
cd "D:/Program Files/Develope/知识表示/TheLastLoop" || exit 1
export LASTLOOP_PYTHON=D:/conda_envs/py312/python.exe
export LASTLOOP_COLOR=0
SW=../swipl/bin/swipl.exe

echo "=== A. an illegal step is refused, not applied"
printf 'start(win).\ntake(fuse).\ndrive(l2).\nstatus.\nquit.\n' | \
  $SW -q -f lastloop.pl -g start -t halt 2>&1 | grep -E "Nobody|not here|There is no track|already" | head -4

echo
echo "=== B. the planner plans, the game validates, a weld changes the plan"
printf 'start(win).\ndrive(l3).\nwait.\nwait.\nquit.\n' | \
  $SW -q -f lastloop.pl -g start -t halt 2>&1 | grep -E "\[plan\]|welds|switches plan|re-plan" | head -8

echo
echo "=== C. no planner on the machine: still playable"
env -u LASTLOOP_PYTHON PATH=/c/Windows/system32:/c/Windows LASTLOOP_COLOR=0 \
  bash -c 'printf "start(win).\ndrive(l3).\nquit.\n" | '"$SW"' -q -f lastloop.pl -g start -t halt' 2>&1 \
  | grep -E "planner|improvise|YOU|>" | head -6

echo
echo "=== D. a copy in another directory still runs (portability)"
rm -rf /tmp/portable && mkdir -p /tmp/portable
cp lastloop.pl adversary_domain.pddl /tmp/portable/
cd /tmp/portable || exit 1
export LASTLOOP_BUILD=/tmp/portable-build
printf 'quit.\n' | "$OLDPWD/$SW" -q -f lastloop.pl -g start -t halt 2>&1 | grep -E "You are at|Tracks run" | head -2
echo "build dir used: $(ls /tmp/portable-build 2>/dev/null | wc -l) files"
