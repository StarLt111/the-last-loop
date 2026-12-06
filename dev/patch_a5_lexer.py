"""A5: replace the hand rolled code-cursor lexer with a two step one.

Step one strips comments line by line, step two turns the remaining characters into
'(' , ')' and word tokens.  The parser then works on tokens, which is far easier to get
right than peeking at character codes.
"""
import io
import os
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(GAME, 'tests', 'pddl_domain.pl')

HEAD = '/* 1. A very small s-expression reader.'
TAIL = '/* ------------------------------------------------------------------ */\n/* 2. Actions out of the parsed domain.'

NEW = '''/* 1. Lexer: comments first, then ( ) and words.                      */
/* ------------------------------------------------------------------ */

parse_domain(Terms) :-
    domain_file(File),
    setup_call_cleanup(open(File, read, S, [encoding(utf8)]),
                       read_string(S, _, Text),
                       close(S)),
    split_string(Text, "\\n", "", Lines0),
    strip_comments(Lines0, Lines),
    atomic_list_concat(Lines, "\\n", Clean),
    string_codes(Clean, Codes),
    lex_codes(Codes, Tokens),
    parse_forms(Tokens, Terms).

domain_terms(Terms) :-
    (   domain_cache(Terms)
    ->  true
    ;   parse_domain(Terms),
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
    parse_items(Tokens, Items, Rest),
    (   Items = [Functor|Args]
    ->  Form =.. [Functor|Args]
    ;   throw(pddl_error(empty_list))
    ).
parse_form([Atom|Tokens], Atom, Tokens) :- !.

parse_items([')'|Tokens], [], Tokens) :- !.
parse_items(Tokens, [Item|Items], Rest) :-
    parse_form(Tokens, Item, R1),
    parse_items(R1, Items, Rest).

'''


def main():
    with io.open(PATH, encoding='utf-8') as handle:
        text = handle.read()
    start = text.find(HEAD)
    end = text.find(TAIL)
    if start < 0 or end < 0 or end < start:
        print('MISS: markers not found')
        sys.exit(1)
    # keep the dashed line that opens the section
    start = text.rfind('/* ----', 0, start)
    if start < 0:
        print('MISS: section header')
        sys.exit(1)
    with io.open(PATH, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text[:start] + NEW + text[end:])
    print('rewrote the lexer in tests/pddl_domain.pl')


if __name__ == '__main__':
    main()
