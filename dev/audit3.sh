#!/bin/bash
# Portability: run a full winning game from a copied directory, with the
# build area outside the copy and the planner found through PYTHONPATH.
set -e
SRC="D:/Program Files/Develope/知识表示/TheLastLoop"
DEST=/tmp/portable2
rm -rf "$DEST" /tmp/portable2-build
mkdir -p "$DEST"
cp "$SRC/lastloop.pl" "$SRC/adversary_domain.pddl" "$SRC/dev/route_win.txt" "$DEST/"
cd "$DEST"
export LASTLOOP_BUILD=/tmp/portable2-build
export LASTLOOP_PYTHON=D:/conda_envs/py312/python.exe
export PYTHONPATH="D:/Program Files/Develope/知识表示/vendor"
export LASTLOOP_COLOR=0
"$SRC/../swipl/bin/swipl.exe" -q -f lastloop.pl -g "start(win)" -t halt < route_win.txt 2>&1 \
  | grep -E "YOU WIN|Turns used|SCORE|Planner calls"
echo "files written to LASTLOOP_BUILD: $(ls /tmp/portable2-build | wc -l)"
echo "domain copied by the game? $(ls /tmp/portable2-build/*.pddl 2>/dev/null | wc -l) problem files"
