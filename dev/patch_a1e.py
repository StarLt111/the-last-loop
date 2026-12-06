import io

p = r'D:\Program Files\Develope\知识表示\TheLastLoop\lastloop.pl'
s = io.open(p, encoding='utf-8').read()

def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new, 1)

# cost table entry
sub("cost(use,      0).", "cost(use,      0).\ncost(clear,    2).")

# the action itself, next to drop/restore
sub('''do_action(restore) :-''',
    '''/* The wrench can also burn a weld off a track: one turn, two units of
   power.  This is the counter-play that keeps the Warden from being able to
   shut the fuse run down for good. */
do_action(clear(From, To)) :-
    !,
    here(Here),
    (   Here \\== From
    ->  format("  You are at ~w, not at ~w.~n", [Here, From]), fail
    ;   \\+ sealed(From, To, _)
    ->  format("  The track ~w -> ~w is not welded.~n", [From, To]), fail
    ;   \\+ ( inventory(I0), memberchk(wrench, I0) )
    ->  writeln('  You need the insulated wrench to cut a weld.'), fail
    ;   energy(E), E < 2
    ->  writeln('  Not enough power to run the cutter.'), fail
    ;   retract(sealed(From, To, _)),
        spend(2),
        note('You cut the weld off ~w -> ~w with the insulated wrench.', [From, To])
    ).

do_action(restore) :-''')

# instructions
sub("""    writeln('  use(battery).  burn a spare battery for +4 power [turn, 0]'),""",
    """    writeln('  use(battery).  burn a spare battery for +4 power [turn, 0]'),
    writeln('  clear(A,B).    cut a weld off track A -> B   [turn, 2 power]'),""")

# dispatch
sub("dispatch_(use(I))     :- !, turn_action(use(I)).",
    "dispatch_(use(I))     :- !, turn_action(use(I)).\ndispatch_(clear(A,B)) :- !, turn_action(clear(A,B)).")

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('clear/2 added')
