/*  Regression tests for The Last Loop.
 *
 *  These are unit tests over the knowledge base and the rules, not over the
 *  planner: everything here runs in a few milliseconds and needs neither
 *  Python nor pyperplan.  The planner itself is exercised by the scripted
 *  runs in dev/ (route_win.txt, route_lose.txt, ...) and by the transcript.
 *
 *      swipl -q tests/run_tests.pl
 *  or, if the game is already loaded:
 *      ?- [tests/test_lastloop], run_tests.
 *
 *  Every test starts from a fresh reset_state/0 and the cleanup goal puts the
 *  world back afterwards, so the order of the tests does not matter.
 */
:- use_module(library(plunit)).

:- (   current_predicate(here/1)
   ->  true
   ;   prolog_load_context(directory, Dir),
       atomic_list_concat([Dir, '/../lastloop.pl'], Game),
       load_files(Game, [])
   ).

% Loading the game does not set up a world: start/0 is what does that.  The
% suite needs one before its first test, and every test block resets again on
% cleanup, so a stale fact from a crashed run cannot leak in.
:- initialization(reset_state(normal), now).


% Run a game action without letting its narration into the test report.
quiet(Goal) :-
    with_output_to(string(_), Goal).

put_player(Station) :-
    retractall(user:here(_)),
    assertz(user:here(Station)).

give(Items) :-
    retractall(user:inventory(_)),
    assertz(user:inventory(Items)).

% The mutable part of the world, as one comparable term.
snapshot(state(Here, Items, Energy, Turns, Seals, Adversaries)) :-
    here(Here),
    inventory(Items),
    energy(Energy),
    turns(Turns),
    findall(A-B-T, sealed(A, B, T), Seals0),
    sort(Seals0, Seals),
    findall(V-P-M, ( av_at(V, P), av_mode(V, M) ), Adversaries0),
    sort(Adversaries0, Adversaries).

% ---------------------------------------------------------------- the world

:- begin_tests(world, [cleanup(reset_state(normal))]).

test(fresh_world, [cleanup(reset_state(normal))]) :-
    here(l2),
    energy(28),
    turns(1),
    strikes(0),
    difficulty(normal),
    power_cap(28),
    turn_limit(24),
    strike_limit(2),
    inventory(Items),
    Items == [lamp],
    plan(Plan),
    Plan == [],
    \+ game_over(_).

test(reset_clears_the_previous_game, [cleanup(reset_state(normal))]) :-
    quiet(do_action(drive(l3))),
    quiet(do_action(take(wrench))),
    assertz(user:game_over(won)),
    assertz(user:sealed(l1, l2, 7)),
    reset_state(normal),
    here(l2),
    energy(28),
    turns(1),
    inventory([lamp]),
    plan([]),
    \+ game_over(_),
    \+ sealed(_, _, _),
    findall(V, av_holds(V, _), Held),
    Held == [].

test(difficulty_sets_the_limits, [cleanup(reset_state(normal))]) :-
    reset_state(hard),
    power_cap(16), turn_limit(20), strike_limit(0), energy(16),
    reset_state(easy),
    power_cap(32), turn_limit(30), strike_limit(3), energy(32).

test(a_scenario_pins_the_seed, [cleanup(reset_state(normal))]) :-
    reset_state(win),
    scenario(win),
    reset_state(deadline),
    scenario(deadline),
    turn_limit(24).

:- end_tests(world).

% ---------------------------------------------------------------- inventory

:- begin_tests(inventory, [cleanup(reset_state(normal))]).

test(take_puts_the_item_in_the_list, [cleanup(reset_state(normal))]) :-
    put_player(l3),
    inventory(Before),
    Before == [lamp],
    quiet(do_action(take(wrench))),
    inventory(After),
    memberchk(wrench, After),
    \+ at(wrench, _),
    energy(27).

test(drop_takes_it_out_again, [cleanup(reset_state(normal))]) :-
    put_player(l3),
    quiet(do_action(take(wrench))),
    quiet(do_action(drop(wrench))),
    inventory(Items),
    \+ memberchk(wrench, Items),
    at(wrench, l3).

test(capacity_refuses_the_fifth_kilogram, [cleanup(reset_state(normal))]) :-
    put_player(l4),
    give([lamp, wrench]),                 % 1 + 2 kg already aboard
    \+ quiet(do_action(take(fuse))),      % 2 kg more would make five
    inventory(Items),
    \+ memberchk(fuse, Items),
    at(fuse, l4),
    energy(28).                           % a refused take costs nothing

test(the_fuse_can_be_pulled_out_of_the_middle, [cleanup(reset_state(normal))]) :-
    put_player(l4),
    give([lamp]),
    quiet(do_action(take(fuse))),
    inventory(Before),
    memberchk(fuse, Before),
    quiet(apply_action(pounce(s1, p1, l4))),
    inventory(After),
    \+ memberchk(fuse, After),
    memberchk(lamp, After),
    av_holds(s1, fuse).

:- end_tests(inventory).

% ---------------------------------------------------------------- movement

:- begin_tests(movement, [cleanup(reset_state(normal))]).

test(drive_moves_and_costs_two_power, [cleanup(reset_state(normal))]) :-
    quiet(do_action(drive(l3))),
    here(l3),
    energy(26).

test(a_missing_track_is_refused, [cleanup(reset_state(normal))]) :-
    here(l2),
    energy(Before),
    \+ quiet(do_action(drive(l4))),       % l2 -> l4 does not exist
    here(l2),
    energy(Before).

