@echo off
cd /d "%~dp0"
echo Making a balanced training sample from data\raw\combinenew.csv ...
if exist venv\Scripts\python.exe (venv\Scripts\python.exe scripts\make_training_sample.py) else (python scripts\make_training_sample.py)
echo.
echo You can close this window now.
pause
