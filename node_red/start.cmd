@echo off
setlocal
cd /d "%~dp0"
set "RED=.runtime\node_modules\.bin\node-red.cmd"
if exist "%RED%" goto run
where node-red.cmd >nul 2>&1
if errorlevel 1 goto missing
set "RED=node-red.cmd"
:run
call "%RED%" --userDir "%CD%\.runtime\user" --settings "%CD%\settings.js" "%CD%\flows.json"
exit /b %errorlevel%
:missing
echo Node-RED is missing. See node_red\README.md for local setup.
exit /b 1
