/*  pddl_domain.pl -- read adversary_domain.pddl from Prolog.

    The game keeps two descriptions of the same rules: the PDDL domain that the planner
    reads, and the legal/1 predicate that decides whether a suggested step may be applied.
    This module turns the domain file into Prolog data so a test can compare the two
    descriptions instead of trusting them to stay in step by hand.

    Representation: a parenthesised group is a Prolog list, so

        (:action cruise :parameters (?v - av ?from - station) ...)

    becomes

        [':action', cruise, [':parameters', '?v', -, av, '?from', -, station], ...]

    The reader is deliberately tiny and uses no external libraries.
*/

:- module(pddl_domain,
          [ domain_source/1,
            domain_terms/1,
            domain_actions/1,
            domain_action/3,
            domain_type_names/1,
            domain_atoms/1,
            has_type/2,
            precondition_holds/1,
            precondition_holds/2
          ]).

:- dynamic domain_cache/1.
:- dynamic domain_file_fact/1.

/* The domain lives next to the game, one level up from this directory. */
:- prolog_load_context(directory, Dir),
   atomic_list_concat([Dir, '..', 'adversary_domain.pddl'], '/', File),
   assertz(domain_file_fact(File)).

domain_source(File) :- domain_file_fact(File).

/* ------------------------------------------------------------------ */
/* 1. Lexer: comments first, then ( ) and words.                      */
/* ------------------------------------------------------------------ */

parse_domain(Terms) :-
    domain_source(File),
    setup_call_cleanup(open(File, read, S, [encoding(utf8)]),
                       read_string(S, _, Text),
                       close(S)),
    split_string(Text, "\n", "", Lines0),
    strip_comments(Lines0, Lines),
    atomic_list_concat(Lines, "\n", Clean),
    string_codes(Clean, Codes),
    lex_codes(Codes, Tokens),
    parse_forms(Tokens, Terms).

domain_terms(Terms) :-
    (   domain_cache(Terms)
    ->  true
    ;   once(parse_domain(Terms)),
        assertz(domain_cache(Terms))
    ).

/* ';' starts a comment that runs to the end of its line. */
strip_comments([], []).
strip_comments([Line|Lines], [Head|Rest]) :-
    split_string(Line, ";", "", Parts),
    (   Parts = [Head|_]
    ->  true
    ;   Head = ""
    ),
    strip_comments(Lines, Rest).

lex_codes([], []).
lex_codes([C|Cs], Tokens) :-
    (   C =:= 40                              % '('
    ->  Tokens = ['('|T],
        lex_codes(Cs, T)
    ;   C =:= 41                              % ')'
    ->  Tokens = [')'|T],
        lex_codes(Cs, T)
    ;   char_type(C, space)
    ->  lex_codes(Cs, Tokens)
    ;   take_word([C|Cs], Atom, Rest),
        Tokens = [Atom|T],
        lex_codes(Rest, T)
    ).

take_word(Codes0, Atom, Rest) :-
    take_word_(Codes0, Chars, Rest),
    atom_chars(Atom, Chars).

take_word_([C|Cs], [C|Chars], Rest) :-
    token_char(C), !,
    take_word_(Cs, Chars, Rest).
take_word_(Rest, [], Rest).

token_char(C) :- char_type(C, alnum).
token_char(63).                               % ?
token_char(95).                               % _
token_char(45).                               % -
token_char(58).                               % :

parse_forms([], []).
parse_forms(Tokens, [Form|Forms]) :-
    parse_form(Tokens, Form, Rest),
    parse_forms(Rest, Forms).

parse_form(['('|Tokens], Form, Rest) :- !,
    parse_items(Tokens, Form, Rest).
parse_form([Atom|Tokens], Atom, Tokens) :- !.

parse_items([')'|Tokens], [], Tokens) :- !.
parse_items(Tokens, [Item|Items], Rest) :-
    parse_form(Tokens, Item, R1),
    parse_items(R1, Items, Rest).

/* ------------------------------------------------------------------ */
/* 2. Blocks inside (define (domain ...) ...)                          */
/* ------------------------------------------------------------------ */

domain_body(Body) :-
    domain_terms([Terms]),
    Terms = [define|Rest],
    member([domain|_], Rest),
    !,
    Body = Rest.

block(Kind, Block) :-
    domain_body(Body),
    member(Block, Body),
    Block = [Kind|_].

domain_actions(Names) :-
    findall(Name, action_block(Name), Names).

action_block(Name) :-
    block(':action', [':action', Name|_]).

domain_action(Name, Params, Pre) :-
    block(':action', Block),
    Block = [':action', Name|Rest],
    append(_, [':parameters', PTokens|Tail], Rest),
    params(PTokens, Params),
    (   append(_, [':precondition', Pre0|_], Tail)
    ->  Pre = Pre0
    ;   Pre = [and]
    ).

