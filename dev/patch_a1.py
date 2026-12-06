import io, re, sys

p = r'D:\Program Files\Develope\知识表示\TheLastLoop\lastloop.pl'
s = io.open(p, encoding='utf-8').read()

start = s.index('reset_state :-\n    set_random(seed(20261206)),')
end_marker = '    assertz(planner_stat(seconds, 0.0)).\n'
end = s.index(end_marker) + len(end_marker)

new = '''reset_state :-
    (   difficulty(D0)
    ->  true
    ;   D0 = normal
    ),
    reset_state(D0).

/* reset_state(Tag): Tag is a difficulty (easy/normal/hard) or a demo
   scenario (win/lose/fuse_lost).  A scenario pins the seed as well, which is
   what makes the runs in the transcript reproducible. */
reset_state(Tag) :-
    (   difficulty_setting(Tag, _, _, _, _)
    ->  reset_state_(Tag, 20261206, Tag)
    ;   scenario_setting(Tag, Seed, Diff, _)
    ->  reset_state_(Diff, Seed, Tag)
    ;   reset_state_(normal, 20261206, normal)
    ).

reset_state_(Diff, Seed, Tag) :-
    difficulty_setting(Diff, Cap, Start, Limit, Strikes),
    set_random(seed(Seed)),
    retractall(here(_)),
    retractall(at(_, _)),
    retractall(inventory(_)),
    retractall(av_at(_, _)),
    retractall(av_mode(_, _)),
    retractall(av_holds(_, _)),
    retractall(sealed(_, _, _)),
    retractall(turns(_)),
    retractall(energy(_)),
    retractall(score(_)),
    retractall(game_over(_)),
    retractall(flag(_)),
    retractall(plan(_)),
    retractall(plan_ctx(_)),
    retractall(plan_source(_)),
    retractall(replans(_)),
    retractall(turn_budget(_)),
    retractall(log(_)),
    retractall(planner_stat(_, _)),
    retractall(strikes(_)),
    retractall(difficulty(_)),
    retractall(power_cap(_)),
    retractall(strike_limit(_)),
    retractall(turn_limit(_)),
    retractall(scenario(_)),

    assertz(difficulty(Diff)),
    assertz(power_cap(Cap)),
    assertz(strike_limit(Strikes)),
    assertz(turn_limit(Limit)),
    assertz(scenario(Tag)),
    assertz(strikes(0)),
    assertz(here(l2)),
    assertz(inventory([lamp])),
    assertz(at(wrench, l3)),
    assertz(at(fuse, l4)),
    assertz(at(battery, l1)),
    assertz(at(battery, l3)),
    assertz(av_at(w1, l1)),
    assertz(av_at(s1, l3)),
    assertz(av_mode(w1, patrol)),
    assertz(av_mode(s1, forage)),
    assertz(turns(1)),
    assertz(energy(Start)),
    assertz(score(0)),
    assertz(plan([])),
    assertz(plan_source(none)),
    assertz(replans(0)),
    assertz(turn_budget(2)),
    assertz(planner_stat(calls, 0)),
    assertz(planner_stat(seconds, 0.0)).
'''
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('reset_state rewritten')
