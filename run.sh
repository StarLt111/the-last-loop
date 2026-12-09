#!/bin/sh
# ===========================================================================
#  The Last Loop - start the game on Linux, macOS, WSL and MSYS/Git Bash.
#
#    ./run.sh                          normal start
#    LASTLOOP_BUILD=./build ./run.sh   keep the generated problems and the
#                                      planner log next to the game
#    LASTLOOP_SWIPL=/opt/swipl/bin/swipl ./run.sh
#                                      force one interpreter
#
#  Everything the game writes at run time goes to $LASTLOOP_BUILD, which
#  defaults to a directory under the system temp area.  Nothing is written
#  into the checkout, so the game also runs from a read-only copy of the
#  source tree.
# ===========================================================================
set -e

here=$(cd "$(dirname "$0")" && pwd)

build="${LASTLOOP_BUILD:-${TMPDIR:-/tmp}/lastloop-build}"
if command -v cygpath >/dev/null 2>&1; then
    build=$(cygpath -w "$build")     # MSYS/Cygwin path -> native path for swipl.exe
fi
LASTLOOP_BUILD=$build
export LASTLOOP_BUILD

# --- locate the interpreter ------------------------------------------------
swipl=${LASTLOOP_SWIPL:-}
if [ -z "$swipl" ]; then
    swipl=$(command -v swipl 2>/dev/null || true)
fi
if [ -z "$swipl" ]; then
    for candidate in \
        "$here/swipl/bin/swipl" "$here/swipl/bin/swipl.exe" \
        "$here/vendor/swipl/bin/swipl" "$here/vendor/swipl/bin/swipl.exe" \
        "$here/../swipl/bin/swipl" "$here/../swipl/bin/swipl.exe" \
        /usr/local/bin/swipl /usr/bin/swipl /opt/swipl/bin/swipl
    do
        if [ -x "$candidate" ]; then swipl=$candidate; break; fi
    done
fi

if [ -z "$swipl" ] || [ ! -x "$swipl" ]; then
    cat >&2 <<'EOF'

  SWI-Prolog was not found, so the game cannot start.

  Install SWI-Prolog 9.2 (https://www.swi-prolog.org/download/stable), or put
  a portable copy in vendor/swipl/ next to this file, or point LASTLOOP_SWIPL
  at an interpreter:

      LASTLOOP_SWIPL=/path/to/swipl ./run.sh
EOF
    exit 1
fi

exec "$swipl" -q -f "$here/lastloop.pl" -g start "$@"
