/*  webui.pl -- an optional browser front end for The Last Loop.

    The game is unchanged: this file adds a thin HTTP layer that serves one page
    and three JSON endpoints, and every command it runs goes through the same
    dispatch/1 the terminal uses.  Start it from inside the game with

        ?- web.

    or on another port with web(8081), then open http://localhost:8080/.
    Nothing here is needed in order to play: the text interface keeps working,
    and the five files in the submission zip do not include this one.

    The page itself lives in webui.css and webui.js next to this file, so the
    markup here stays readable and the layout can be changed without touching
    Prolog.  Tested with SWI-Prolog 9.2.9 and library(http/http_server).
*/

:- module(webui, [serve/0, serve/1]).

:- use_module(library(http/thread_httpd)).
:- use_module(library(http/http_dispatch)).
:- use_module(library(http/http_parameters)).
:- use_module(library(http/json)).
:- use_module(library(http/http_json)).
:- use_module(library(http/html_write)).

:- http_handler(root(.),         index_page, []).
:- http_handler(root(api/state), api_state,  []).
:- http_handler(root(api/cmd),   api_cmd,    []).
:- http_handler(root(api/new),   api_new,    []).

serve :- serve(8080).

serve(Port) :-
    http_server(http_dispatch, [port(Port), ip('127.0.0.1')]),
    format(atom(Url), 'http://127.0.0.1:~w/', [Port]),
    nl,
    format('  The Last Loop is being served at ~w~n', [Url]),
    format('  Leave this window open; type quit. here to stop the server.~n~n', []),
    wait_for_port(Port, 60),
    maybe_open_browser(Url).

%!  maybe_open_browser(+Url) is det.
%
%   The portable launcher opens the page itself, once the port is known, and sets
%   LASTLOOP_OPEN_BROWSER=0 so two tabs do not fight for the same screen.
maybe_open_browser(Url) :-
    (   catch(getenv('LASTLOOP_OPEN_BROWSER', Flag), _, fail),
        Flag == '0'
    ->  true
    ;   open_browser(Url)
    ).

%!  wait_for_port(+Port, +Tries) is det.
%
%   The server runs on its own thread, so give it a moment before opening a browser
%   that would otherwise show "this site cannot be reached".
wait_for_port(_Port, 0) :- !.
wait_for_port(Port, Tries) :-
    format(atom(Url), 'http://127.0.0.1:~w/', [Port]),
    (   catch(http_open(Url, Stream, [timeout(1)]), _, fail)
    ->  close(Stream, [force(true)])
    ;   sleep(0.1),
        Tries1 is Tries - 1,
        wait_for_port(Port, Tries1)
    ).

%!  open_browser(+Url) is det.
%
%   LASTLOOP_NO_BROWSER=1 keeps the interface from opening a window of its own.
open_browser(Url) :-
    (   catch(getenv('LASTLOOP_NO_BROWSER', Flag), _, fail),
        Flag == '1'
    ->  true
    ;   current_prolog_flag(windows, true)
    ->  catch(process_create('C:/Windows/System32/cmd.exe',
                             ['/c', 'start', '', Url], [process(_)]), _, true)
    ;   catch(process_create('xdg-open', [Url], [process(_)]), _,
              catch(process_create('open', [Url], [process(_)]), _, true))
    ).

/* --- the page ------------------------------------------------------- */

