@echo off
echo Starting NetVision AI Modern Dashboard...

echo Starting FastAPI Backend...
start cmd /k "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000"

echo Starting React Frontend...
cd frontend
start cmd /k "npm run dev"

echo Both services are starting up!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
