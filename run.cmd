@echo off
rem ===========================================================================
rem  The Last Loop - start the game on Windows.
rem
rem    run.cmd                       normal start
rem    set LASTLOOP_BUILD=build ^&^& run.cmd
rem                                  keep the generated problems and the
rem                                  planner log next to the game
rem    set LASTLOOP_SWIPL=C:\path\to\swipl.exe ^&^& run.cmd
rem                                  force one interpreter
rem
rem  Runtime artefacts go to %LASTLOOP_BUILD%, which defaults to a directory
rem  under %TEMP%; nothing is written into the checkout.  A checkout that
rem  cannot see swipl on PATH is still usable: the launcher also looks for a
rem  portable copy in swipl\ and vendor\swipl\, next to the game or one level
rem  up, and in the usual installation directories.
rem ===========================================================================
setlocal EnableExtensions

set "HERE=%~dp0"
if "%LASTLOOP_BUILD%"=="" set "LASTLOOP_BUILD=%TEMP%\lastloop-build"

rem --- locate the interpreter ------------------------------------------------
set "SWIPL=%LASTLOOP_SWIPL%"
if not defined SWIPL for %%I in (swipl.exe) do if not defined SWIPL set "SWIPL=%%~$PATH:I"
if not defined SWIPL if exist "%HERE%swipl\bin\swipl.exe"       set "SWIPL=%HERE%swipl\bin\swipl.exe"
if not defined SWIPL if exist "%HERE%vendor\swipl\bin\swipl.exe" set "SWIPL=%HERE%vendor\swipl\bin\swipl.exe"
if not defined SWIPL if exist "%HERE%..\swipl\bin\swipl.exe"    set "SWIPL=%HERE%..\swipl\bin\swipl.exe"
if not defined SWIPL if exist "%ProgramFiles%\swipl\bin\swipl.exe" set "SWIPL=%ProgramFiles%\swipl\bin\swipl.exe"
if not defined SWIPL if exist "%LOCALAPPDATA%\Programs\swipl\bin\swipl.exe" set "SWIPL=%LOCALAPPDATA%\Programs\swipl\bin\swipl.exe"
if not defined SWIPL if exist "%LOCALAPPDATA%\swipl\bin\swipl.exe" set "SWIPL=%LOCALAPPDATA%\swipl\bin\swipl.exe"

rem a forced or guessed path that does not exist is no better than nothing
if defined SWIPL if not exist "%SWIPL%" set "SWIPL="

if defined SWIPL goto :run

echo.
echo   SWI-Prolog was not found, so the game cannot start.
echo.
echo   Either install SWI-Prolog 9.2 from https://www.swi-prolog.org/download/stable
echo   and tick "add swipl to PATH", or drop a portable copy into
echo.
echo       %HERE%vendor\swipl\bin\swipl.exe
echo.
echo   and run this file again.
echo.
pause
exit /b 1

:run
if defined LASTLOOP_VERBOSE echo [run] interpreter: %SWIPL%
"%SWIPL%" -q -f "%HERE%lastloop.pl" -g start %*
if errorlevel 1 pause
if not "%LASTLOOP_NO_PAUSE%"=="1" pause
endlocal
