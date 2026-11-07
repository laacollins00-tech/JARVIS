@echo off
cd /d "%~dp0"
if not exist ".runtime\test-agent" mkdir ".runtime\test-agent"
echo STOP>".runtime\test-agent\STOP"
echo Local agent stop requested. Running inference may finish an in-flight chunk before stopping.
pause
