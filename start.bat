@echo off
REM NetVision - one server: website + API + graphs at http://localhost:8000
cd /d "%~dp0"
REM Use the project venv (it has TensorFlow for the trained model); fall back to the system Python
set PY=python
if exist venv\Scripts\python.exe set PY=venv\Scripts\python.exe
echo Building the NetVision website...
cd frontend
if not exist node_modules\@fontsource\bricolage-grotesque (
  echo Installing UI packages, first run only...
  call npm install --legacy-peer-deps
)
call npm run build
cd ..
echo.
echo NetVision is starting at http://localhost:8000
echo Live demo: http://localhost:8000/demo
echo Analytics with graphs: http://localhost:8000/analytics
echo API docs: http://localhost:8000/docs
echo The trained model loads in the background (10-30 seconds on first start).
start "" http://localhost:8000
%PY% -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