index_page(_Request) :-
    ui_dir(Dir),
    read_text(Dir, 'webui.css', CSS),
    read_text(Dir, 'webui.js', JS),
    reply_html_page(
        [ title('The Last Loop'), style(CSS), script(JS) ],
        div([class(ui)],
            [ div([class(left)],
                  [ h1('The Last Loop'),
                    div([class(bar)],
                        [ span([id(turn), class(tag)], 'turn -'),
                          span([id(power), class(tag)], 'power -'),
                          span([id(load), class(tag)], 'load -'),
                          span([id(where), class(tag)], 'at -'),
                          span([id(watch), class(tag)], 'watch -') ]),
                    pre([id(map), class(map)], ''),
                    div([class(keys)],
                        [ button([type(button), onclick("go('map.')")], 'map'),
                          button([type(button), onclick("go('look.')")], 'look'),
                          button([type(button), onclick("go('status.')")], 'status'),
                          button([type(button), onclick("go('inventory.')")], 'inventory'),
                          button([type(button), onclick("go('history.')")], 'history'),
                          button([type(button), onclick("newGame()")], 'new game'),
                          button([type(button), onclick("go('demo(win)')")], 'demo win'),
                          button([type(button), onclick("go('demo(lose)')")], 'demo lose') ]) ]),
              div([class(right)],
                  [ pre([id(log), class(log)], ''),
                    form([onsubmit("return send(event)")],
                         [ input([id(cmd), type(text), autocomplete(off),
                                  placeholder("drive(l3).  take(wrench).  restore.")]),
                           button([type(submit)], 'send') ]),
                    p([class(hint)],
                      [ 'Every command goes through the same dispatch/1 as the terminal, ',
                        'so the refusals read exactly like the ones in the game.' ]) ]) ])).

ui_dir(Dir) :-
    source_file(index_page(_), File),
    file_directory_name(File, Dir).

read_text(Dir, Name, Text) :-
    directory_file_path(Dir, Name, File),
    catch(read_file_to_string(File, Text, [encoding(utf8)]), _, Text = "").

/* --- endpoints ------------------------------------------------------ */

api_state(_Request) :-
    snapshot(State),
    reply_json(State).

api_new(_Request) :-
    with_mutex(lastloop,
               ( user:reset_state(normal),
                 catch(with_output_to(string(_), user:opening_note), _, true) )),
    snapshot(State),
    reply_json(State).

api_cmd(Request) :-
    http_parameters(Request, [ c(Cmd, []) ]),
    run_line(Cmd, Output),
    snapshot(State),
    reply_json(_{ output: Output, state: State }).

/* --- running one command -------------------------------------------- */

run_line(Cmd, Output) :-
    with_mutex(lastloop,
               with_output_to(string(Output),
                              catch(catch(run_term(Cmd), quit_request,
                                          format('Shift abandoned.~n', [])),
                                    Error,
                                    ( print_message(error, Error),
                                      format('  The turn was not taken.~n', []) )))).

run_term(Cmd) :-
    (   catch(read_term_from_atom(Cmd, Term, [end_of_term(eof)]), _, fail)
    ->  (   Term == end_of_file
        ->  format('Nothing to do.~n', [])
        ;   user:dispatch(Term)
        )
    ;   format('  Not a command.  Type map. or look.~n', [])
    ).

/* --- the state as a dict -------------------------------------------- */

snapshot(
    _{ turn: Turn, limit: Limit, power: Power, capacity: Cap, load: Load, at: Here,
       warden: Warden, scavenger: Scavenger, over: Over,
       map: Map, log: Log }) :-
    user:turns(Turn),
    ( user:turn_limit(Limit) -> true ; Limit = 24 ),
    user:energy(Power),
    ( user:power_cap(Cap) -> true ; Cap = 28 ),
    load_kg(Load),
    user:here(Here),
    ( user:av_mode(w1, WM), user:av_at(w1, WA)
    ->  format(string(Warden), '~w@~w', [WM, WA])
    ;   Warden = ""
    ),
    ( user:av_mode(s1, SM), user:av_at(s1, SA)
    ->  format(string(Scavenger), '~w@~w', [SM, SA])
    ;   Scavenger = ""
    ),
    ( user:game_over(_) -> Over = true ; Over = false ),
    with_output_to(string(Map), user:map),
    with_output_to(string(Log), user:history).

load_kg(Load) :-
    findall(W, ( user:inventory(Items), member(I, Items), user:item(I, W, _) ), Ws),
    sum_list(Ws, Load).
