import io

p = r'D:\Program Files\Develope\知识表示\TheLastLoop\lastloop.pl'
s = io.open(p, encoding='utf-8').read()

def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new, 1)

sub("cost(clear,    2).", "cost(clear,    2).\ncost(challenge, 2).")

sub('''do_action(wait) :-''',
    '''/* If the Scavenger does get its hands on the fuse, the inspector can still
   force it off the car - if he is standing next to it, has a spare two units
   of traction power and room for the fuse.  The thief bolts afterwards. */
do_action(challenge) :-
    !,
    here(H),
    (   av_holds(V, fuse), av_at(V, H)
    ->  true
    ;   writeln('  No car here is holding the fuse.'), fail
    ),
    inventory(Inv0),
    item(fuse, FW, _),
    inventory_weight(Inv0, W0),
    capacity(Cap),
    W1 is W0 + FW,
    (   W1 > Cap
    ->  format("  You have no room for the fuse (~w/~w kg).  Drop something first.~n",
               [W0, Cap]), fail
    ;   energy(E0), E0 < 2
    ->  writeln('  Not enough power to chase it down.'), fail
    ;   retract(av_holds(V, fuse)),
        retract(inventory(Inv0)),
        assertz(inventory([fuse | Inv0])),
        spend(2),
        av_name(V, Name),
        note('You ram ~w and wrench the fuse back out of its cradle.', [Name]),
        (   findall(T, ( track(H, T), \\+ sealed(H, T, _) ), Ts),
            Ts \\== []
        ->  random_member(T1, Ts),
            retract(av_at(V, H)),
            assertz(av_at(V, T1)),
            note('~w scuttles away to ~w.', [Name, T1])
        ;   true
        )
    ).

do_action(wait) :-''')

sub("""    writeln('  clear(A,B).    cut a weld off track A -> B   [turn, 2 power]'),""",
    """    writeln('  clear(A,B).    cut a weld off track A -> B   [turn, 2 power]'),
    writeln('  challenge.     take the fuse back off a car   [turn, 2 power]'),""")

sub("dispatch_(clear(A,B)) :- !, turn_action(clear(A,B)).",
    "dispatch_(clear(A,B)) :- !, turn_action(clear(A,B)).\ndispatch_(challenge)  :- !, turn_action(challenge).")

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('challenge added')
