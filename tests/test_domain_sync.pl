/*  test_domain_sync.pl -- the two descriptions of the rules must agree.

    adversary_domain.pddl tells the planner what a legal step looks like; legal/1 tells
    the game whether a step the planner suggested may actually be applied.  They are
    separate pieces of text, so this unit compares them over a sample of worlds by
    enumerating every action instance over the object alphabet and checking

        legal(Instance)  <=>  the domain's precondition holds for Instance.

    A mismatch means the planner and the game disagree about the rules: either the game
    applies steps its own domain forbids, or it refuses steps the domain allows.
*/

:- use_module(library(plunit)).
:- use_module('pddl_domain.pl').

% When this file is loaded on its own, pull the game in first.
:- (   current_predicate(user:legal/1)
   ->  true
   ;   prolog_load_context(directory, Dir),
       atomic_list_concat([Dir, '..', 'lastloop.pl'], '/', Game),
       load_files(Game, [silent(true)])
   ).

:- initialization(reset_state(normal), now).

/* ------------------------------------------------------------------ */
/* every action instance over the object alphabet                      */
/* ------------------------------------------------------------------ */

av(V) :- user:av_kind(V, _).
place(S) :- user:station(S).

instances(Instances) :-
    findall(I, instance(I), Instances).

instance(cruise(V, From, To)) :- av(V), place(From), place(To).
instance(cut_off(V, A, B)) :- av(V), place(A), place(B).
instance(seize(V, p1, S)) :- av(V), place(S).
instance(pounce(V, p1, X)) :- av(V), place(X).
instance(extract(V, X)) :- av(V), place(X).

/* ------------------------------------------------------------------ */
/* worlds worth comparing                                              */
/* ------------------------------------------------------------------ */

world(opening).
world(player_carries_the_fuse).
world(a_link_is_welded).
world(the_scavenger_carries_the_fuse).
world(the_game_is_over).

build_world(opening) :-
    reset_state(normal).

build_world(player_carries_the_fuse) :-
    reset_state(normal),
    retract_all(user:at(fuse, _)),
    retract_all(user:inventory(_)),
    assertz(user:inventory([fuse, wrench, lamp])),
    retract_all(user:here(_)),
    assertz(user:here(l4)),
    retract_all(user:av_at(s1, _)),
    assertz(user:av_at(s1, l4)).

build_world(a_link_is_welded) :-
    reset_state(normal),
    assertz(user:sealed(l1, l4, 99)),
    assertz(user:sealed(l4, l5, 99)).

build_world(the_scavenger_carries_the_fuse) :-
    reset_state(normal),
    retract_all(user:at(fuse, _)),
    assertz(user:av_holds(s1, fuse)),
    retract_all(user:av_at(s1, _)),
    assertz(user:av_at(s1, l4)).

build_world(the_game_is_over) :-
    reset_state(normal),
    assertz(user:game_over(caught)).

retract_all(Template) :-
    retract(Template),
    fail.
retract_all(_).

/* ------------------------------------------------------------------ */
/* the comparison                                                      */
/* ------------------------------------------------------------------ */

disagreements(Pairs) :-
    instances(Instances),
    pddl_domain:domain_atoms(Atoms),
    findall(I-Game-Domain,
            (   member(I, Instances),
                (   user:legal(I)
                ->  Game = yes
                ;   Game = no
                ),
                (   pddl_domain:precondition_holds(I, Atoms)
                ->  Domain = yes
                ;   Domain = no
                ),
                Game \== Domain
            ),
            Pairs).

/* the same check, but one world at a time */
agrees(World) :-
    build_world(World),
    disagreements(Pairs),
    Pairs == [].

:- begin_tests(domain_sync, [cleanup(reset_state(normal))]).

test(the_domain_file_lists_the_five_actions) :-
    pddl_domain:domain_actions(Actions),
    sort(Actions, Sorted),
    Sorted == [cruise, 'cut-off', extract, pounce, seize].

test(the_domain_declares_the_expected_types) :-
    pddl_domain:domain_type_names(Names),
    sort(Names, Sorted),
    Sorted == [av, mv, object, scavenger, station, vehicle, warden],
    !.

test(the_parameters_are_typed) :-
    once(pddl_domain:domain_action(cruise, Params, _)),
    Params == ['?v'-av, '?from'-station, '?to'-station].

test(the_precondition_is_conjunctive) :-
    once(pddl_domain:domain_action('cut-off', _, Pre)),
    Pre = [and, [at, _, _], [link, _, _], [clear, _, _]],
    !.

test(the_rules_agree_in_the_opening_position) :-
    agrees(opening).

test(the_rules_agree_when_the_player_carries_the_fuse) :-
    agrees(player_carries_the_fuse).

test(the_rules_agree_with_a_welded_link) :-
    agrees(a_link_is_welded).

test(the_rules_agree_when_the_scavenger_has_the_fuse) :-
    agrees(the_scavenger_carries_the_fuse).

test(the_rules_agree_after_the_game_is_over) :-
    agrees(the_game_is_over).

test(a_weld_closes_exactly_the_steps_it_should) :-
    build_world(a_link_is_welded),
    \+ user:legal(cruise(w1, l1, l4)),
    \+ pddl_domain:precondition_holds(cruise(w1, l1, l4)),
    user:legal(cruise(w1, l1, l2)),
    !.

test(only_the_warden_may_seize_and_only_the_scavenger_may_pounce) :-
    build_world(opening),
    \+ user:legal(seize(s1, p1, l3)),
    \+ user:legal(pounce(w1, p1, l3)),
    \+ user:legal(extract(w1, l5)),
    \+ user:legal(cruise(p1, l1, l2)),
    \+ pddl_domain:precondition_holds(cruise(p1, l1, l2)).

test(a_plan_whose_first_step_is_illegal_is_refused) :-
    build_world(opening),
    user:first_steps_legal([cruise(w1, l1, l2)]),
    \+ user:first_steps_legal([cruise(w1, l3, l2)]).

:- end_tests(domain_sync).
