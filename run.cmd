@echo off
rem Start The Last Loop on Windows.
rem
rem Runtime artefacts (generated problems, the planner log) go to
rem %LASTLOOP_BUILD%, which defaults to a directory under %TEMP%; nothing is
rem written into the checkout.
rem
rem   run.cmd
rem   set LASTLOOP_BUILD=%~dp0build && run.cmd

setlocal

if "%LASTLOOP_BUILD%"=="" set "LASTLOOP_BUILD=%TEMP%\lastloop-build"

where swipl >nul 2>nul
if errorlevel 1 (
    echo swipl not found: install SWI-Prolog 9.2 or add it to PATH 1>&2
    exit /b 1
)

swipl -q -f "%~dp0lastloop.pl" -g start %*
