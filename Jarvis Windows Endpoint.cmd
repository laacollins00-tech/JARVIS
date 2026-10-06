@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
  echo JARVIS is not set up. Run Setup Jarvis.cmd first.
  pause
  exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" -m jarvis.windows_endpoint --app
