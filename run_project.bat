@echo off
cd /d "%~dp0"
set PY=%USERPROFILE%\anaconda3\python.exe
if not exist "%PY%" set PY=python
echo Installing packages...
"%PY%" -m pip install -q -r requirements.txt
echo Running analysis...
"%PY%" analysis.py > run_log.txt 2>&1
type run_log.txt
echo.
echo DONE - check charts, outputs and powerbi_data folders
pause
