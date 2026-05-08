@echo off
echo Starting AI Digital Memory Backend...
cd backend
start "AI-Memory-Backend" cmd /k ".\venv\Scripts\activate.bat && python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000"

echo Starting AI Digital Memory Frontend...
cd ..\frontend
start "AI-Memory-Frontend" cmd /k "python -m http.server 3000"

echo.
echo Both servers have been started in new command prompt windows.
echo Frontend should be accessible at http://127.0.0.1:3000
echo Backend API should be accessible at http://127.0.0.1:8000
