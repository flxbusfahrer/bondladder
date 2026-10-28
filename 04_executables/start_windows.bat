@echo off
rem Zinstreppe launcher for Windows: double-click to start the local demo.
rem Finds Python 3.12+ and hands over to 01_code\bootstrap.py.
rem No parenthesised blocks on purpose: they break on paths containing "(".
setlocal
cd /d "%~dp0.."
set "DONE="

call :try py -3.14
if defined DONE goto :end
call :try py -3.13
if defined DONE goto :end
call :try py -3.12
if defined DONE goto :end
call :try python
if defined DONE goto :end

echo Python 3.12 or newer was not found.
echo Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH")
echo and double-click this file again.
pause
exit /b 1

:try
rem Running a version check also rejects the Microsoft Store "python" stub.
%* -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if errorlevel 1 exit /b 0
set "DONE=1"
%* 01_code\bootstrap.py
if errorlevel 1 pause
exit /b 0

:end
endlocal
