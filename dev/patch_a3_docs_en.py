"""A3 documentation, English file (the Chinese one was already patched)."""
import io
import sys

PATH = 'docs/USAGE.en.md'

PAIRS = [
    (
        "- `reset_state.` gives a clean second game without printing the banner again.\n",
        "- `reset_state.` gives a clean second game without printing the banner again.\n"
        "- Restarting inside a running session (`easy.`, `demo(win).`, ...) reseeds the dice: a fresh\n"
        "  session is bit-for-bit reproducible, a mid-session restart can shift the whole run by one\n"
        "  random event (a few points of score).\n",
    ),
    (
        "## 5. Commands\n",
        "Colours: you are a green `@`, the Warden a red `W`, the Scavenger a magenta `S`, a welded\n"
        "track a yellow `x`; station numbers are white and the track itself is dim grey. The whole\n"
        "status line turns red as soon as either car switches to hunt or raid, and stays dim while\n"
        "both are still patrolling. Colour is only switched on where the terminal is known to\n"
        "understand ANSI sequences (Windows Terminal, ConEmu, ANSICON, the VS Code terminal, or any\n"
        "Unix terminal); a plain `cmd.exe` window stays plain instead of printing garbage. Force it\n"
        "with `colour(on).` or by setting `LASTLOOP_COLOR=1` before starting. Redirected output is\n"
        "always plain, which is why `transcript.txt` has no escape codes in it.\n\n"
        "## 5. Commands\n",
    ),
    (
        "| `drive(l3).` | move one station (also `go(l3).` or just `l3.`) | yes | 2 |\n",
        "| `drive(l3).` | move one station (also `go(l3).` or just `l3.`) | yes | 2 |\n",
    ),
]


def main():
    src = io.open(PATH, encoding='utf-8').read()
    for old, new in PAIRS:
        if src.count(old) != 1:
            sys.exit('anchor found %d times: %r' % (src.count(old), old[:50]))
        src = src.replace(old, new, 1)
    old = ("| `look.` `map.` `status.` `inventory.` `history.` | describe, redraw, report, list, replay | no | 0 |\n")
    new = old + ("| `colour.` `colour(on).` `colour(off).` | report or force the colour setting | no | 0 |\n")
    if src.count(old) != 1:
        sys.exit('command row anchor not found')
    src = src.replace(old, new, 1)
    io.open(PATH, 'w', encoding='utf-8', newline='\n').write(src)
    print('patched', PATH)


if __name__ == '__main__':
    main()
