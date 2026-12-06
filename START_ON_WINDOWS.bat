@echo off
setlocal
cd /d "%~dp0"
echo ============================================
echo   Hyundai Automotive Assistant - Windows
echo ============================================
echo.
where python >nul 2>nul || (echo Python was not found. Install Python 3.11+ and try again.& pause & exit /b 1)
where npm >nul 2>nul || (echo npm was not found. Install Node.js 22+ and try again.& pause & exit /b 1)
if not exist "backend\.venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  python -m venv backend\.venv || (echo Could not create Python environment.& pause & exit /b 1)
)
echo Installing backend packages (first run can take several minutes)...
"backend\.venv\Scripts\python.exe" -m pip install -r backend\requirements.txt || (echo Backend package installation failed. Check your internet connection and Python version.& pause & exit /b 1)
if not exist "backend\.env" copy "backend\.env.example" "backend\.env" >nul
echo Installing frontend packages (first run can take several minutes)...
cd /d "%~dp0frontend"
call npm install || (echo Frontend package installation failed. Check your internet connection and Node.js version.& pause & exit /b 1)
start "Hyundai Assistant API" /D "%~dp0backend" cmd /k ""%~dp0backend\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --port 8000"
start "Hyundai Assistant Website" /D "%~dp0frontend" cmd /k "npm run dev"
echo.
echo Both services are starting.
echo Website: http://localhost:5173
echo API docs: http://localhost:8000/docs
echo Keep both black terminal windows open while using the app.
echo.
pause
