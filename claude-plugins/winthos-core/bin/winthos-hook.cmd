@echo off
set "_WH_TIME=%TIME%"
setlocal EnableExtensions DisableDelayedExpansion
rem Winthos hook launcher for Windows, the twin of winthos-hook. Deterministic local checks only. Never calls a model.
rem Hosts start: winthos-hook.cmd HOST EVENT. The event "gate" starts the safety gate, all others the hook program.
rem This file needs CRLF line ends: with LF alone cmd loses its labels. The program sees the variables of this file, so their
rem names begin with _WH_. A variable with the name ERRORLEVEL would hide the exit code of the gate, so it is taken away.
set "ERRORLEVEL="
rem cmd looks for a program in the current folder first, and a python.exe of the project could lie there.
set "NoDefaultCurrentDirectoryInExePath=1"
rem -S: what a virtual environment starts by itself (.pth, sitecustomize) has no place in a safety check.
rem Never write bytecode into the release, and never let a hook install a Python.
set "PYTHONDONTWRITEBYTECODE=1"
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
for %%R in ("%~dp0..") do set "_WH_ROOT=%%~fR"
set "_WH_BIN=%_WH_ROOT%\bin"
rem An app that was started before Python came still has the old PATH, so the usual folders come after it.
set "_WH_LIST=%SystemRoot%;%LOCALAPPDATA%\Programs\Python\Launcher;%LOCALAPPDATA%\Microsoft\WindowsApps"
rem cmd breaks off at a line over 8191 signs, so only the first 7000 signs of PATH count. A folder that is cut in two there does
rem not count: with the ? it is no name. "!" takes a value as it is. With "%" a quote and an & in it would start a program.
setlocal EnableDelayedExpansion
set "_WH_CUT="
if defined PATH set "_WH_CUT=!PATH:~0,7000!"
if defined PATH if not "!PATH:~7000,1!"=="" set "_WH_CUT=!_WH_CUT!?"
if defined _WH_CUT set "_WH_CUT=!_WH_CUT:"=!"
endlocal & set "_WH_LIST=%_WH_CUT%;%_WH_LIST%"
set "_WH_PY="
set "_WH_OWN="
if defined WINTHOS_PYTHON set "_WH_OWN=%WINTHOS_PYTHON:"=%"
for %%P in ("%_WH_OWN%") do if /i "%%~fP"=="%%~P" if /i "%%~xP"==".exe" set "_WH_EXE=%%~P"& call :try
for %%N in (py.exe python.exe python3.exe) do if not defined _WH_PY call :search %%N
if /i "%~2"=="start" goto start
if not defined _WH_PY goto missing
if /i "%~2"=="gate" goto gate
%_WH_PY% -I -S -B -X utf8 "%_WH_BIN%\winthos_hook.py" %1 %2 "%_WH_ROOT%"
exit /b %ERRORLEVEL%

:gate
%_WH_PY% -I -S -B -X utf8 "%_WH_BIN%\winthos-gate" %1
if %ERRORLEVEL%==0 exit /b 0
if /i not "%~1"=="antigravity" exit /b %ERRORLEVEL%
set "_WH_NO=winthos-gate ended with an error."
:refuse
rem Antigravity takes every exit code but 0 for a broken hook and goes on. So there the gate says no in words.
echo {"decision":"deny","reason":"%_WH_NO%"}
exit /b 0

:start
rem The start text is an extra: whatever is missing or broken, the session begins without an error.
if defined _WH_PY %_WH_PY% -I -S -B -X utf8 "%_WH_BIN%\winthos_hook.py" %1 start "%_WH_ROOT%" 2>nul && exit /b 0
echo {}
exit /b 0

:missing
set "_WH_NO=winthos-hook: Python 3.11 or newer was not found. Install it from python.org, or set WINTHOS_PYTHON to the full path of its python.exe."
if /i "%~1 %~2"=="antigravity gate" goto refuse
echo %_WH_NO% 1>&2
exit /b 2

:search
rem An empty or relative entry in PATH is the folder of the project too: its full name is another one, so it is passed over.
rem 16 entries in one round, because cmd opens this file again for every line that it reads.
set "_WH_REST=%_WH_LIST%"
:next
set "_WH_NOW=%_WH_REST%"& set "_WH_REST="
for /f "eol=; tokens=1-16* delims=;" %%A in ("%_WH_NOW%") do set "_WH_REST=%%Q"& for %%d in ("%%A" "%%B" "%%C" "%%D" "%%E" "%%F" "%%G" "%%H" "%%I" "%%J" "%%K" "%%L" "%%M" "%%N" "%%O" "%%P") do if not defined _WH_PY if /i "%%~fd"=="%%~d" if exist "%%~d\%1" set "_WH_EXE=%%~d\%1"& call :try
if not defined _WH_PY if defined _WH_REST goto next
exit /b 0

:try
rem Really start it: the shortcut to the Store is a python.exe too. "nul" keeps the input of the hook for the program.
rem The name comes in a variable, because "call" doubles a ^ in an argument.
set "_WH_HOW="
if /i "%_WH_EXE:~-7%"=="\py.exe" set "_WH_HOW=-3"
"%_WH_EXE%" %_WH_HOW% -I -S -B -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul <nul && set _WH_PY="%_WH_EXE%" %_WH_HOW%
exit /b 0
