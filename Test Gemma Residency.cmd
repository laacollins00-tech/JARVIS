@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo JARVIS Python environment not found.
  echo Run Setup Jarvis.cmd first. No model test was started.
  pause
  exit /b 1
)
echo JARVIS local Gemma residence test
echo Three fictional prompts, with eight idle minutes between generations.
echo This accesses only your dedicated local Ollama on 127.0.0.1:11435.
echo It does not use private conversations or execute model tools.
echo Keep this window and the laptop awake until the report appears.
echo.
".venv\Scripts\python.exe" "tools\test_local_model_residency.py" --run
set "rc=%ERRORLEVEL%"
echo.
if "%rc%"=="0" (
 echo Completed. Results are above and in .runtime\residency-test.json
) else (
 echo Test could not finish; no model settings were changed.
)
pause
exit /b %rc%
