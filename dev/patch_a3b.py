"""A3b -- colour that actually works on Windows.

`ansi_format/3` emits nothing unless SWI already believes the stream is a terminal, and a
plain Windows console does not parse ANSI anyway (dev/vt_probe.py proves it: the console
buffer stores the literal escape).  So the game writes the escapes itself and only turns
them on when the terminal is known to understand them.
"""
import io
import sys

P = 'lastloop.pl'

OLD = """set_colour_flag :-
    (   getenv('LASTLOOP_COLOR', V)
    ->  (   V == '0'
        ->  set_prolog_flag(color_term, false)
        ;   set_prolog_flag(color_term, true)
        )
    ;   (   catch(stream_property(user_output, tty(true)), _, fail)
        ->  set_prolog_flag(color_term, true)
        ;   set_prolog_flag(color_term, false)
        )
    ).

colour_on :-
    current_prolog_flag(color_term, true).

hi(Style, Fmt, Args) :-
    (   colour_on
    ->  ansi_format(Style, Fmt, Args)
    ;   format(Fmt, Args)
    ).
"""

NEW = """set_colour_flag :-
    (   getenv('LASTLOOP_COLOR', V)
    ->  (   V == '0'
        ->  set_prolog_flag(color_term, false)
        ;   set_prolog_flag(color_term, true)
        )
    ;   (   colour_capable
        ->  set_prolog_flag(color_term, true)
        ;   set_prolog_flag(color_term, false)
        )
    ).

%  A console that understands ANSI is not something SWI can tell us: on Windows it is
%  the terminal, not the interpreter, that decides.  Ask the terminal instead.
colour_capable :-
    catch(stream_property(user_output, tty(true)), _, fail),
    (   \\+ current_prolog_flag(windows, true)
    ->  true
    ;   (   getenv('WT_SESSION', _)          % Windows Terminal / ConPTY
        ;   getenv('TERM_PROGRAM', _)        % VS Code, mintty wrappers
        ;   getenv('ConEmuANSI', 'ON')
        ;   getenv('ANSICON', _)
        )
    ).

colour_on :-
    current_prolog_flag(color_term, true).

hi(Style, Fmt, Args) :-
    (   colour_on
    ->  esc_open(Style), format(Fmt, Args), esc_close
    ;   format(Fmt, Args)
    ).

esc_open(Style) :-
    findall(C, ( member(A, Style), sgr_code(A, C) ), Codes),
    atomic_list_concat(Codes, ';', Param),
    format("~c[~wm", [27, Param]).

esc_close :-
    format("~c[0m", [27]).

sgr_code(bold, 1).
sgr_code(dim, 2).
sgr_code(red, 31).
sgr_code(green, 32).
sgr_code(yellow, 33).
sgr_code(blue, 34).
sgr_code(magenta, 35).
sgr_code(cyan, 36).
sgr_code(white, 37).
"""

REPLACEMENTS = [
    (OLD, NEW),
    # the per-cell painter writes escapes itself for the same reason
    (
        """paint(Ch) :-
    (   cell_style(Ch, Style)
    ->  ansi_format(Style, "~c", [Ch])
    ;   put_char(Ch)
    ).""",
        """paint(Ch) :-
    (   cell_style(Ch, Style)
    ->  esc_open(Style), put_char(Ch), esc_close
    ;   put_char(Ch)
    ).""",
    ),
]


def main():
    src = io.open(P, encoding='utf-8').read()
    for old, new in REPLACEMENTS:
        n = src.count(old)
        if n != 1:
            sys.exit('anchor found %d times, expected 1:\n%s' % (n, old[:200]))
        src = src.replace(old, new, 1)
    io.open(P, 'w', encoding='utf-8', newline='\n').write(src)
    print('patched %d anchors' % len(REPLACEMENTS))


if __name__ == '__main__':
    main()
