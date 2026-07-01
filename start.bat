@echo off
echo ================================================
echo   Timesheet Pro - Project Launcher
echo ================================================
echo.

:: Step 1: Start Flask backend (PostgreSQL - ensure PostgreSQL is running)
echo [1/2] Starting Flask Backend on port 5000...
start "Flask Backend" cmd /k "cd /d D:\RajYug\timesheet-management-system\backend && py app.py"
timeout /t 5 /nobreak >nul
echo      Backend started!
echo.

:: Step 2: Start frontend server
echo [2/2] Starting Frontend Server on port 8000...
start "Frontend Server" cmd /k "py -m http.server 8000 --directory D:\RajYug\timesheet-management-system\frontend"
timeout /t 2 /nobreak >nul
echo      Frontend started!
echo.

:: Open browser
echo Opening browser...
timeout /t 2 /nobreak >nul
start http://127.0.0.1:8000
echo.

echo ================================================
echo   Project is running!
echo   Frontend: http://127.0.0.1:8000
echo   Backend:  http://127.0.0.1:5000
echo   Swagger:  http://127.0.0.1:5000/swagger/
echo ================================================
echo.
echo NOTE: Make sure PostgreSQL is running before starting.
echo       Database: timesheet_new | User: postgres
echo.
pause
