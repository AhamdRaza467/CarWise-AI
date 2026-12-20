@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
title CarWise AI - Press Ctrl+C to stop
echo Starting CarWise AI. Checking packages and the saved model...
if not exist ".venv\Scripts\python.exe" goto failed
".venv\Scripts\python.exe" -u launcher.py run
if errorlevel 1 goto failed
popd
exit /b 0

:failed
echo CarWise could not start. Check the message above or run setup.bat first.
popd
if not defined CARWISE_NO_PAUSE pause
exit /b 1
