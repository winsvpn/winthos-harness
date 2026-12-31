@echo off
rem Starts winthos-scan on Windows: looks for Python 3.11 or newer and tries each one really.
rem The Store shortcut "python" is no Python, and a python.exe of the scanned project must not run.
setlocal EnableExtensions DisableDelayedExpansion
set "NoDefaultCurrentDirectoryInExePath=1"
rem A scan never installs a Python.
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
set "ERRORLEVEL="
set "CMDCMDLINE="
rem When PowerShell or another program starts this file, cmd.exe reads the arguments first. It drops ^ (HEAD^ was HEAD, and the
rem answer was clean), runs what stands behind an & in a file name, and exchanges %%NAME%%. Its own line still shows what was written.
rem A ^ is refused here, because it can hide an & from the first reading, and "%%*" is a second one. The rest is compared in Python.
set "WINTHOS_SCAN_LINE="
setlocal EnableDelayedExpansion
set "LINE=!CMDCMDLINE!"
set "REST=!LINE:*winthos-scan=!"
if "!REST!"=="!LINE!" (endlocal) else (
  if not "!REST:^=!"=="!REST!" goto changed
  for /f "delims=" %%L in ("!LINE!") do endlocal & set "WINTHOS_SCAN_LINE=%%L"
)
set "CHECK=import sys; raise SystemExit(0 if sys.version_info[:2] >= (3, 11) else 1)"
call :here
if not defined WINTHOS_PYTHON goto search
set PY="%WINTHOS_PYTHON:"=%"
call %PY% -I -S -B -c "%CHECK%" >nul 2>nul <nul && goto run
:search
set "PY=py -3"
call %PY% -I -S -B -c "%CHECK%" >nul 2>nul <nul && goto run
set "PY=python"
call %PY% -I -S -B -c "%CHECK%" >nul 2>nul <nul && goto run
set "PY=python3"
call %PY% -I -S -B -c "%CHECK%" >nul 2>nul <nul && goto run
echo winthos-scan: Python 3.11 or newer was not found, so nothing was scanned 1>&2
if defined WINTHOS_SCAN_LINE exit 2
exit /b 2

:run
%PY% -I -S -B -X utf8 "%HERE%winthos-scan" %*
if %ERRORLEVEL% equ 9 goto changed
rem Without the number the answer would be 0, clean. A variable with the name ERRORLEVEL would hide it, so it is gone.
exit /b %ERRORLEVEL%

:changed
echo winthos-scan: cmd.exe changes these arguments, so nothing was scanned. Put each path in both kinds of quotes, write HEAD~1 and not HEAD^^, and scan a name with ^^ or %%NAME%% in it by l2 1>&2
rem Without /b: this ends cmd.exe itself. Else it would now run what stands behind the & in a file name.
exit 2

rem Only inside a call is this the folder of this file. After "winthos-scan" in quotes it is else the current one.
:here
set "HERE=%~dp0"
exit /b 0
