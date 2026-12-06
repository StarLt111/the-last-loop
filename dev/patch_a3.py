"""A3 -- terminal colours.

Every replacement is anchored on the exact text it replaces and the script refuses to
write the file unless all of them hit exactly once.
"""
import io
import sys

P = 'lastloop.pl'

COLOUR_BLOCK = r"""/* ------------------------------------------------------------------
   11b.  Terminal colours
   ------------------------------------------------------------------ */

set_colour_flag :-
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

rule_line :-
    hi([cyan], '~s~n', ['===============================================================']).

dash_line :-
    hi([cyan], '~s~n', ['---------------------------------------------------------------']).

colour_report :-
    (   colour_on
    ->  writeln('  Colour is on.  colour(off). turns it off; LASTLOOP_COLOR=0 does the same.')
    ;   writeln('  Colour is off.  colour(on). turns it on; LASTLOOP_COLOR=1 does the same.')
    ).

set_colour_to(on)  :- !, set_prolog_flag(color_term, true),  colour_report.
set_colour_to(off) :- !, set_prolog_flag(color_term, false), colour_report.
set_colour_to(V)   :-
    format("  colour(~w): use colour(on). or colour(off).~n", [V]).

:- initialization(set_colour_flag, now).

/* ------------------------------------------------------------------
   12.  User interface: map, look, status
   ------------------------------------------------------------------ */

map :-"""

