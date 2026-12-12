/*  ====================================================================
    The Last Loop
    A PDDL-driven text adventure for JC4002 Knowledge Representation
    --------------------------------------------------------------------
    You are the night inspector of a one-way loop line.  The last train
    has gone; the substation at l5 is dead and the only spare ceramic
    fuse is on the night-market platform at l4.  Two autonomous cars
    share the loop with you: the Warden (w1), which welds tracks shut
    and seizes vehicles, and the Scavenger (s1), which wants the fuse
    for itself.  Their behaviour is driven by an external STRIPS
    planner (Pyperplan): every time the world changes the planner is
    asked for a joint plan for both cars, and the plan is executed
    step by step, with every step re-validated against the world.

    Run with SWI-Prolog:
        swipl lastloop.pl
        ?- start.
    ==================================================================== */

:- use_module(library(lists)).
:- use_module(library(random)).
:- use_module(library(process)).
:- use_module(library(readutil)).
:- use_module(library(filesex)).

/* ------------------------------------------------------------------
   1.  Dynamic knowledge base (the mutable part of the world model)
   ------------------------------------------------------------------ */
:- dynamic here/1.            % here(Station)      player's car
:- dynamic at/2.              % at(Item, Station)  items on a platform
:- dynamic inventory/1.       % inventory(List)    ordered, weighted list
:- dynamic av_at/2.           % av_at(Av, Station) adversary cars
:- dynamic av_mode/2.         % av_mode(Av, Mode)  patrol/hunt/...
:- dynamic av_holds/2.        % av_holds(Av, Item) adversary carrying an item
:- dynamic sealed/3.          % sealed(From, To, ExpiryTurn)
:- dynamic turns/1.
:- dynamic energy/1.
:- dynamic score/1.
:- dynamic game_over/1.       % game_over(Reason)
:- dynamic flag/1.
:- dynamic plan/1.            % plan(List)  remaining joint plan
:- dynamic plan_ctx/1.
:- dynamic plan_source/1.     % planner | fallback | none
:- dynamic replans/1.
:- dynamic turn_budget/1.
:- dynamic log/1.
:- dynamic planner_backend/1.
:- dynamic planner_stat/2.
:- dynamic game_dir_fact/1.
:- dynamic difficulty/1.      % easy | normal | hard
:- dynamic power_cap/1.       % maximum traction power at this difficulty
:- dynamic strike_limit/1.    % seizures survived before the run ends
:- dynamic strikes/1.         % seizures survived so far
:- dynamic turn_limit/1.      % turn the loop closes on
:- dynamic scenario/1.        % which opening this run began from

:- prolog_load_context(directory, Dir),
   assertz(game_dir_fact(Dir)).

/* ------------------------------------------------------------------
   2.  Static world knowledge
   ------------------------------------------------------------------ */
station(l1). station(l2). station(l3). station(l4). station(l5).

station_name(l1, 'Central Junction').
station_name(l2, 'Old Foundry').
station_name(l3, 'Rolling Stock Depot').
station_name(l4, 'Night Market').
station_name(l5, 'Substation').

/* one-way tracks: two three-station loops sharing l1 (a figure eight) */
track(l1, l2).
track(l2, l3).
track(l3, l1).
track(l1, l4).
track(l4, l5).
track(l5, l1).

/* weight of every item, in kilograms */
item(fuse,    2, 'ceramic fuse').
item(wrench,  2, 'insulated wrench').
item(lamp,    1, 'hand lamp').
item(battery, 1, 'spare battery').

capacity(4).              % kg the player's car can carry
% the goods siding at the substation is the only way off the loop
exit_station(l5).
/* which machine may do what: the PDDL types say the same thing */
av_kind(w1, warden).
av_kind(s1, scavenger).

/* Difficulty presets: power cap, starting power, turn limit, and how many
   setbacks the player survives.  A setback is a seizure the player walks
   away from: the Warden tows the car to l1, the fuse is left on the
   platform and four units of power are lost.  The (N+1)th seizure, a fuse
   taken off the loop, or midnight still ends the run.                   */
difficulty_setting(easy,   32, 32, 30, 3).
difficulty_setting(normal, 28, 28, 24, 2).
difficulty_setting(hard,   16, 16, 20, 0).

/* Demonstration scenarios: a fixed seed and a fixed opening, so that the
   winning run and the losing run used in the transcript reproduce exactly. */
scenario_setting(win, 1, normal, 'the clean fuse run').
scenario_setting(lose, 2, normal, 'take the fuse and sit still').
scenario_setting(deadline, 6, normal, 'sit still until the loop closes').
scenario_setting(recover, 4, normal, 'survive a seizure and still win').

cost(drive,    2).
cost(take,     1).
cost(drop,     1).
cost(restore,  1).
cost(use,      0).
cost(clear,    2).
cost(challenge, 2).
cost(wait,     0).

av_name(w1, 'Warden').
av_name(s1, 'Scavenger').

/* character-canvas positions for the map drawing ------------------- */
pos(l2, 2, 9).
pos(l3, 12, 9).
pos(l1, 7, 24).
pos(l4, 2, 39).
pos(l5, 12, 39).

/* ------------------------------------------------------------------
   3.  State initialisation
   ------------------------------------------------------------------ */
reset_state :-
    (   difficulty(D0)
    ->  true
    ;   D0 = normal
    ),
    reset_state(D0).

/* reset_state(Tag): Tag is a difficulty (easy/normal/hard) or a demo
   scenario (win/lose/deadline).  A scenario pins the seed as well, which is
   what makes the runs in the transcript reproducible. */
reset_state(Tag) :-
    (   difficulty_setting(Tag, _, _, _, _)
    ->  default_seed(Seed),
        reset_state_(Tag, Seed, Tag)
    ;   scenario_setting(Tag, Seed, Diff, _)
    ->  reset_state_(Diff, Seed, Tag)
    ;   default_seed(Seed),
        reset_state_(normal, Seed, normal)
    ).

/* A plain start. uses the same fixed world as demo(win), so the route in the
   report and in transcript.txt is reproducible without typing a scenario. */