/* the names mentioned in (:types ...), without the dashes */
domain_type_names(Names) :-
    block(':types', [':types'|Tokens]),
    include(type_name, Tokens, Names).

type_name(Token) :-
    atom(Token),
    Token \== (-).

/* (?v - av ?w - warden) is a list of tokens; pair each variable with its type. */
params([], []).
params([Var, '-', Type|Rest], [Var-Type|More]) :-
    atom(Var), atom(Type), !,
    params(Rest, More).
params([Var|Rest], [Var-_|More]) :-
    atom(Var), !,
    params(Rest, More).

/* ------------------------------------------------------------------ */
/* 3. The world as atoms, exactly as write_problem/2 lays it out.      */
/* ------------------------------------------------------------------ */

/* The game is consulted as plain code in module user, so reach for it explicitly. */
track(A, B) :- user:track(A, B).
sealed(A, B, E) :- user:sealed(A, B, E).
av_at(V, S) :- user:av_at(V, S).
here(S) :- user:here(S).
exit_station(S) :- user:exit_station(S).
player_has_fuse :- user:player_has_fuse.
av_holds(V, Item) :- user:av_holds(V, Item).
at(Item, S) :- user:at(Item, S).
game_over(Reason) :- user:game_over(Reason).
station(S) :- user:station(S).

domain_atoms(Atoms) :-
    findall(Atom, atom_of(Atom), Atoms).

atom_of(link(A, B)) :- track(A, B).
atom_of(clear(A, B)) :- track(A, B), \+ sealed(A, B, _).
atom_of(sealed(A, B)) :- track(A, B), sealed(A, B, _).
atom_of(at(V, S)) :- av_at(V, S).
atom_of(at(p1, S)) :- here(S).
atom_of(exit(X)) :- exit_station(X).
atom_of('has-fuse'(V)) :- fuse_carrier(V).
atom_of('fuse-at'(X)) :- fuse_location(X).
atom_of(caught(p1)) :- game_over(caught).
atom_of(escaped(s1)) :- game_over(fuse_lost).

/* same priority as the :init block that write_problem/2 generates */
fuse_carrier(p1) :- player_has_fuse, !.
fuse_carrier(V) :- av_holds(V, fuse).

fuse_location(X) :- fuse_carrier(X), !.
fuse_location(S) :- at(fuse, S).

/* ------------------------------------------------------------------ */
/* 4. Types (the hierarchy is five facts; the names are checked by a   */
/*    test against the :types block of the domain file).               */
/* ------------------------------------------------------------------ */

type_of(w1, warden).
type_of(s1, scavenger).
type_of(p1, mv).
type_of(S, station) :- user:station(S).

parent(warden, av).
parent(scavenger, av).
parent(av, vehicle).
parent(mv, vehicle).
parent(vehicle, object).
parent(station, object).

has_type(Obj, Type) :-
    type_of(Obj, T0),
    type_chain(T0, Type).

type_chain(T, T).
type_chain(T, Super) :-
    parent(T, T0),
    type_chain(T0, Super).

/* ------------------------------------------------------------------ */
/* 5. Does the domain's precondition hold in the current world?       */
/* ------------------------------------------------------------------ */

precondition_holds(Instance) :-
    domain_atoms(Atoms),
    precondition_holds(Instance, Atoms).

/* the game spells cut_off, the domain spells cut-off */
pddl_name(cut_off, 'cut-off') :- !.
pddl_name(Name, Name).

precondition_holds(Instance, Atoms) :-
    functor(Instance, GameName, Arity),
    pddl_name(GameName, Name),
    domain_action(Name, Params, Pre),
    length(Params, Arity),
    arguments(Instance, Args),
    pairs(Params, Args, Bindings),
    types_ok(Params, Bindings),
    conjuncts(Pre, Parts),
    forall(member(Part, Parts), part_holds(Part, Bindings, Atoms)).

arguments(Term, Args) :- Term =.. [_|Args].

pairs([], [], []).
pairs([V-_|Ps], [A|As], [V-A|Bs]) :- !, pairs(Ps, As, Bs).

/* a step whose arguments are of the wrong type can never be legal */
types_ok(Params, Bindings) :-
    forall(member(V-A, Bindings),
           (   type_of(A, _),
               member(V-T, Params),
               has_type(A, T)
           )).

conjuncts([and|Parts], Parts) :- !.
conjuncts(Part, [Part]).

part_holds([Name|Args0], Bindings, Atoms) :-
    substitute(Args0, Bindings, Args),
    Term =.. [Name|Args],
    memberchk(Term, Atoms).

substitute([], _, []).
substitute([V|Vs], Bindings, [A|As]) :-
    (   memberchk(V-A0, Bindings)
    ->  A = A0
    ;   A = V
    ),
    substitute(Vs, Bindings, As).
