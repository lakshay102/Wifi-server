@echo off
setlocal
title WiFi File Share
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 goto TryPy

python server.py
goto AfterRun

:TryPy
where py >nul 2>&1
if errorlevel 1 goto NoPython

py -3 server.py
goto AfterRun

:NoPython
echo.
echo Python was not found. Install Python 3 from https://www.python.org
echo and enable "Add python.exe to PATH", then double-click this file again.
echo.
pause
exit /b 1

:AfterRun
echo.
echo Server stopped.
pause