default_seed(Seed) :-
    (   scenario_setting(win, S, _, _)
    ->  Seed = S
    ;   Seed = 20261206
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
    retractall(build_warned),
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
    retractall(temper(_, _)),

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
    assertz(planner_stat(seconds, 0.0)),
    draw_tempers.

/* Each car gets its own temperament for the game.  It decides which goal the
   car asks the planner for first and how willing it is to sit still. */
draw_tempers :-
    temper_kinds(Kinds),
    random_member(T1, Kinds),
    random_member(T2, Kinds),
    assertz(temper(w1, T1)),
    assertz(temper(s1, T2)).

temper_kinds([bold, patient, methodical]).


/* ------------------------------------------------------------------
   4.  Small utilities
   ------------------------------------------------------------------ */
note(Format, Args) :-
    format(string(S), Format, Args),
    format("  ~w~n", [S]),
    assertz(log(S)).

narrate(Text) :-
    note('~w', [Text]).

blank_line :- writeln('').


/* ------------------------------------------------------------------
   5.  The main loop
   ------------------------------------------------------------------ */
start :-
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
    dump_baseline_problem(false),
    game_loop.
start(Tag) :-
    format("  start(~w): no such difficulty or scenario.~n", [Tag]),
    writeln('  Try: start.   start(easy).   start(normal).   start(hard).'),
    writeln('       start(win).   start(lose).   start(deadline).   start(recover).').

opening_note :-
    planner_probe,
    difficulty(D),
    scenario(S),
    strike_limit(N),
    (   scenario_setting(S, _, _, Blurb)
    ->  format("  Mode: ~w, scenario ~w (~w).  Setbacks allowed: ~w.~n",
               [D, S, Blurb, N])
    ;   format("  Mode: ~w.  Setbacks allowed: ~w.~n", [D, N])
    ),
    planner_line.

banner :-
    blank_line,
    rule_line,
    hi([bold, cyan], '~s~n', ['                     T H E   L A S T   L O O P                 ']),
    rule_line,
    writeln(' 23:47.  Last train gone.  Substation l5 is dark, and the only  '),
    writeln(' spare ceramic fuse on the loop is on the night-market platform '),
    writeln(' at l4.  You are the night inspector: fetch the fuse, carry it  '),
    writeln(' to the substation and restore the power before the loop closes '),
    writeln(' for good.  Two autonomous cars are still running: the Warden   '),
    writeln(' welds tracks shut and seizes vehicles; the Scavenger wants the '),
    writeln(' fuse for itself.  Neither of them is on your side.             '),
    rule_line,
    blank_line.

instructions :-
    blank_line,
    writeln('COMMANDS (a free command does not use up a turn)'),
    writeln('  drive(S).      drive one track to station S  [turn, 2 power]'),
    writeln('  take(Item).    pick an item up from this platform [turn, 1]'),
    writeln('  drop(Item).    put an item down here          [turn, 1]'),
    writeln('  use(battery).  burn a spare battery for +4 power [turn, 0]'),
    writeln('  clear(A,B).    cut a weld off track A -> B   [turn, 2 power]'),
    writeln('  challenge.     take the fuse back off a car   [turn, 2 power]'),
    writeln('  restore.       reconnect the substation (win)  [turn, 1]'),
    writeln('  wait.          let one turn pass               [turn, 0]'),
    writeln('  look.          describe this platform          [free]'),
    writeln('  map.           draw the loop                   [free]'),
    writeln('  status.        turn / power / load / cameras   [free]'),
    writeln('  inventory.     what you carry, and its weight  [free]'),
    writeln('  history.       replay the event log            [free]'),
    writeln('  seed(N).       fix the dice for a demo         [free]'),
    writeln('  easy. / normal. / hard.  restart on that setting [free]'),
    writeln('  demo(win).     restart the winning demo        [free]'),
    writeln('  demo(lose).    restart the losing demo         [free]'),
    writeln('  demo(deadline). restart the sit-still demo    [free]'),
    writeln('  demo(recover). restore power despite a seizure [free]'),
    writeln('  quit.          abandon the shift               [free]'),
    writeln('  colour(on).    force colour on, colour(off). turns it off'),
    writeln('A seizure is survivable: you are towed to l1, the fuse is left on'),
    writeln('the platform and four units of power are gone.  Lose the last'),
    writeln('setback, or let the fuse leave the loop, and the run is over.'),
    writeln('Stations: l1 Central Junction, l2 Old Foundry, l3 Rolling Stock'),
    writeln('Depot, l4 Night Market, l5 Substation.  Tracks are one-way.'),
    blank_line.

game_loop :-
    catch(game_loop_, quit_request, true).

game_loop_ :-
    (   game_over(_)
    ->  true
    ;   format("~n> "), flush_output,
        read_command(Cmd),
        (   Cmd == end_of_file
        ->  blank_line, writeln('Shift abandoned.'), blank_line
        ;   dispatch(Cmd),
            game_loop_
        )
    ).

read_command(Cmd) :-
    (   catch(read(Term), Err, (print_message(warning, Err), fail))
    ->  ( Term == end_of_file -> Cmd = end_of_file ; Cmd = Term )
    ;   Cmd = invalid
    ).

dispatch(Cmd) :-
    catch(dispatch_(Cmd), Err,
          ( Err == quit_request
          ->  throw(quit_request)
          ;   print_message(error, Err),
              writeln('  The turn was not taken.')
          )).

dispatch_(help)       :- !, instructions.
dispatch_(commands)   :- !, instructions.
dispatch_(map)        :- !, map.
dispatch_(look)       :- !, look.
dispatch_(status)     :- !, status.
dispatch_(inventory)  :- !, show_inventory.
dispatch_(history)    :- !, history.
dispatch_(quit)       :- !, quit_game, throw(quit_request).
dispatch_(halt)       :- !, quit_game.
dispatch_(seed(N))    :- !,
    ( integer(N) -> set_random(seed(N)), writeln('  Dice fixed.')
    ; writeln('  seed(N): N must be an integer.') ).
dispatch_(colour)     :- !, colour_report.
dispatch_(color)      :- !, colour_report.
dispatch_(colour(V))  :- !, set_colour_to(V).
dispatch_(color(V))   :- !, set_colour_to(V).
dispatch_(easy)       :- !, restart_into(easy).
dispatch_(normal)     :- !, restart_into(normal).
dispatch_(hard)       :- !, restart_into(hard).
dispatch_(start(Tag)) :- !,
    (   difficulty_setting(Tag, _, _, _, _)
    ->  restart_into(Tag)
    ;   scenario_setting(Tag, _, _, _)
    ->  restart_into(Tag)
    ;   format("  start(~w): no such difficulty or scenario.~n", [Tag])
    ).
dispatch_(demo(S))    :- !,
    (   scenario_setting(S, _, _, _)
    ->  restart_into(S)
    ;   writeln('  demo(win), demo(lose), demo(deadline) or demo(recover).')
    ).
dispatch_(web)        :- !, start_web_ui(8080).
dispatch_(serve)      :- !, start_web_ui(8080).
dispatch_(web(Port))  :- !, start_web_ui(Port).
dispatch_(drive(S))   :- !, turn_action(drive(S)).
dispatch_(go(S))      :- !, turn_action(drive(S)).
dispatch_(S)          :- station(S), !, turn_action(drive(S)).
dispatch_(take(I))    :- !, turn_action(take(I)).
dispatch_(drop(I))    :- !, turn_action(drop(I)).
dispatch_(restore)    :- !, turn_action(restore).
dispatch_(wait)       :- !, turn_action(wait).
dispatch_(use(I))     :- !, turn_action(use(I)).
dispatch_(clear(A,B)) :- !, turn_action(clear(A,B)).
dispatch_(challenge)  :- !, turn_action(challenge).
dispatch_(invalid)    :- !,
    writeln('  I could not read that.  Try: help.').
dispatch_(Cmd) :-
    format("  Unknown command: ~w~n", [Cmd]),
    writeln('  Try: help.').

/* restart_into/1 is start(Tag)/1 without the banner: the same reset, the same
   opening note and - crucially - the same goal term, because building the goal
   draws a random link for a patrolling Warden (free_link/2).  Leave that call
   out and the in-game start(Tag) and the command-line start(Tag) produce two
   different games from the same seed. */
restart_into(Tag) :-
    reset_state(Tag),
    blank_line,
    opening_note,
    dump_baseline_problem(false),
    map,
    look,
    status_edge.

quit_game :-
    blank_line,
    writeln('You leave the loop to the two machines.  Somewhere behind you'),
    writeln('the Warden welds another track shut.'),
    blank_line.

/* ------------------------------------------------------------------
   6.  Player actions.  do_action/1 succeeds only when the action was
       really performed (and therefore deserves a turn).
   ------------------------------------------------------------------ */
turn_action(Act) :-
    (   game_over(_)
    ->  writeln('  The loop has already closed for you.  Type start. to try again.')
    ;   (   catch(do_action(Act), Err,
                ( print_message(error, Err), fail ))
        ->  (   game_over(_)
            ->  finish_game
            ;   advance_turn
            )
        ;   true
        )
    ).

do_action(drive(To)) :-
    !,
    here(From),
    (   \+ station(To)
    ->  format("  There is no station ~w on this loop.~n", [To]), fail
    ;   To == From
    ->  writeln('  You are already there.'), fail
    ;   \+ track(From, To)
    ->  format("  No track runs from ~w to ~w; the loop is one-way.~n", [From, To]), fail
    ;   sealed(From, To, _)
    ->  format("  The track ~w -> ~w is welded shut.  You must wait it out.~n", [From, To]), fail
    ;   energy(E), E < 2
    ->  writeln('  Not enough power left in the traction battery to move.'), fail
    ;   retract(here(From)),
        assertz(here(To)),
        spend(2),
        station_name(To, Name),
        note('You drive ~w -> ~w (~w).', [From, To, Name]),
        arrival(To)
    ).

do_action(take(Item)) :-
    !,
    here(Here),
    (   \+ item(Item, _, _)
    ->  format("  There is no such item (~w).~n", [Item]), fail
    ;   \+ at(Item, Here)
    ->  format("  There is no ~w here.  Perhaps it was already taken.~n", [Item]), fail
    ;   energy(E), E < 1
    ->  writeln('  Not enough power to work the loading arm.'), fail
    ;   item(Item, Weight, Name),
        inventory(Inv),
        inventory_weight(Inv, W0),
        W is W0 + Weight,
        capacity(Cap),
        (   W > Cap
        ->  format("  The ~w weighs ~w kg; you already carry ~w kg and can take ~w.~n",
                   [Name, Weight, W0, Cap]),
            writeln('  Drop something first.'),
            fail
        ;   retract(inventory(Inv)),
            append(Inv, [Item], Inv1),
            assertz(inventory(Inv1)),
            retract(at(Item, Here)),
            spend(1),
            format("  Taken: ~w (~w kg).  Load ~w/~w kg.~n",
                   [Name, Weight, W, Cap]),
            (   Item == fuse
            ->  note('The fuse is live.  The Warden has seen it.', [])
            ;   true
            )
        )
    ).

do_action(drop(Item)) :-
    !,
    inventory(Inv),
    (   \+ memberchk(Item, Inv)
    ->  format("  You are not carrying a ~w.~n", [Item]), fail
    ;   energy(E), E < 1
    ->  writeln('  Not enough power to work the loading arm.'), fail
    ;   item(Item, Weight, Name),
        here(Here),
        select(Item, Inv, Inv1),
        retract(inventory(Inv)),
        assertz(inventory(Inv1)),
        assertz(at(Item, Here)),
        spend(1),
        inventory_weight(Inv1, W),
        capacity(Cap),
        format("  Dropped: ~w (~w kg).  Load ~w/~w kg.~n", [Name, Weight, W, Cap])
    ).

/* The wrench can also burn a weld off a track: one turn, two units of
   power.  This is the counter-play that keeps the Warden from being able to
   shut the fuse run down for good. */
do_action(clear(From, To)) :-
    !,
    here(Here),
    (   Here \== From
    ->  format("  You are at ~w, not at ~w.~n", [Here, From]), fail
    ;   \+ sealed(From, To, _)
    ->  format("  The track ~w -> ~w is not welded.~n", [From, To]), fail
    ;   \+ ( inventory(I0), memberchk(wrench, I0) )
    ->  writeln('  You need the insulated wrench to cut a weld.'), fail
    ;   energy(E), E < 2
    ->  writeln('  Not enough power to run the cutter.'), fail
    ;   retract(sealed(From, To, _)),
        spend(2),
        note('You cut the weld off ~w -> ~w with the insulated wrench.', [From, To])
    ).

do_action(restore) :-
    !,
    (   restore_problem(Why)
    ->  narrate(Why), fail
    ;   spend(1),
        here(Here),
        narrate('you seat the ceramic fuse, brace the wrench and throw the breaker'),
        narrate('the neon above the loop stutters, catches, and burns white'),
        assertz(restored(Here)),
        assertz(game_over(won)),
        true
    ).

do_action(use(Item)) :-
    !,
    inventory(Inv),
    (   Item \== battery
    ->  writeln('  Nothing happens.'), fail
    ;   \+ memberchk(battery, Inv)
    ->  writeln('  You have no spare battery.'), fail
    ;   select(battery, Inv, Inv1),
        retract(inventory(Inv)),
        assertz(inventory(Inv1)),
        retract(energy(E)),
        power_cap(Cap),
        E1 is min(Cap, E + 4),
        assertz(energy(E1)),
        note('You plug in the spare battery: power ~w -> ~w.', [E, E1])
    ).

/* If the Scavenger does get its hands on the fuse, the inspector can still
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
        (   findall(T, ( track(H, T), \+ sealed(H, T, _) ), Ts),
            Ts \== []
        ->  random_member(T1, Ts),
            retract(av_at(V, H)),
            assertz(av_at(V, T1)),
            note('~w scuttles away to ~w.', [Name, T1])
        ;   true
        )
    ).

do_action(wait) :-
    !,
    note('You wait, listening to the rails cool.', []).

spend(Cost) :-
    retract(energy(E)),
    E1 is E - Cost,
    assertz(energy(E1)).

inventory_weight(Inv, W) :-
    findall(Wi, (member(I, Inv), item(I, Wi, _)), Ws),
    sum_list(Ws, W).

restore_problem(Why) :- here(H), H \== l5, !, Why = 'The substation is at l5.  This is not it.'.
restore_problem(Why) :-
    \+ ( inventory(I), memberchk(fuse, I) ),
    !,
    Why = 'You cannot restore power without the ceramic fuse.'.
restore_problem(Why) :-
    \+ ( inventory(I), memberchk(wrench, I) ),
    !,
    Why = 'The fuse terminals are rusted solid; you need the insulated wrench.'.
restore_problem(Why) :- energy(E), E < 1, !, Why = 'Not enough power to work the breaker.'.

/* ------------------------------------------------------------------
   7.  Turn machinery
   ------------------------------------------------------------------ */
advance_turn :-
    retract(turns(T0)),
    T1 is T0 + 1,
    assertz(turns(T1)),
    expire_seals,
    update_modes,
    reset_budget,
    (   turn_limit(TL), T1 > TL
    ->  assertz(game_over(deadline))
    ;   true
    ),
    (   game_over(_)
    ->  finish_game
    ;   adversary_phase,
        random_event,
        (   game_over(_)
        ->  finish_game
        ;   status_line
        )
    ).

reset_budget :- retractall(turn_budget(_)), assertz(turn_budget(2)).

expire_seals :-
    turns(T),
    findall(A-B, (sealed(A, B, Exp), Exp =< T), Gone),
    forall(member(A-B, Gone),
           ( retract(sealed(A, B, _)),
             note('The weld on ~w -> ~w cools and the track is clear again.', [A, B])
           )).

player_has_fuse :-
    inventory(Inv), memberchk(fuse, Inv).

/* mode state machine (this is what makes the adversary plan evolve) */
update_modes :-
    (   player_has_fuse
    ->  W = hunt,  S = raid
    ;   av_holds(s1, fuse)
    ->  W = intercept, S = escape
    ;   W = patrol, S = forage
    ),
    switch_mode(w1, W),
    switch_mode(s1, S).

switch_mode(Av, Mode) :-
    av_mode(Av, Old),
    (   Old == Mode
    ->  true
    ;   retract(av_mode(Av, Old)),
        assertz(av_mode(Av, Mode)),
        av_name(Av, Name),
        note('~w switches plan: ~w -> ~w.', [Name, Old, Mode])
    ).

/* ------------------------------------------------------------------
   8.  Random events (uncertainty)
   ------------------------------------------------------------------ */
random_event :-
    P is random_float,
    (   P < 0.12
    ->  signal_fault
    ;   P < 0.24
    ->  debris
    ;   P < 0.32
    ->  battery_cache
    ;   true
    ).

signal_fault :-
    findall(A-B, (track(A, B), \+ sealed(A, B, _)), Links),
    (   Links == []
    ->  true
    ;   random_member(A-B, Links),
        turns(T),
        Exp is T + 3,
        assertz(sealed(A, B, Exp)),
        note('Signal fault: a maintenance weld closes ~w -> ~w for a while.', [A, B])
    ).

debris :-
    energy(E),
    E > 1,
    retract(energy(E)),
    E1 is E - 1,
    assertz(energy(E1)),
    note('Track debris: the car loses 1 power (now ~w).', [E1]).

battery_cache :-
    (   flag(battery_cache)
    ->  true
    ;   assertz(flag(battery_cache)),
        retract(energy(E)),
        power_cap(Cap),
        E1 is min(Cap, E + 2),
        assertz(energy(E1)),
        note('A forgotten battery pack on the rail: +2 power (now ~w).', [E1])
    ).

/* ------------------------------------------------------------------
   9.  The planner bridge
   ------------------------------------------------------------------ */
game_dir(Dir) :-
    (   game_dir_fact(Dir0)
    ->  Dir = Dir0
    ;   Dir = '.'
    ).

/* LASTLOOP_BUILD moves every runtime artefact (generated problems, the planner
   log) out of the source tree, so the game can run from a read-only checkout. */
build_dir(Dir) :-
    build_candidate(Preferred),
    (   writable_directory(Preferred)
    ->  Dir = Preferred
    ;   game_dir(G),
        directory_file_path(G, build, Dir),
        catch(make_directory_path(Dir), _, true),
        (   build_warned
        ->  true
        ;   assertz(build_warned),
            note('Cannot write run-time files to ~w; using ~w instead.~n',
                 [Preferred, Dir])
        )
    ).

build_candidate(Dir) :-
    (   getenv('LASTLOOP_BUILD', Override),
        Override \== ''
    ->  Dir = Override
    ;   game_dir(G),
        directory_file_path(G, build, Dir)
    ).

:- dynamic build_warned/0.
:- dynamic temper/2.

writable_directory(Dir) :-
    catch(make_directory_path(Dir), _, fail),
    exists_directory(Dir),
    directory_file_path(Dir, '.lastloop-write-test', Probe),
    catch(( open(Probe, write, S), close(S), delete_file(Probe) ), _, fail).

domain_file(File) :-
    game_dir(G),
    directory_file_path(G, 'adversary_domain.pddl', File).

problem_counter(N) :-
    planner_stat(calls, N).

next_problem_file(File) :-
    build_dir(Dir),
    planner_stat(calls, N),
    N1 is N + 1,
    retract(planner_stat(calls, N)),
    assertz(planner_stat(calls, N1)),
    format(atom(Name), 'problem_~w.pddl', [N1]),
    directory_file_path(Dir, Name, File).

ensure_problem_dirs :- build_dir(_).

/* --- writing a problem from the live world state ------------------ */
write_problem(Goal, Path) :-
    !,
    ensure_problem_dirs,
    open(Path, write, S),
    turns(Turn),
    format(S, ";; The Last Loop -- problem generated at turn ~w~n", [Turn]),
    format(S, "(define (problem lastloop-live)~n", []),
    format(S, "  (:domain lastloop)~n", []),
    format(S, "  (:objects~n     l1 l2 l3 l4 l5 - station~n     w1 - warden~n     s1 - scavenger~n     p1 - mv)~n", []),
    format(S, "  (:init~n", []),
    forall(track(A, B), format(S, "     (link ~w ~w)~n", [A, B])),
    forall(( track(A, B), \+ sealed(A, B, _) ), format(S, "     (clear ~w ~w)~n", [A, B])),
    forall(( track(A, B), sealed(A, B, _) ), format(S, "     (sealed ~w ~w)~n", [A, B])),
    here(H),
    format(S, "     (at p1 ~w)~n", [H]),
    forall(av_at(V, St), format(S, "     (at ~w ~w)~n", [V, St])),
    forall(exit_station(X), format(S, "     (exit ~w)~n", [X])),
    fuse_facts(S),
    format(S, "  )~n", []),
    format(S, "  (:goal ", []), pddl_write(S, Goal), format(S, ")~n", []),
    writeln(S, ")"),
    close(S).

fuse_facts(S) :-
    (   at(fuse, Where)
    ->  format(S, "     (fuse-at ~w)~n", [Where])
    ;   true
    ),
    (   inventory(Inv), memberchk(fuse, Inv)
    ->  format(S, "     (has-fuse p1)~n", [])
    ;   true
    ),
    (   av_holds(Av, fuse)
    ->  format(S, "     (has-fuse ~w)~n", [Av])
    ;   true
    ).

/* print a Prolog term as an s-expression on stream S */
pddl_write(S, T) :-
    (   compound(T)
    ->  T =.. [F | Args],
        format(S, "(~w", [F]),
        forall(member(Arg, Args), ( format(S, " ", []), pddl_write(S, Arg) )),
        format(S, ")", [])
    ;   format(S, "~w", [T])
    ).

/* --- planning goals, derived from the current modes --------------- */
goal_term(Goal) :-
    av_mode(w1, WMode),
    av_mode(s1, SMode),
    w1_goal(WMode, G1),
    s1_goal(SMode, G2),
    Goal = and(G1, G2).

w1_goal(patrol, sealed(A, B)) :-
    free_link(A, B).
w1_goal(hunt, caught(p1)).
w1_goal(intercept, sealed(A, B)) :-
    player_next_link(A, B).

s1_goal(forage, at(s1, F)) :- fuse_station(F).
s1_goal(raid, 'has-fuse'(s1)).
s1_goal(escape, escaped(s1)).

free_link(A, B) :-
    findall(X-Y, (track(X, Y), \+ sealed(X, Y, _)), Links),
    Links \== [],
    random_member(A-B, Links).

fuse_station(F) :-
    (   at(fuse, F0) -> F = F0
    ;   av_holds(s1, fuse) -> F = l5
    ;   F = l4
    ).

/* the first track the player would take towards the substation */
player_next_link(A, B) :-
    here(H),
    (   bfs(H, l5, [H, B0 | _]) -> A = H, B = B0
    ;   track(H, B1) -> A = H, B = B1
    ;   A = H, B = l5
    ).

/* --- running the planner ------------------------------------------ */
planner_specs(Specs) :-
    findall(Spec, spec_candidate(Spec), Specs0),
    list_to_set(Specs0, Specs).

/* Interpreter discovery.  absolute_file_name/3 does not walk the Windows PATH
   for executables and process_create/3 refuses a bare name there, so the PATH
   is walked here and the planner is always handed a full path.  Without this
   the game reports "cannot solve" for every goal on a machine where python
   exists but is not on the Prolog search path. */
path_executable(Names, Exe) :-
    (   getenv('PATH', Paths) -> true ; Paths = '' ),
    atomic_list_concat(Dirs, ';', Paths),
    member(Dir, Dirs),
    Dir \== '',
    member(Name, Names),
    directory_file_path(Dir, Name, Candidate),
    exists_file(Candidate),
    catch(absolute_file_name(Candidate, Exe, []), _, fail),
    !.

/* an explicit setting is used as-is when it is a path, and looked up on PATH
   when it is a bare command name */
resolve_executable(Given, Exe) :-
    (   sub_atom(Given, _, _, _, '/')
    ;   sub_atom(Given, _, _, _, '\\')
    ),
    !,
    (   exists_file(Given) -> Exe = Given ; fail ).
resolve_executable(Given, Exe) :-
    path_executable([Given], Exe).

spec_candidate(python(Py)) :-
    getenv('LASTLOOP_PYTHON', Given), Given \== '',
    resolve_executable(Given, Py).
spec_candidate(python(Py)) :-
    getenv('PYTHON', Given), Given \== '',
    resolve_executable(Given, Py).
spec_candidate(python(Py)) :-
    path_executable(['python.exe', 'python3.exe', 'python'], Py).
spec_candidate(exe(Exe)) :-
    path_executable(['pyperplan.exe', 'pyperplan'], Exe).
spec_candidate(python('python')).
spec_candidate(python('py')).

/* the pyperplan package may live in <game>/vendor or in <game>/../vendor */
% the pyperplan package may live in vendor/ next to the game directory,
% in the game directory itself, or a couple of levels further up; the
% environment variable LASTLOOP_VENDOR always wins.
planner_env(Env) :-
    game_dir(G),
    (   getenv('LASTLOOP_VENDOR', Given)
    ->  Dirs = [Given]
    ;   vendor_dirs(G, 4, Dirs)
    ),
    include(exists_directory, Dirs, Found),
    % PYTHONHASHSEED=0 makes pyperplan pick the same plan for the same
    % problem in every process; without it the search order varies with the
    % hash randomisation and two identical worlds can produce two plans.
    Base = ['PYTHONHASHSEED' = '0'],
    (   Found == []
    ->  Env = Base
    ;   atomic_list_concat(Found, ';', Path),
        Env = ['PYTHONPATH' = Path | Base]
    ).

vendor_dirs(_, 0, []) :- !.
vendor_dirs(Dir, N, [V | Rest]) :-
    directory_file_path(Dir, vendor, V),
    N1 is N - 1,
    (   file_directory_name(Dir, Up), Up \== Dir
    ->  vendor_dirs(Up, N1, Rest)
    ;   Rest = []
    ).

solve(Problem, Actions) :-
    domain_file(Domain),
    (   planner_backend(Backend)
    ->  call_planner(Backend, Domain, Problem, Actions)
    ;   planner_specs(Specs),
        solve_try(Specs, Domain, Problem, Actions)
    ).

solve_try([], _, _, _) :- fail.
solve_try([Spec | Rest], Domain, Problem, Actions) :-
    (   call_planner(Spec, Domain, Problem, Actions)
    ->  assertz(planner_backend(Spec)),
        format("  [planner] ~w~n", [Spec])
    ;   solve_try(Rest, Domain, Problem, Actions)
    ).

/* --- is there a working planner on this machine? -------------------
   Probed once, at the start of a run, so the player is told up front
   whether the cars are actually planned or merely improvising.  The
   probe is one cheap interpreter call, not a planning run. */
:- dynamic planner_probed/0.
:- dynamic planner_tried/1.

planner_probe :-
    (   planner_probed
    ->  true
    ;   assertz(planner_probed),
        (   planner_backend(_)
        ->  true
        ;   planner_specs(Specs),
            probe_specs(Specs)
        )
    ).

probe_specs([]).
probe_specs([Spec | Rest]) :-
    assertz(planner_tried(Spec)),
    (   probe_backend(Spec)
    ->  assertz(planner_backend(Spec))
    ;   probe_specs(Rest)
    ).

probe_backend(python(Py)) :-
    catch(( process_create(Py, ['-c', 'import pyperplan'],
                           [ stdout(null), stderr(null), process(P) ]),
            process_wait(P, exit(Status)) ),
          _, fail),
    Status =:= 0.
probe_backend(exe(Exe)) :-
    catch(( process_create(Exe, [],
                           [ stdout(null), stderr(null), process(P) ]),
            process_wait(P, exit(_)) ),
          _, fail).

planner_line :-
    planner_probe,
    (   planner_backend(B)
    ->  format("  Planner: ~w.~n", [B])
    ;   writeln('  Planner: none found - the cars will improvise.'),
        findall(L, ( planner_tried(T), spec_label(T, L) ), Tried),
        (   Tried == []
        ->  true
        ;   atomic_list_concat(Tried, ', ', Shown),
            format("           Tried: ~w.~n", [Shown])
        ),
        writeln('           Set LASTLOOP_PYTHON to a Python that can import pyperplan'),
        writeln('           (docs/USAGE.md section 2.4), or install the pyperplan package.')
    ).

spec_label(python(P), P) :- !.
spec_label(exe(E), E).

call_planner(Spec, Domain, Problem, Actions) :-
    catch(call_with_time_limit(25, run_backend(Spec, Domain, Problem, Actions)),
          Err,
          ( planner_log(Spec, Err), fail )).

/* candidate failures are not shown to the player, they go to build/planner.log */
planner_log(Spec, Err) :-
    catch(( build_dir(B),
            directory_file_path(B, 'planner.log', Log),
            setup_call_cleanup(open(Log, append, S),
                               format(S, "~w: ~w~n", [Spec, Err]),
                               close(S)) ),
          _, true).

run_backend(python(Py), Domain, Problem, Actions) :-
    planner_env(Env),
    delete_soln(Problem),
    spec_options(Env, EnvOpts),
    process_create(Py, ['-m', 'pyperplan', Domain, Problem],
                   [ stdout(null), stderr(null), process(PID) | EnvOpts ]),
    process_wait(PID, exit(Status)),
    (   Status =:= 0 -> read_soln(Problem, Actions) ; fail ).

run_backend(exe(Exe), Domain, Problem, Actions) :-
    planner_env(Env),
    delete_soln(Problem),
    spec_options(Env, EnvOpts),
    process_create(Exe, [Domain, Problem],
                   [ stdout(null), stderr(null), process(PID) | EnvOpts ]),
    process_wait(PID, exit(Status)),
    (   Status =:= 0 -> read_soln(Problem, Actions) ; fail ).

spec_options([], []).
spec_options(Env, [environment(Env)]).

delete_soln(Problem) :-
    atom_concat(Problem, '.soln', Soln),
    (   exists_file(Soln) -> catch(delete_file(Soln), _, true) ; true ).

read_soln(Problem, Actions) :-
    atom_concat(Problem, '.soln', Soln),
    exists_file(Soln),
    read_file_to_string(Soln, Str, []),
    split_string(Str, "\n", " \t\r", Lines),
    exclude(==(""), Lines, Lines1),
    findall(A,
            ( member(Line, Lines1),
              sexp_term(Line, T),
              normalize_action(T, A),
              A \== skip
            ),
            Actions0),
    Actions = Actions0.

/* --- a tiny s-expression reader for the planner's solution file ----- */
sexp_term(String, Term) :-
    sexp_tokens(String, Tokens),
    sexp_parse(Tokens, Term, []).

sexp_tokens(String, Tokens) :-
    string_codes(String, Codes),
    scan_tokens(Codes, Tokens).

scan_tokens([], []) :- !.
scan_tokens([C | Cs], Tokens) :-
    (   C =:= 40 -> Tokens = ['(' | T], scan_tokens(Cs, T)          % (
    ;   C =:= 41 -> Tokens = [')' | T], scan_tokens(Cs, T)          % )
    ;   C =:= 32 -> scan_tokens(Cs, Tokens)                        % space
    ;   C =:= 9  -> scan_tokens(Cs, Tokens)
    ;   C =:= 10 -> scan_tokens(Cs, Tokens)
    ;   C =:= 13 -> scan_tokens(Cs, Tokens)
    ;   C =:= 59 -> skip_comment(Cs, Tokens)                       % ;
    ;   token_chars([C | Cs], Chars, Rest),
        atom_codes(Atom, Chars),
        Tokens = [Atom | T],
        scan_tokens(Rest, T)
    ).

skip_comment([], []) :- !.
skip_comment([10 | Cs], Tokens) :- !, scan_tokens(Cs, Tokens).
skip_comment([_ | Cs], Tokens) :- skip_comment(Cs, Tokens).

token_chars([], [], []) :- !.
token_chars([C | Cs], [C | Chars], Rest) :-
    C =\= 32, C =\= 9, C =\= 10, C =\= 13, C =\= 40, C =\= 41,
    !,
    token_chars(Cs, Chars, Rest).
token_chars(Rest, [], Rest).

sexp_parse(['(' , Name | Rest], Term, Tail) :-
    !,
    sexp_args(Rest, Args, Tail0),
    Tail0 = [')' | Tail],
    Term =.. [Name | Args].
sexp_parse([Atom | Tail], Atom, Tail).

sexp_args(List, [], List) :-
    List = [')' | _],
    !.
sexp_args(Tokens, [Arg | Args], Tail) :-
    sexp_parse(Tokens, Arg, Tail0),
    sexp_args(Tail0, Args, Tail).

normalize_action(T, A) :-
    (   compound(T)
    ->  T =.. [F | Args],
        normalize_name(F, NF),
        A =.. [NF | Args]
    ;   A = skip
    ).

normalize_name('cut-off', cut_off) :- !.
normalize_name(F, F).

/* --- plan management ---------------------------------------------- */
current_ctx(ctx(W, S, Holder, Seals, ModeW, ModeS)) :-
    av_at(w1, W),
    av_at(s1, S),
    fuse_holder(Holder),
    findall(A-B, sealed(A, B, _), S0),
    msort(S0, Seals),
    av_mode(w1, ModeW),
    av_mode(s1, ModeS).

fuse_holder(ground) :- at(fuse, _), !.
fuse_holder(p1) :- player_has_fuse, !.
fuse_holder(s1) :- av_holds(s1, fuse), !.
fuse_holder(gone).

set_plan(List, Source) :-
    retractall(plan(_)),
    assertz(plan(List)),
    retractall(plan_source(_)),
    assertz(plan_source(Source)),
    current_ctx(C),
    retractall(plan_ctx(_)),
    assertz(plan_ctx(C)).

/* a plan stays valid while its next step is still legal and the
   adversaries have not been forced into a new mode */
plan_valid :-
    plan_source(planner),
    plan(P),
    P \== [],
    plan_ctx(ctx(_, _, Holder0, _, ModeW0, ModeS0)),
    fuse_holder(Holder1),
    Holder0 == Holder1,
    av_mode(w1, ModeW1),
    ModeW0 == ModeW1,
    av_mode(s1, ModeS1),
    ModeS0 == ModeS1,
    legal_head(P).

legal_head([Act | _]) :- legal(Act).

first_steps_legal(P) :-
    findall(A, ( member(A, P), actor(A, V), once(first_for(V, P, A)) ), As),
    forall(member(A, As), legal(A)).

first_for(V, P, A) :-
    member(A, P),
    actor(A, V),
    !.

budget_left :-
    turn_budget(N),
    N > 0.

spend_budget :-
    retract(turn_budget(N)),
    N1 is N - 1,
    assertz(turn_budget(N1)),
    retract(replans(R)),
    R1 is R + 1,
    assertz(replans(R1)).

/* ask the planner for a fresh joint plan.  The joint goal is tried
   first; if the two adversaries cannot both satisfy their goal in the
   current world (for example because a welded track has cut the Warden
   off from the player) the goals are tried one at a time.  This is the
   backup-plan mechanism mentioned in the report. */
replan :-
    (   budget_left
    ->  spend_budget,
        update_modes,
        goal_candidates(Goals),
        (   try_goals(Goals, Outcome),
            Outcome \== none
        ->  (   Outcome == holds
            ->  idle_round,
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

/* The Warden's temper decides which goal it tries first when the joint plan is
   hard to get: a bold car asks the planner for the joint plan, a patient one is
   willing to let the Scavenger go first, a methodical one plans its own work
   before agreeing to cooperate. */
goal_candidates(Goals) :-
    av_mode(w1, WMode),
    av_mode(s1, SMode),
    w1_goal(WMode, G1),
    s1_goal(SMode, G2),
    (   G1 == G2
    ->  Goals = [G1]
    ;   temper(w1, T),
        temper_order(T, Goals0),
        order_goals(Goals0, G1, G2, Goals)
    ).

temper_order(bold, [joint, own, other]).
temper_order(patient, [joint, other, own]).
temper_order(methodical, [own, joint, other]).

order_goals(Order, G1, G2, Goals) :-
    order_pick(Order, G1, G2, Themes),
    list_to_set(Themes, Goals).

order_pick([], _, _, []).
order_pick([K | Ks], G1, G2, [G | Gs]) :-
    (   K == joint -> G = and(G1, G2)
    ;   K == own   -> G = G1
    ;   G = G2
    ),
    order_pick(Ks, G1, G2, Gs).

/* try_goals(+Goals, -Outcome).  Outcome is either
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

add_planning_time(Dt) :-
    planner_stat(seconds, S0),
    retract(planner_stat(seconds, S0)),
    S1 is S0 + Dt,
    assertz(planner_stat(seconds, S1)).

accept_plan(_Goal, Actions) :-
    set_plan(Actions, planner),
    (   Actions == []
    ->  true
    ;   av_name(w1, WN), av_name(s1, SN),
        note('The planner re-plans for ~w and ~w.', [WN, SN])
    ).

ensure_plan :-
    (   plan_valid
    ->  true
    ;   note('The joint plan is stale; the world no longer matches its assumptions.', []),
        (   replan
        ->  true
        ;   set_plan([], fallback)
        )
    ).

/* ------------------------------------------------------------------
   10.  Executing the joint plan, one step per adversary per turn
   ------------------------------------------------------------------ */
adversary_phase :-
    ensure_plan,
    (   plan_source(planner)
    ->  plan(P),
        (   P == []
        ->  idle_round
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

/* With nothing left to plan, a car with a temper does not stand still: it
   sweeps the loop.  The draw is part of the same seeded stream, so a fixed seed
   still replays bit-for-bit. */
idle_round :-
    game_over(_),
    !.
idle_round :-
    (   idle_sweep(w1)
    ->  true
    ;   idle_sweep(s1)
    ->  true
    ;   note('Both adversaries are exactly where their plan wants them; they wait.', [])
    ).

idle_sweep(V) :-
    random_float < 0.55,
    av_at(V, From),
    findall(To, ( track(From, To), \+ sealed(From, To, _), \+ av_at(_, To) ), Tos),
    Tos \== [],
    random_member(To, Tos),
    legal(cruise(V, From, To)),
    apply_action(cruise(V, From, To)).

set_plan_rest(stale) :- set_plan([], none).
set_plan_rest(Rest) :-
    retractall(plan(_)),
    assertz(plan(Rest)).

execute_round([], _, [], []) :- !.
execute_round([Act | Rest], Acted, ActedOut, RestOut) :-
    (   actor(Act, V),
        \+ memberchk(V, Acted)
    ->  (   legal(Act)
        ->  apply_action(Act),
            (   game_over(_)
            ->  ActedOut = [V | Acted],
                RestOut = Rest
            ;   execute_round(Rest, [V | Acted], ActedOut, RestOut)
            )
        ;   ActedOut = Acted,
            RestOut = stale
        )
    ;   execute_round(Rest, Acted, ActedOut, RestOut)
    ).

apply_action(cruise(V, From, To)) :-
    !,
    retract(av_at(V, From)),
    assertz(av_at(V, To)),
    av_name(V, Name),
    station_name(To, SName),
    note('~w drives ~w -> ~w (~w).', [Name, From, To, SName]).

apply_action(seize(V, p1, S)) :-
    !,
    av_name(V, Name),
    note('~w seals the doors and seizes your car at ~w.', [Name, S]),
    setback(S).


apply_action(cut_off(V, A, B)) :-
    !,
    turns(T),
    Exp is T + 3,
    assertz(sealed(A, B, Exp)),
    av_name(V, Name),
    note('~w welds the track ~w -> ~w shut (until turn ~w).', [Name, A, B, Exp]).

apply_action(pounce(V, p1, X)) :-
    !,
    inventory(Inv),
    select(fuse, Inv, Inv1),
    retract(inventory(Inv)),
    assertz(inventory(Inv1)),
    assertz(av_holds(V, fuse)),
    av_name(V, Name),
    note('~w pounces at ~w and rips the live fuse out of your car!', [Name, X]).

apply_action(extract(V, X)) :-
    !,
    av_name(V, Name),
    note('~w leaves the loop at ~w with the fuse.  The line is lost.', [Name, X]),
    (   game_over(_) -> true ; assertz(game_over(fuse_lost)) ).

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
         [N1, L, Left, E0, E1]),
    warden_moves_on(S).

setback(_) :-
    (   game_over(_) -> true ; assertz(game_over(caught)) ).

/* After a seizure the Warden does not camp on the platform it just cleared:
   it files the incident and rolls on, which is what gives the inspector a
   real chance to come back for the fuse instead of losing the same two
   strikes in two turns. */
warden_moves_on(S) :-
    av_at(w1, S),
    fuse_station(F),
    findall(S0, ( station(S0), S0 \== l1, S0 \== F ), Away),
    Away \== [],
    !,
    random_member(Dest, Away),
    retract(av_at(w1, S)),
    assertz(av_at(w1, Dest)),
    av_name(w1, WN),
    note('~w files the incident and rolls off towards ~w.', [WN, Dest]).
warden_moves_on(_).

/* --- legality: an independent re-implementation of the PDDL
       preconditions, used to validate every planned step ------------- */
legal(cruise(V, From, To)) :-
    av_kind(V, _),
    av_at(V, From),
    track(From, To),
    \+ sealed(From, To, _).
legal(cut_off(V, A, B)) :-
    av_kind(V, warden),
    av_at(V, A),
    track(A, B),
    \+ sealed(A, B, _).
legal(seize(V, p1, S)) :-
    av_kind(V, warden),
    av_at(V, S),
    here(S).
legal(pounce(V, p1, X)) :-
    av_kind(V, scavenger),
    av_at(V, X),
    here(X),
    player_has_fuse.
legal(extract(V, X)) :-
    av_kind(V, scavenger),
    av_at(V, X),
    exit_station(X),
    av_holds(V, fuse).

actor(cruise(V, _, _), V).
actor(cut_off(V, _, _), V).
actor(seize(V, _, _), V).
actor(pounce(V, _, _), V).
actor(extract(V, _), V).

/* --- reactive fallback, used when the planner is unavailable ------- */
fallback_round :-
    (   plan_source(fallback) -> true ; set_plan([], fallback) ),
    forall(member(V, [w1, s1]), fallback_av(V)).

fallback_av(w1) :-
    (   player_has_fuse
    ->  here(Target)
    ;   w1_patrol_target(Target)
    ),
    (   av_at(w1, Target)
    ->  ( player_has_fuse -> apply_action(seize(w1, p1, Target)) ; true )
    ;   step_towards(w1, Target, cruise)
    ).

fallback_av(s1) :-
    (   av_holds(s1, fuse)
    ->  ( av_at(s1, l5) -> apply_action(extract(s1, l5)) ; step_towards(s1, l5, cruise) )
    ;   player_has_fuse
    ->  here(T),
        (   av_at(s1, T) -> apply_action(pounce(s1, p1, T))
        ;   step_towards(s1, T, cruise)
        )
    ;   fuse_station(F),
        (   av_at(s1, F) -> true ; step_towards(s1, F, cruise) )
    ).

w1_patrol_target(T) :-
    findall(S, (station(S), \+ av_at(w1, S)), Ss),
    (   Ss == [] -> T = l1 ; random_member(T, Ss) ).

step_towards(V, Target, _) :-
    av_at(V, From),
    (   bfs(From, Target, [From, Next | _])
    ->  ( legal(cruise(V, From, Next)) ->
            apply_action(cruise(V, From, Next))
        ;   true
        )
    ;   true
    ).

/* breadth-first search over open tracks */
bfs(Start, Goal, Path) :-
    bfs_queue([[Start]], Goal, RevPath),
    reverse(RevPath, Path).

bfs_queue([[Node | Trail] | _], Goal, Path) :-
    Node == Goal,
    !,
    Path = [Node | Trail].
bfs_queue([[Node | Trail] | Queue], Goal, Path) :-
    findall([Next, Node | Trail],
            ( track(Node, Next),
              \+ sealed(Node, Next, _),
              \+ memberchk(Next, [Node | Trail])
            ),
            Children),
    append(Queue, Children, Queue1),
    bfs_queue(Queue1, Goal, Path).

/* ------------------------------------------------------------------
   11.  Winning, losing, scoring
   ------------------------------------------------------------------ */
finish_game :-
    game_over(Reason),
    blank_line,
    dash_line,
    ending(Reason),
    dash_line,
    compute_score(Score),
    retractall(score(_)),
    assertz(score(Score)),
    turns(T),
    energy(E),
    replans(R),
    planner_stat(calls, Calls),
    planner_stat(seconds, Secs),
    turn_limit(TL),
    T2 is min(T, TL),
    format("  Turns used: ~w/~w   Power left: ~w   Replans: ~w~n",
           [T2, TL, E, R]),
    format("  Planner calls: ~w (~2f s of planning)~n", [Calls, Secs]),
    (   game_over(won)
    ->  hi([bold, green], "  SCORE: ~w~n", [Score])
    ;   hi([bold, red], "  SCORE: ~w~n", [Score])
    ),
    blank_line,
    writeln('  Type start. to play again, or quit. to leave.'),
    blank_line.

ending(won) :-
    note('The fuse seats with a click.  The substation hums, and every', []),
    note('lamp on the loop comes back on at once.  The last loop is alive.', []),
    hi([bold, green], '  YOU WIN.  Power restored to the last loop.~n', []),
    writeln('  The Warden stops at the platform edge, out of arguments.'),
    writeln('  The Scavenger slips away between the rails, empty-handed.').

ending(caught) :-
    hi([bold, red], '  YOU LOSE.~n', []),
    writeln('  The Warden clamps onto your car, and the loop'),
    writeln('  goes dark with you still inside it.').

ending(fuse_lost) :-
    hi([bold, red], '  YOU LOSE.~n', []),
    writeln('  The Scavenger takes the fuse off the loop, and'),
    writeln('  the substation will stay cold until morning.').

ending(deadline) :-
    hi([bold, red], '  YOU LOSE.~n', []),
    writeln('  The clock passes midnight: the loop is closed,'),
    writeln('  the power is still down, and your car is towed at dawn.').

compute_score(S) :-
    (   game_over(won)
    ->  turns(T), energy(E), turn_limit(Limit), strikes(St),
        Bonus is max(0, Limit - T) * 3,
        S is 100 + E * 4 + Bonus - St * 5
    ;   game_over(fuse_lost) -> S = 25
    ;   game_over(caught)    -> S = 15
    ;   S = 5
    ).

/* ------------------------------------------------------------------
   11b.  Terminal colours
   ------------------------------------------------------------------ */

set_colour_flag :-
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
    (   \+ current_prolog_flag(windows, true)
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
    ->  format(string(S), Fmt, Args),
        (   sub_string(S, _, 1, 0, "\n")
        ->  sub_string(S, 0, _, 1, Body),
            esc_open(Style), format("~s", [Body]), esc_close, nl
        ;   esc_open(Style), format("~s", [S]), esc_close
        )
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

rule_line :-
    hi([cyan], '~s~n', ['===============================================================']).

dash_line :-
    hi([cyan], '~s~n', ['---------------------------------------------------------------']).

colour_report :-
    (   colour_on
    ->  writeln('  Colour is on.  colour(off). turns it off; LASTLOOP_COLOR=0 does the same.'),
        (   current_prolog_flag(windows, true),
            \+ getenv('LASTLOOP_VT', _)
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
set_colour_to(off) :- !, set_prolog_flag(color_term, false), colour_report.
set_colour_to(V)   :-
    format("  colour(~w): use colour(on). or colour(off).~n", [V]).

:- initialization(set_colour_flag, now).

/* ------------------------------------------------------------------
   12.  User interface: map, look, status
   ------------------------------------------------------------------ */

map :-
    blank_line,
    blank_canvas(15, 50, C0),
    findall(Cells-Ch, ( track(A, B), edge_cells(A, B, Cells, Ch) ), Edges),
    foldl(draw_cells, Edges, C0, C1),
    findall(node(R, C, S), ( station(S), pos(S, R, C) ), Nodes),
    foldl(draw_node, Nodes, C1, C2),
    print_canvas(C2),
    writeln('  [l1] Central Junction    [l2] Old Foundry    [l3] Depot'),
    writeln('  [l4] Night Market        [l5] Substation'),
    writeln('  Tracks run l1->l2->l3->l1 and l1->l4->l5->l1 (one way only).'),
    writeln('  @ you   W Warden   S Scavenger   xxx welded / closed track'),
    legend_line,
    blank_line.

label_chars(S, [0'[, C1, C2, 0']]) :-
    atom_codes(S, [C1, C2]).

edge_cells(A, B, Cells, Ch) :-
    pos(A, R1, C1),
    pos(B, R2, C2),
    line_cells(R1, C1, R2, C2, Cells),
    (   sealed(A, B, _) -> Ch = 0'x ; Ch = 0'. ).

line_cells(R1, C1, R2, C2, Cells) :-
    Steps is max(abs(R2 - R1), abs(C2 - C1)),
    (   Steps =:= 0
    ->  Cells = [R1-C1]
    ;   findall(R-C,
                ( between(0, Steps, I),
                  R is round(R1 + (R2 - R1) * I / Steps),
                  C is round(C1 + (C2 - C1) * I / Steps) ),
                Cells)
    ).

draw_cells(Cells-Char, Grid0, Grid) :-
    (   Char == 0'x
    ->  foldl(draw_one(0'x), Cells, Grid0, Grid)
    ;   direction_char(Cells, Ch),
        foldl(draw_one(Ch), Cells, Grid0, Grid)
    ).

direction_char([R0-C0, R1-C1 | _], Ch) :-
    !,
    DR is R1 - R0,
    DC is C1 - C0,
    (   abs(DR) * 2 < abs(DC) -> Ch = 0'-
    ;   abs(DR) > abs(DC) * 2 -> Ch = 0'|
    ;   DR * DC >= 0 -> Ch = 0'\\
    ;   Ch = 0'/
    ).
direction_char(_, 0'.).

draw_one(Ch, R-C, Grid0, Grid) :-
    set_cell(R, C, Ch, Grid0, Grid).

draw_node(node(R, C, S), Grid0, Grid) :-
    label_chars(S, Chars),
    place_label(R, Chars, C, Grid0, Grid1),
    markers(R, C, Grid1, Grid).

place_label(_, [], _, Grid, Grid).
place_label(R, [Ch | T], C0, Grid0, Grid) :-
    set_cell(R, C0, Ch, Grid0, Grid1),
    C1 is C0 + 1,
    place_label(R, T, C1, Grid1, Grid).

markers(R, C, Grid0, Grid) :-
    (   here(H), pos(H, R, C) -> M1 = 0'@ ; M1 = 0'  ),
    (   av_at(w1, S1), pos(S1, R, C) -> M2 = 0'W ; M2 = 0'  ),
    (   av_at(s1, S2), pos(S2, R, C) -> M3 = 0'S ; M3 = 0'  ),
    C1 is C + 5,
    C2 is C + 6,
    C3 is C + 7,
    set_cell(R, C1, M1, Grid0, G1),
    set_cell(R, C2, M2, G1, G2),
    set_cell(R, C3, M3, G2, Grid).

legend_line :-
    here(H),
    energy(E),
    format("  You are at ~w with ~w power.~n", [H, E]).

blank_canvas(Rows, Cols, Grid) :-
    length(Grid, Rows),
    maplist(blank_row(Cols), Grid).

blank_row(Cols, Row) :-
    length(Row, Cols),
    maplist(=(0' ), Row).

set_cell(R, C, Ch, Grid0, Grid) :-
    nth0(R, Grid0, Row0, Rest),
    (   nth0(C, Row0, _, _)
    ->  set_nth0(C, Row0, Ch, Row1),
        nth0(R, Grid, Row1, Rest)
    ;   Grid = Grid0
    ).

set_nth0(I, L0, X, L) :-
    length(Prefix, I),
    append(Prefix, [_ | Suffix], L0),
    append(Prefix, [X | Suffix], L).

print_canvas(Grid) :-
    (   colour_on
    ->  forall(member(Row, Grid), print_row(Row))
    ;   forall(member(Row, Grid),
               ( trim_row(Row, Row1),
                 format("  ~s~n", [Row1]) ))
    ).

print_row(Row) :-
    rtrim(Row, Row1),
    format('  '),
    forall(member(Ch, Row1), paint(Ch)),
    nl.

rtrim(Row, Row1) :-
    reverse(Row, Rev0),
    drop_spaces(Rev0, Rev1),
    reverse(Rev1, Row1).

paint(Ch) :-
    (   cell_style(Ch, Style)
    ->  esc_open(Style), put_char(Ch), esc_close
    ;   put_char(Ch)
    ).

cell_style(0'@, [bold, green]).
cell_style(0'W, [bold, red]).
cell_style(0'S, [bold, magenta]).
cell_style(0'x, [bold, yellow]).
cell_style(0'[, [cyan]).
cell_style(0'], [cyan]).
cell_style(Ch, [white]) :-
    code_type(Ch, alnum).
cell_style(Ch, [dim]) :-
    track_chars(Codes),
    memberchk(Ch, Codes).

track_chars(Codes) :-
    atom_codes('-|/\\', Codes).

trim_row(Row, Row1) :-
    reverse(Row, Rev),
    drop_spaces(Rev, Rev1),
    reverse(Rev1, Row1).

drop_spaces([0' | T], R) :- !, drop_spaces(T, R).
drop_spaces(L, L).

look :-
    here(H),
    station_name(H, Name),
    blank_line,
    hi([bold, white], "== ~w : ~w ==~n", [H, Name]),
    findall(To, ( track(H, To), \+ sealed(H, To, _) ), Open),
    findall(To2, ( track(H, To2), sealed(H, To2, _) ), Shut),
    (   Open == []
    ->  writeln('  Every track out of here is welded shut.')
    ;   format("  Open tracks: ~w~n", [Open])
    ),
    (   Shut == []
    ->  true
    ;   format("  Welded shut: ~w~n", [Shut])
    ),
    findall(I, at(I, H), Items),
    (   Items == []
    ->  writeln('  The platform is empty.')
    ;   format("  On the platform: ~w~n", [Items])
    ),
    findall(V, av_at(V, H), Cars),
    (   Cars == []
    ->  writeln('  No other car is here.')
    ;   forall(member(C, Cars),
               ( av_name(C, CN),
                 av_mode(C, CM),
                 format("  ~w is here, running ~w.~n", [CN, CM])
               ))
    ),
    inventory(Inv),
    inventory_weight(Inv, W),
    capacity(Cap),
    format("  You carry ~w (~w/~w kg).~n", [Inv, W, Cap]).

status :- status_line, status_plan, status_temper.

status_edge :-
    blank_line,
    turns(T),
    energy(E),
    inventory(Inv),
    inventory_weight(Inv, W),
    here(H),
    av_at(w1, W1),
    av_at(s1, S1),
    av_mode(w1, M1),
    av_mode(s1, M2),
    turn_limit(TL),
    power_cap(Cap),
    capacity(Load_Cap),
    strikes(St),
    strike_limit(SL),
    blank_line,
    status_style(Style),
    hi(Style, "[Turn ~w/~w | power ~w/~w | load ~w/~w kg | at ~w | Warden ~w@~w | Scavenger ~w@~w | setbacks ~w/~w]~n",
       [T, TL, E, Cap, W, Load_Cap, H, M1, W1, M2, S1, St, SL]).

status_style(Style) :-
    (   ( av_mode(w1, Mx), alert_mode(Mx)
        ; av_mode(s1, My), alert_mode(My) )
    ->  Style = [bold, red]
    ;   Style = [dim]
    ).

alert_mode(hunt).
alert_mode(raid).
alert_mode(intercept).
alert_mode(escape).

status_line :-
    (   game_over(R)
    ->  format("  [status] game over (~w)~n", [R])
    ;   status_edge
    ).

status_temper :-
    temper(w1, T1),
    temper(s1, T2),
    format("  Tempers: Warden ~w, Scavenger ~w.~n", [T1, T2]).

status_plan :-
    (   plan(P), plan_source(Src), P \== []
    ->  length(P, N),
        hi([dim], "  [plan] ~w step(s) from ~w: ~w~n", [N, Src, P])
    ;   ( game_over(_) -> true
        ; writeln('  [plan] the joint plan is used up; the adversaries will plan again')
        )
    ).

show_inventory :-
    inventory(Inv),
    inventory_weight(Inv, W),
    (   Inv == []
    ->  writeln('  Your car is empty.')
    ;   forall(member(I, Inv),
               ( item(I, Wi, Name),
                 format("  ~w  ~w kg  (~w)~n", [Name, Wi, I])
               ))
    ),
    capacity(Cap),
    format("  Total load ~w/~w kg.~n", [W, Cap]).

history :-
    (   log(L), L \== []
    ->  forall(member(Line, L), format("  ~w~n", [Line]))
    ;   writeln('  Nothing has happened yet.')
    ).

arrival(H) :-
    station_name(H, Name),
    findall(I, at(I, H), Items),
    (   Items == []
    ->  format("  ~w (~w).  Nothing on the platform.~n", [H, Name])
    ;   format("  ~w (~w).  On the platform: ~w~n", [H, Name, Items])
    ),
    findall(V, av_at(V, H), Cars),
    (   Cars == []
    ->  true
    ;   forall(member(C, Cars),
               ( av_name(C, CN),
                 format("  ~w is already here.~n", [CN])
               ))
    ).

/* ------------------------------------------------------------------
   13.  Baseline problem file (a deliverable of the coursework)
   ------------------------------------------------------------------ */
/* The baseline problem the brief asks for is the one a plain start. writes.
   start(Tag) still builds the goal term (the random draws must stay in the
   same order, or the fixed seeds would drift) but does not touch the file. */
dump_baseline_problem :- dump_baseline_problem(true).

dump_baseline_problem(Write) :-
    game_dir(G),
    directory_file_path(G, 'adversary_problem.pddl', File),
    catch((   goal_term(Goal),
              (   Write == true
              ->  write_baseline_problem(Goal, File),
                  writeln('  (baseline problem written to adversary_problem.pddl)')
              ;   true
              )
          ),
          Err,
          format("  (could not write the baseline problem: ~w)~n", [Err])).

write_baseline_problem(Goal, Path) :-
    open(Path, write, S),
    format(S, ";; The Last Loop -- baseline adversary problem, generated~n", []),
    format(S, ";; automatically from the initial world state by start/0.~n", []),
    format(S, "(define (problem lastloop-baseline)~n", []),
    format(S, "  (:domain lastloop)~n", []),
    format(S, "  (:objects~n     l1 l2 l3 l4 l5 - station~n     w1 - warden~n     s1 - scavenger~n     p1 - mv)~n", []),
    format(S, "  (:init~n", []),
    forall(track(A, B), format(S, "     (link ~w ~w)~n", [A, B])),
    forall(track(A, B), format(S, "     (clear ~w ~w)~n", [A, B])),
    here(H),
    format(S, "     (at p1 ~w)~n", [H]),
    forall(av_at(V, St), format(S, "     (at ~w ~w)~n", [V, St])),
    forall(exit_station(X), format(S, "     (exit ~w)~n", [X])),
    fuse_facts(S),
    format(S, "  )~n", []),
    format(S, "  (:goal ", []), pddl_write(S, Goal), format(S, ")~n", []),
    writeln(S, ")"),
    close(S).

/* ------------------------------------------------------------------
   Usage
   ------------------------------------------------------------------
   swipl lastloop.pl
   ?- start.
   ?- help.
   ?- map.
   ?- web.            (browser interface, needs webui.pl next to the game)
   ==================================================================== */

/* --- the optional browser interface --------------------------------- */
start_web_ui(Port) :-
    (   integer(Port), Port > 0
    ->  true
    ;   writeln('  web(Port): the port has to be a positive integer.'),
        fail
    ),
    clear_port_file,
    (   game_dir(G),
        directory_file_path(G, 'webui.pl', File),
        exists_file(File)
    ->  catch(use_module(File, [serve/1]), UnitError,
              ( format(user_error, '~n  webui.pl is there but did not load:~n  ~p~n', [UnitError]),
                fail
              ))
    ;   writeln('  webui.pl is not next to lastloop.pl, so there is no browser interface.'),
        fail
    ),
    (   serve_free_port(Port, Chosen)
    ->  note_port(Chosen),
        (   Chosen =:= Port
        ->  true
        ;   format('  Port ~w is busy, so the interface moved to ~w.~n', [Port, Chosen])
        )
    ;   writeln('  The browser interface could not start; the text game is unaffected.')
    ).

%!  web_serve(+Port) is det.
%
%   The launcher's entry point for the browser interface: start the server and
%   keep this process alive for it.  The server runs in its own threads, so the
%   main thread only has to stay out of the way until the window is closed.
web_serve(Port) :-
    (   here(_)
    ->  true
    ;   reset_state(normal)
    ),
    start_web_ui(Port),
    writeln('  This window is the server; close it or press Ctrl+C to stop.'),
    catch(thread_get_message(_), _, true).

%!  clear_port_file is det.
%
%   A stale port file would send the launcher's helper to a port we no longer own.
clear_port_file :-
    catch(( build_dir(Dir),
            directory_file_path(Dir, 'port.txt', File),
            (   exists_file(File)
            ->  delete_file(File)
            ;   true
            )
          ), _, true).

%!  note_port(+Port) is det.
%
%   Record the port the interface actually took.  The launcher's helper window
%   waits for this file instead of assuming the server got the port it asked for.
note_port(Port) :-
    catch(( build_dir(Dir),
            directory_file_path(Dir, 'port.txt', File),
            setup_call_cleanup(open(File, write, Stream, [encoding(utf8)]),
                               format(Stream, '~w~n', [Port]),
                               close(Stream))
          ), _, true).

%!  serve_free_port(+First, -Chosen) is semidet.
%
%   Try First, then the ten ports above it, so a demo does not fail because
%   something else on the machine already owns 8080.  A port is only accepted
%   once something listening on it answers with our own JSON: binding succeeds
%   even when another program holds the port (SO_REUSEADDR), and the browser
%   would then talk to that program instead of to the game.
serve_free_port(First, Chosen) :-
    between(0, 10, Offset),
    Chosen is First + Offset,
    port_free(Chosen),
    catch(webui:serve(Chosen), Error,
          ( format(user_error, '~n  port ~w: ~p~n', [Chosen, Error]),
            fail
          )).

%!  port_free(+Port) is semidet.
%
%   True when nothing accepts a connection there right now.
port_free(Port) :-
    (   catch(tcp_connect('127.0.0.1':Port, Stream, [timeout(0.3)]), _, fail)
    ->  catch(close(Stream), _, true),
        fail                    % somebody answers there: not ours to take
    ;   true                    % connection refused: the port is free
    ).