import io

p = r'D:\Program Files\Develope\知识表示\TheLastLoop\lastloop.pl'
s = io.open(p, encoding='utf-8').read()

def sub(old, new, count=1):
    global s
    assert s.count(old) >= 1, old[:60]
    s = s.replace(old, new, count)

# 1. drop the dead helper
sub("battery_text(E) :- format(atom(A), '~w/14', [E]), A.\n", "")

# 2. start/0 gains the mode line; start/1 restarts into a mode or scenario
sub('''start :-
    reset_state,
    banner,
    instructions,
    map,
    look,
    dump_baseline_problem,
    game_loop.
''', '''start :-
    reset_state,
    banner,
    instructions,
    map,
    look,
    opening_note,
    dump_baseline_problem,
    game_loop.

/* start(easy) / start(win) / ...: begin straight in a difficulty or in one
   of the three demonstration scenarios. */
start(Tag) :-
    (   difficulty_setting(Tag, _, _, _, _)
    ->  true
    ;   scenario_setting(Tag, _, _, _)
    ->  true
    ;   fail
    ),
    !,
    reset_state(Tag),
    banner,
    instructions,
    map,
    look,
    opening_note,
    dump_baseline_problem,
    game_loop.
start(Tag) :-
    format("  start(~w): no such difficulty or scenario.~n", [Tag]),
    writeln('  Try: start.   start(easy).   start(normal).   start(hard).'),
    writeln('       start(win).   start(lose).   start(fuse_lost).').

opening_note :-
    difficulty(D),
    scenario(S),
    strike_limit(N),
    (   scenario_setting(S, _, _, Blurb)
    ->  format("  Mode: ~w, scenario ~w (~w).  Setbacks allowed: ~w.~n",
               [D, S, Blurb, N])
    ;   format("  Mode: ~w.  Setbacks allowed: ~w.~n", [D, N])
    ).
''')

# 3. instructions: new commands and the setback rule
sub('''    writeln('  seed(N).       fix the dice for a demo         [free]'),
    writeln('  quit.          abandon the shift               [free]'),''',
    '''    writeln('  seed(N).       fix the dice for a demo         [free]'),
    writeln('  easy. / normal. / hard.  restart on that setting [free]'),
    writeln('  demo(win).     restart the winning demo        [free]'),
    writeln('  demo(lose).    restart the losing demo         [free]'),
    writeln('  demo(fuse_lost). restart the stolen-fuse demo  [free]'),
    writeln('  quit.          abandon the shift               [free]'),
    writeln('A seizure is survivable: you are towed to l1, the fuse is left on'),
    writeln('the platform and four units of power are gone.  Lose the last'),
    writeln('setback, or let the fuse leave the loop, and the run is over.'),''')

# 4. dispatch: difficulty switches and demo scenarios
sub('''dispatch_(drive(S))   :- !, turn_action(drive(S)).''',
    '''dispatch_(easy)       :- !, restart_into(easy).
dispatch_(normal)     :- !, restart_into(normal).
dispatch_(hard)       :- !, restart_into(hard).
dispatch_(demo(S))    :- !,
    (   scenario_setting(S, _, _, _)
    ->  restart_into(S)
    ;   writeln('  demo(win), demo(lose) or demo(fuse_lost).')
    ).
dispatch_(drive(S))   :- !, turn_action(drive(S)).''')

sub('''quit_game :-''', '''restart_into(Tag) :-
    reset_state(Tag),
    blank_line,
    opening_note,
    map,
    look,
    status_edge.

quit_game :-''')

# 5. a seizure is survivable until the strike limit runs out
sub('''apply_action(seize(V, p1, S)) :-
    !,
    av_name(V, Name),
    note('~w seals the doors and seizes your car at ~w.', [Name, S]),
    (   game_over(_) -> true ; assertz(game_over(caught)) ).''',
    '''apply_action(seize(V, p1, S)) :-
    !,
    av_name(V, Name),
    note('~w seals the doors and seizes your car at ~w.', [Name, S]),
    setback(S).

/* Setbacks: the first few seizures cost the player the fuse, four units of
   power and a tow back to the junction; the one after the last strike ends
   the run.  This is what makes a couple of bad turns recoverable without
   making the Warden toothless. */
setback(S) :-
    strikes(N0),
    strike_limit(L),
    N0 < L,
    !,
    N1 is N0 + 1,
    retract(strikes(N0)),
    assertz(strikes(N1)),
    (   inventory(Inv), select(fuse, Inv, Inv1)
    ->  retract(inventory(Inv)),
        assertz(inventory(Inv1)),
        assertz(at(fuse, S)),
        note('The fuse is knocked loose and stays on the platform at ~w.', [S])
    ;   note('They find nothing worth taking.', [])
    ),
    retract(here(_)),
    assertz(here(l1)),
    energy(E0),
    E1 is max(0, E0 - 4),
    retract(energy(E0)),
    assertz(energy(E1)),
    set_plan([], none),
    Left is L - N1,
    note('You are towed to l1 and let go with a warning.', []),
    note('Setback ~w of ~w survived (~w left).  Power ~w -> ~w.',
         [N1, L, Left, E0, E1]).

setback(_) :-
    (   game_over(_) -> true ; assertz(game_over(caught)) ).''')

# 6. the battery respects the current power cap
sub('''        E1 is min(14, E + 4),''', '''        power_cap(Cap),
        E1 is min(Cap, E + 4),''')

# 7. status line: dynamic cap, strikes
sub('''    turn_limit(TL),
    format("~n[Turn ~w/~w | power ~w/14 | load ~w/4 kg | at ~w | Warden ~w@~w | Scavenger ~w@~w]~n",
           [T, TL, E, W, H, M1, W1, M2, S1]).''',
    '''    turn_limit(TL),
    power_cap(Cap),
    strikes(St),
    strike_limit(SL),
    format("~n[Turn ~w/~w | power ~w/~w | load ~w/4 kg | at ~w | Warden ~w@~w | Scavenger ~w@~w | setbacks ~w/~w]~n",
           [T, TL, E, Cap, W, H, M1, W1, M2, S1, St, SL]).''')

# 8. scoring uses the current turn limit and keeps a small penalty per setback
sub('''    (   game_over(won)
    ->  turns(T), energy(E), Limit = 20,
        Bonus is max(0, Limit - T) * 3,
        S is 100 + E * 4 + Bonus''',
    '''    (   game_over(won)
    ->  turns(T), energy(E), turn_limit(Limit), strikes(St),
        Bonus is max(0, Limit - T) * 3,
        S is 100 + E * 4 + Bonus - St * 5''')

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('A1 patches applied')