REPLACEMENTS = [
    # 1. the help text gains the two new commands
    (
        "    writeln('  demo(recover). restore power despite a seizure [free]'),\n"
        "    writeln('  quit.          abandon the shift               [free]'),\n",
        "    writeln('  demo(recover). restore power despite a seizure [free]'),\n"
        "    writeln('  quit.          abandon the shift               [free]'),\n"
        "    writeln('  colour(on).    force colour on, colour(off). turns it off'),\n",
    ),
    # 2. dispatch arms
    (
        "dispatch_(easy)       :- !, restart_into(easy).\n",
        "dispatch_(colour)     :- !, colour_report.\n"
        "dispatch_(color)      :- !, colour_report.\n"
        "dispatch_(colour(V))  :- !, set_colour_to(V).\n"
        "dispatch_(color(V))   :- !, set_colour_to(V).\n"
        "dispatch_(easy)       :- !, restart_into(easy).\n",
    ),
    # 3. the colour section itself, inserted in front of section 12
    (
        "/* ------------------------------------------------------------------\n"
        "   12.  User interface: map, look, status\n"
        "   ------------------------------------------------------------------ */\n"
        "map :-\n",
        COLOUR_BLOCK + "\n",
    ),
    # 4. banner
    (
        "banner :-\n"
        "    blank_line,\n"
        "    writeln('==============================================================='),\n"
        "    writeln('                     T H E   L A S T   L O O P                 '),\n"
        "    writeln('==============================================================='),\n",
        "banner :-\n"
        "    blank_line,\n"
        "    rule_line,\n"
        "    hi([bold, cyan], '~s~n', ['                     T H E   L A S T   L O O P                 ']),\n"
        "    rule_line,\n",
    ),
    (
        "    writeln(' fuse for itself.  Neither of them is on your side.             '),\n"
        "    writeln('==============================================================='),\n",
        "    writeln(' fuse for itself.  Neither of them is on your side.             '),\n"
        "    rule_line,\n",
    ),
    # 5. status line: red when either car is hunting
    (
        "    strike_limit(SL),\n"
        "    format(\"~n[Turn ~w/~w | power ~w/~w | load ~w/~w kg | at ~w | Warden ~w@~w | Scavenger ~w@~w | setbacks ~w/~w]~n\",\n"
        "           [T, TL, E, Cap, W, Cap, H, M1, W1, M2, S1, St, SL]).\n",
        "    strike_limit(SL),\n"
        "    status_style(Style),\n"
        "    hi(Style, \"~n[Turn ~w/~w | power ~w/~w | load ~w/~w kg | at ~w | Warden ~w@~w | Scavenger ~w@~w | setbacks ~w/~w]~n\",\n"
        "       [T, TL, E, Cap, W, Cap, H, M1, W1, M2, S1, St, SL]).\n"
        "\n"
        "status_style(Style) :-\n"
        "    (   ( av_mode(w1, Mx), alert_mode(Mx)\n"
        "        ; av_mode(s1, My), alert_mode(My) )\n"
        "    ->  Style = [bold, red]\n"
        "    ;   Style = [dim]\n"
        "    ).\n"
        "\n"
        "alert_mode(hunt).\n"
        "alert_mode(raid).\n"
        "alert_mode(intercept).\n"
        "alert_mode(escape).\n",
    ),
    # 6. the plan line is quiet grey
    (
        "        format(\"  [plan] ~w step(s) from ~w: ~w~n\", [N, Src, P])\n",
        "        hi([dim], \"  [plan] ~w step(s) from ~w: ~w~n\", [N, Src, P])\n",
    ),
    # 7. the ending block
    (
        "    blank_line,\n"
        "    writeln('---------------------------------------------------------------'),\n"
        "    ending(Reason),\n"
        "    writeln('---------------------------------------------------------------'),\n",
        "    blank_line,\n"
        "    dash_line,\n"
        "    ending(Reason),\n"
        "    dash_line,\n",
    ),
    (
        "    format(\"  SCORE: ~w~n\", [Score]),\n",
        "    (   game_over(won)\n"
        "    ->  hi([bold, green], \"  SCORE: ~w~n\", [Score])\n"
        "    ;   hi([bold, red], \"  SCORE: ~w~n\", [Score])\n"
        "    ),\n",
    ),
    # 8. the canvas prints cell by cell when colour is on
    (
        "print_canvas(Grid) :-\n"
        "    forall(member(Row, Grid),\n"
        "           ( trim_row(Row, Row1),\n"
        "             format(\"  ~s~n\", [Row1]) )).\n",
        "print_canvas(Grid) :-\n"
        "    (   colour_on\n"
        "    ->  forall(member(Row, Grid), print_row(Row))\n"
        "    ;   forall(member(Row, Grid),\n"
        "               ( trim_row(Row, Row1),\n"
        "                 format(\"  ~s~n\", [Row1]) ))\n"
        "    ).\n"
        "\n"
        "print_row(Row) :-\n"
        "    rtrim(Row, Row1),\n"
        "    format('  '),\n"
        "    forall(member(Ch, Row1), paint(Ch)),\n"
        "    nl.\n"
        "\n"
        "rtrim([], []).\n"
        "rtrim([C | T], R) :-\n"
        "    (   C =:= 32\n"
        "    ->  rtrim(T, R1),\n"
        "        (   R1 == [] -> R = [] ; R = [C | R1] )\n"
        "    ;   R = [C | T]\n"
        "    ).\n"
        "\n"
        "paint(Ch) :-\n"
        "    (   cell_style(Ch, Style)\n"
        "    ->  ansi_format(Style, \"~c\", [Ch])\n"
        "    ;   put_char(Ch)\n"
        "    ).\n"
        "\n"
        "cell_style(0'@, [bold, green]).\n"
        "cell_style(0'W, [bold, red]).\n"
        "cell_style(0'S, [bold, magenta]).\n"
        "cell_style(0'x, [bold, yellow]).\n"
        "cell_style(0'[, [cyan]).\n"
        "cell_style(0'], [cyan]).\n"
        "cell_style(Ch, [dim]) :-\n"
        "    track_chars(Codes),\n"
        "    memberchk(Ch, Codes).\n"
        "\n"
        "track_chars(Codes) :-\n"
        "    atom_codes('-|/\\\\', Codes).\n",
    ),
]


def main():
    src = io.open(P, encoding='utf-8').read()
    for old, new in REPLACEMENTS:
        n = src.count(old)
        if n != 1:
            sys.exit('anchor found %d times, expected 1:\n%s' % (n, old[:160]))
        src = src.replace(old, new, 1)
    io.open(P, 'w', encoding='utf-8', newline='\n').write(src)
    print('patched %d anchors' % len(REPLACEMENTS))


if __name__ == '__main__':
    main()