test(a_welded_track_is_refused, [cleanup(reset_state(normal))]) :-
    assertz(user:sealed(l2, l3, 99)),
    \+ quiet(do_action(drive(l3))),
    here(l2),
    energy(28).

test(the_wrench_cuts_a_weld, [cleanup(reset_state(normal))]) :-
    put_player(l3),
    quiet(do_action(take(wrench))),
    assertz(user:sealed(l3, l1, 99)),
    quiet(do_action(clear(l3, l1))),
    \+ sealed(l3, l1, _),
    E is 28 - 1 - 2,
    energy(E).

test(a_weld_expires_on_its_own, [cleanup(reset_state(normal))]) :-
    turns(T0),
    Exp is T0 + 1,
    assertz(user:sealed(l1, l2, Exp)),
    sealed(l1, l2, Exp),
    T1 is T0 + 1,
    retract(user:turns(T0)),
    assertz(user:turns(T1)),
    turns(T1),
    quiet(expire_seals),
    \+ sealed(l1, l2, _).

:- end_tests(movement).

% ---------------------------------------------------------------- endings

:- begin_tests(endings, [cleanup(reset_state(normal))]).

test(restore_needs_the_wrench_as_well, [cleanup(reset_state(normal))]) :-
    put_player(l5),
    give([fuse]),
    \+ quiet(do_action(restore)),
    \+ game_over(_).

test(restore_at_the_substation_wins, [cleanup(reset_state(normal))]) :-
    put_player(l5),
    give([fuse, wrench]),
    quiet(do_action(restore)),
    game_over(won),
    compute_score(Score),
    Score >= 100.

test(seize_costs_one_strike_and_the_fuse, [cleanup(reset_state(normal))]) :-
    put_player(l4),
    give([lamp, fuse]),
    quiet(apply_action(seize(w1, p1, l4))),
    strikes(1),
    here(l1),
    energy(24),
    at(fuse, l4),
    inventory(Items),
    \+ memberchk(fuse, Items),
    \+ game_over(_),
    !.

test(the_last_strike_ends_the_run, [cleanup(reset_state(normal))]) :-
    reset_state(hard),                    % strike_limit(0)
    put_player(l4),
    quiet(apply_action(seize(w1, p1, l4))),
    game_over(caught).

test(the_deadline_ends_the_run, [cleanup(reset_state(normal))]) :-
    turn_limit(Limit),
    turns(T0),
    retract(user:turns(T0)),
    assertz(user:turns(Limit)),
    quiet(advance_turn),                  % one more turn than the limit allows
    game_over(deadline).

:- end_tests(endings).

% ---------------------------------------------------------------- planner-side

:- begin_tests(planner_side, [cleanup(reset_state(normal))]).

test(legal_rejects_a_stale_cruise, [cleanup(reset_state(normal))]) :-
    av_at(w1, l1),
    \+ once(legal(cruise(w1, l2, l3))),   % the Warden is not at l2
    once(legal(cruise(w1, l1, l2))).

test(legal_needs_the_fuse_to_extract, [cleanup(reset_state(normal))]) :-
    retractall(user:av_at(s1, _)),
    assertz(user:av_at(s1, l5)),
    \+ legal(extract(s1, l5)),            % the Scavenger has not taken it
    assertz(user:av_holds(s1, fuse)),
    once(legal(extract(s1, l5))).

test(a_weld_makes_a_step_illegal, [cleanup(reset_state(normal))]) :-
    once(legal(cruise(w1, l1, l2))),
    assertz(user:sealed(l1, l2, 9)),
    \+ once(legal(cruise(w1, l1, l2))).

test(three_goals_are_offered, [cleanup(reset_state(normal))]) :-
    once(goal_candidates(Goals)),
    length(Goals, 3),
    member(Joint, Goals),
    Joint = and(_, _),
    select(Joint, Goals, Singles),
    Singles = [A, B],
    A \== B,
    \+ A = and(_, _),
    \+ B = and(_, _).

test(the_temper_decides_which_goal_comes_first, [cleanup(reset_state(normal))]) :-
    forall(
        member(T, [bold, patient, methodical]),
        (   retractall(user:temper(w1, _)),
            assertz(user:temper(w1, T)),
            once(goal_candidates([First | _])),
            (   T == methodical
            ->  \+ First = and(_, _)
            ;   First = and(_, _)
            )
        )).

test(the_problem_writer_lays_out_the_world, [cleanup(reset_state(normal))]) :-
    ensure_problem_dirs,
    once(write_problem(at(s1, l4), 'build/test_problem.pddl')),
    read_file_to_string('build/test_problem.pddl', Text, []),
    sub_string(Text, _, _, _, '(define (problem lastloop-live)'),
    sub_string(Text, _, _, _, 'w1 - warden'),
    sub_string(Text, _, _, _, '(at p1 l2)'),
    sub_string(Text, _, _, _, '(exit l5)'),
    sub_string(Text, _, _, _, '(at s1 l4)'),
    !,
    delete_file('build/test_problem.pddl').

test(the_same_seed_replays_the_same_run, [cleanup(reset_state(normal))]) :-
    reset_state(win),
    random_event,
    snapshot(A),
    reset_state(win),
    random_event,
    snapshot(B),
    A == B.

:- end_tests(planner_side).
