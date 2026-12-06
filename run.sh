#!/bin/sh
# Start The Last Loop.
#
# Everything the game writes at run time (the generated problem files and the
# planner log) goes to $LASTLOOP_BUILD, which defaults to a directory under the
# system temp area.  Nothing is written into the checkout, so the game also runs
# from a read-only copy of the source tree.
#
#   ./run.sh                          # normal start
#   LASTLOOP_BUILD=./build ./run.sh   # keep the artefacts next to the game
#
set -e

here=$(cd "$(dirname "$0")" && pwd)

build="${LASTLOOP_BUILD:-${TMPDIR:-/tmp}/lastloop-build}"
if command -v cygpath >/dev/null 2>&1; then
    build=$(cygpath -w "$build")     # MSYS/Cygwin path -> native path for swipl.exe
fi
LASTLOOP_BUILD=$build
export LASTLOOP_BUILD

if ! command -v swipl >/dev/null 2>&1; then
    echo "swipl not found: install SWI-Prolog 9.2 or add it to PATH" >&2
    exit 1
fi

exec swipl -q -f "$here/lastloop.pl" -g start "$@"
