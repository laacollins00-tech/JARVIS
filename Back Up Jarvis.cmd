@echo off
cd /d "%~dp0"
if "%~1"=="" (
  ".venv\Scripts\python.exe" -m jarvis.checkpoint create
) else (
  ".venv\Scripts\python.exe" -m jarvis.checkpoint create --backup-root "%~1"
)
pause
