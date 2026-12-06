#!/usr/bin/env python3
"""A2 (part 1): make 'goal already holds' a first-class planning outcome.

Before this patch an adversary whose goal was already satisfied produced an
empty plan, which try_goals turned into 'cannot solve any of the goals' and a
switch to the reactive fallback - the adversary stopped being driven by the
planner even though nothing was wrong.  Now an empty plan means 'hold
position' and the fallback is only used when planning really is unavailable.
"""
import io
import sys

P = 'lastloop.pl'

OLD_REPLAN = """replan :-
    (   budget_left
    ->  spend_budget,
        update_modes,
        goal_candidates(Goals),
        (   try_goals(Goals, Actions, Used)
        ->  accept_plan(Used, Actions)
        ;   note('The planner cannot solve any of the goals in this world; the adversaries improvise.', []),
            set_plan([], fallback),
            fail
        )
    ;   note('Re-planning budget for this turn is exhausted; using the fallback.', []),
        set_plan([], fallback),
        fail
    ).
"""

NEW_REPLAN = """replan :-
    (   budget_left
    ->  spend_budget,
        update_modes,
        goal_candidates(Goals),
        (   try_goals(Goals, Outcome)
        ->  (   Outcome == holds
            ->  note('Every adversary goal already holds; they hold position.', []),
                set_plan([], planner)
            ;   Outcome = actions(Actions, Used),
                accept_plan(Used, Actions)
            ),
            true
        ;   note('The planner cannot solve any of the goals in this world; the adversaries improvise.', []),
            set_plan([], fallback),
            fail
        )
    ;   note('Re-planning budget for this turn is exhausted; using the fallback.', []),
        set_plan([], fallback),
        fail
    ).
"""

OLD_TRY = """try_goals([], _, _, _) :- fail.
try_goals([Goal | Rest], Actions, Goal) :-
    next_problem_file(Problem),
    write_problem(Goal, Problem),
    get_time(T0),
    (   catch(solve(Problem, Actions0), _, fail)
    ->  get_time(T1),
        Dt is T1 - T0,
        add_planning_time(Dt),
        (   Actions0 == []
        ->  note('The planner reports that ~w already holds; trying the next goal.', [Goal]),
            try_goals(Rest, Actions, Goal)
        ;   Actions = Actions0,
            length(Actions, Len),
            format("  [plan] ~w step(s), planned in ~2f s for ~w: ~w~n",
                   [Len, Dt, Goal, Actions])
        )
    ;   try_goals(Rest, Actions, Goal)
    ).
"""

NEW_TRY = """/* try_goals(+Goals, -Outcome).  Outcome is either
      actions(List, Goal) - the planner found work to do,
      holds               - every goal was already true in the world,
      none                - nothing to do (used internally),
   and the call fails only when the planner could not be reached or could not
   solve any of the goals at all. */
try_goals([], none).
try_goals([Goal | Rest], Outcome) :-
    next_problem_file(Problem),
    write_problem(Goal, Problem),
    get_time(T0),
    (   catch(solve(Problem, Actions0), _, fail)
    ->  get_time(T1),
        Dt is T1 - T0,
        add_planning_time(Dt),
        (   Actions0 == []
        ->  note('The planner reports that ~w already holds; trying the next goal.', [Goal]),
            try_goals(Rest, Outcome0),
            (   Outcome0 == none -> Outcome = holds ; Outcome = Outcome0 )
        ;   length(Actions0, Len),
            format("  [plan] ~w step(s), planned in ~2f s for ~w: ~w~n",
                   [Len, Dt, Goal, Actions0]),
            Outcome = actions(Actions0, Goal)
        )
    ;   try_goals(Rest, Outcome)
    ).
"""

OLD_PHASE = """adversary_phase :-
    ensure_plan,
    (   plan_source(planner), plan(P), P \\== []
    ->  execute_round(P, [], _, Rest),
        (   Rest == stale
        ->  note('A planned step is no longer legal; the plan is dropped.', []),
            set_plan([], none),
            (   budget_left
            ->  ( replan -> true ; true )
            ;   true
            ),
            (   plan_source(planner), plan(P2), P2 \\== []
            ->  execute_round(P2, [], _, Rest2),
                set_plan_rest(Rest2)
            ;   fallback_round
            )
        ;   set_plan_rest(Rest)
        )
    ;   fallback_round
    ).
"""

NEW_PHASE = """adversary_phase :-
    ensure_plan,
    (   plan_source(planner)
    ->  plan(P),
        (   P == []
        ->  note('Both adversaries are exactly where their plan wants them; they wait.', [])
        ;   execute_round(P, [], _, Rest),
            (   Rest == stale
            ->  note('A planned step is no longer legal; the plan is dropped.', []),
                set_plan([], none),
                (   budget_left
                ->  ( replan -> true ; true )
                ;   true
                ),
                (   plan_source(planner)
                ->  plan(P2),
                    (   P2 == []
                    ->  true
                    ;   execute_round(P2, [], _, Rest2),
                        set_plan_rest(Rest2)
                    )
                ;   fallback_round
                )
            ;   set_plan_rest(Rest)
            )
        )
    ;   fallback_round
    ).
"""


def main():
    s = io.open(P, encoding='utf-8').read()
    for old, new in ((OLD_REPLAN, NEW_REPLAN), (OLD_TRY, NEW_TRY),
                     (OLD_PHASE, NEW_PHASE)):
        if old not in s:
            print('MISSING ANCHOR:', old.splitlines()[0])
            sys.exit(1)
        s = s.replace(old, new, 1)
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('patched')


main()
