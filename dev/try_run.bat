@echo off
rem dev harness: exercise run.cmd exactly as a user would, without blocking.
setlocal
cd /d "%~dp0.."
set LASTLOOP_NO_PAUSE=1
echo quit.| run.cmd
echo [harness] exit=%errorlevel%
