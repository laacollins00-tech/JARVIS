@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Run Setup Jarvis.cmd first.
    exit /b 1
)
".venv\Scripts\python.exe" -m jarvis.dashboard_auth enroll
pause
