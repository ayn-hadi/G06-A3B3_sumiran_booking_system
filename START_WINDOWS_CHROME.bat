@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PYTHON=py") else (set "PYTHON=python")
%PYTHON% -m pip install -r requirements.txt
if errorlevel 1 (
 echo Could not install dependencies. Please check Python and your internet connection.
 pause
 exit /b 1
)
echo Starting Sumiran NatureStay from main.py - Chrome will open automatically if installed.
%PYTHON% main.py --lan
pause
