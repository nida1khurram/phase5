@echo off
echo Starting the Todo application with Dapr...

REM First, make sure we're in the backend directory
cd /d "%~dp0backend"

REM Activate the virtual environment
call venv\Scripts\activate.bat

REM Start the backend with Dapr
echo Starting Dapr and backend...
start "Dapr Runtime" cmd /c "dapr run --app-id todo-backend --app-port 8000 --dapr-http-port 3500 --log-level debug -- uvicorn src.main:app --host 0.0.0.0 --port 8000"

REM Wait a moment for the backend to start
timeout /t 5 /nobreak >nul

REM Start the frontend in a separate window
echo Starting frontend...
start "Frontend" cmd /c "cd ../frontend && npm run dev"

echo Applications are starting. The backend should be available at http://localhost:8000
echo The frontend should be available at http://localhost:3000
echo Dapr dashboard can be accessed at http://localhost:8000/dapr/overview
pause