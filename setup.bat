@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
echo [1/4] Checking CarWise files and Python 3.12...
if not exist "cars.csv" (
    echo Restore the original cars.csv in the CarWise folder.
    goto failed
)
set "VENV=.venv\Scripts\python.exe"
set "LOCALPY=.python\runtime\cpython-3.12-windows-x86_64-none\python.exe"
if exist ".venv" goto verify
if exist "%LOCALPY%" goto localpython
py -3.12 -V >nul 2>&1
if not errorlevel 1 (
    py -3.12 -m venv .venv
    goto verify
)
python -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))" >nul 2>&1
if not errorlevel 1 (
    python -m venv .venv
    goto verify
)
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo Install 64-bit Python 3.12 with pip and the Python launcher, then try again.
    goto failed
)
echo Downloading Python 3.12 into this folder only...
if not exist ".python\tools\bin\uv.exe" (
    python -m pip install --disable-pip-version-check --only-binary=:all: --target ".python\tools" uv==0.14.0
    if errorlevel 1 goto failed
)
".python\tools\bin\uv.exe" python install 3.12 --install-dir ".python\runtime" --no-bin
if errorlevel 1 goto failed

:localpython
"%LOCALPY%" -m venv .venv

:verify
"%VENV%" -I -c "import sys, pathlib; sys.exit(sys.version_info[:2] != (3, 12) or sys.prefix == sys.base_prefix or pathlib.Path(sys.prefix).resolve() != pathlib.Path('.venv').resolve())"
if errorlevel 1 (
    echo CarWise needs a working Python 3.12 environment.
    echo Keep your existing .venv by renaming it, then run setup.bat again.
    goto failed
)
"%VENV%" --version
echo [2/4] Installing required packages in .venv...
"%VENV%" -m pip install --disable-pip-version-check --quiet -r requirements.txt
if errorlevel 1 goto failed
echo [3/4] Checking dependencies...
"%VENV%" -m pip check
if errorlevel 1 goto failed
echo [4/4] Checking the dataset, local model and SQLite...
"%VENV%" launcher.py setup
if errorlevel 1 goto failed
echo Setup complete. Double-click run.bat to open CarWise AI.
popd
if not defined CARWISE_NO_PAUSE pause
exit /b 0

:failed
echo Setup stopped. Check the message above and retry setup.bat.
popd
if not defined CARWISE_NO_PAUSE pause
exit /b 1
