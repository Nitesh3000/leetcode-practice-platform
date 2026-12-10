@echo off
rem Tries the hosted mode (accounts + in-browser Python) on http://127.0.0.1:8766 with throw-away data.
cd /d "%~dp0.."
call .venv\Scripts\activate.bat
set LC_HOSTED=1
set LC_PORT=8766
set LC_DATA=%TEMP%\lc_hosted_test
python app\server.py --no-browser
pause
