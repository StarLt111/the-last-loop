/*  Run the regression tests:  swipl -q tests/run_tests.pl
 *
 *  The exit status is 0 when every unit passed and 1 otherwise, so the script
 *  can be used as a pre-commit or pre-packaging gate.
 *
 *      swipl -q tests/run_tests.pl && tools/package_zip.py
 */
:- prolog_load_context(directory, Dir),
   retractall(test_dir(_)),
   assertz(test_dir(Dir)).

:- initialization(main, main).

main :-
    test_dir(Dir),
    atomic_list_concat([Dir, '/../lastloop.pl'], Game),
    atomic_list_concat([Dir, '/test_lastloop.pl'], Rules),
    atomic_list_concat([Dir, '/test_domain_sync.pl'], Sync),
    load_files(Game, []),
    load_files(Rules, []),
    load_files(Sync, []),
    catch(run_tests,
          Error,
          ( print_message(error, Error),
            writeln('TESTS: the runner could not finish the suite.'),
            halt(1)
          )),
    flush_output,
    writeln('TESTS: all unit tests passed.'),
    halt(0).
