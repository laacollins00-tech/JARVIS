@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Set up a test environment first. See docs/SETUP.md.
    exit /b 1
)
".venv\Scripts\python.exe" tools/check_stabilization.py --browser
set "result=%ERRORLEVEL%"
pause
exit /b %result%
