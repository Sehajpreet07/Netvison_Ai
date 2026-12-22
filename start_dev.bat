@echo off
REM Development mode: two servers with live reload (frontend 5173, backend 8000)
cd /d "%~dp0"
start cmd /k "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
cd frontend
if not exist node_modules\@fontsource\bricolage-grotesque call npm install --legacy-peer-deps
start cmd /k "npm run dev"
echo Backend: http://localhost:8000   Frontend: http://localhost:5173
