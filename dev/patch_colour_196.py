"""Colour: repaint when switched on, and say when the console cannot render it."""
import io

P = 'lastloop.pl'
s = io.open(P, encoding='utf-8').read()

old_report = """colour_report :-
    (   colour_on
    ->  writeln('  Colour is on.  colour(off). turns it off; LASTLOOP_COLOR=0 does the same.')
    ;   writeln('  Colour is off.  colour(on). turns it on; LASTLOOP_COLOR=1 does the same.')
    ).

set_colour_to(on)  :- !, set_prolog_flag(color_term, true),  colour_report.
"""

new_report = """colour_report :-
    (   colour_on
    ->  writeln('  Colour is on.  colour(off). turns it off; LASTLOOP_COLOR=0 does the same.'),
        (   current_prolog_flag(windows, true),
            \\+ getenv('LASTLOOP_VT', _)
        ->  writeln('  If escapes like [1;36m appear literally, this console cannot render them;'),
            writeln('  the launcher (Start-TheLastLoop.cmd) switches that on before the game.')
        ;   true
        )
    ;   writeln('  Colour is off.  colour(on). turns it on; LASTLOOP_COLOR=1 does the same.')
    ).

%  Switching colour on repaints the screen: a flag nobody can see looks like a
%  command that did nothing.
set_colour_to(on)  :-
    !,
    set_prolog_flag(color_term, true),
    colour_report,
    (   colour_on
    ->  nl, map, status_line
    ;   true
    ).
"""
assert old_report in s
s = s.replace(old_report, new_report, 1)

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('colour patched')
