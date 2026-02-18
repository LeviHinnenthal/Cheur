@echo off
echo Starting Brand Scouter (React + FastAPI)
echo ==========================================

echo.
echo [1/2] Starting Backend (FastAPI)...
start "Brand Scouter Backend" cmd /k "cd backend && venv\Scripts\activate && python main.py"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Frontend (React)...
start "Brand Scouter Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ==========================================
echo Brand Scouter is starting up!
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo ==========================================
echo.
echo Press any key to exit...
pause >nul
