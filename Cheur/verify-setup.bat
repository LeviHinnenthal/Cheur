@echo off
echo ============================================================
echo        Brand Scouter Setup Verification
echo ============================================================
echo.

echo [1/5] Checking Python...
python --version
if %errorlevel% neq 0 (
    echo FAIL: Python not found
    pause
    exit /b 1
)
echo OK: Python found
echo.

echo [2/5] Checking Backend Dependencies...
cd backend
..\venv\Scripts\python.exe -c "import fastapi, uvicorn, websockets, playwright" 2>nul
if %errorlevel% neq 0 (
    echo FAIL: Some backend dependencies missing
    echo Run: pip install -r requirements.txt
    cd ..
    pause
    exit /b 1
)
echo OK: Backend dependencies installed
cd ..
echo.

echo [3/5] Checking Backend Imports...
cd backend
..\venv\Scripts\python.exe -c "from main import app" 2>nul
if %errorlevel% neq 0 (
    echo FAIL: Backend imports failed
    cd ..
    pause
    exit /b 1
)
echo OK: Backend can start
cd ..
echo.

echo [4/5] Checking Frontend Setup...
if not exist "frontend\node_modules" (
    echo FAIL: Frontend dependencies not installed
    echo Run: cd frontend && npm install
    pause
    exit /b 1
)
echo OK: Frontend dependencies installed
echo.

echo [5/5] Checking Project Structure...
if not exist "backend\main.py" (
    echo FAIL: backend\main.py not found
    pause
    exit /b 1
)
if not exist "frontend\src\App.tsx" (
    echo FAIL: frontend\src\App.tsx not found
    pause
    exit /b 1
)
echo OK: Project structure correct
echo.

echo ============================================================
echo SUCCESS! All checks passed!
echo ============================================================
echo.
echo You can now start the application:
echo   - Double-click: start-dev.bat
echo   - Or manually start backend and frontend
echo.
pause
