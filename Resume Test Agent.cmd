@echo off
cd /d "%~dp0"
if exist ".runtime\test-agent\STOP" del ".runtime\test-agent\STOP"
echo Local agent stop marker cleared. Launch Start Test Agent.cmd if the agent is not running.
pause
