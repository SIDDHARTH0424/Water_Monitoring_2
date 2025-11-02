@echo off
echo Starting WHO-Guided Water Quality Classification Dashboard

echo.
echo Starting AI Model Server...
start cmd /k "cd ai_model && python api.py"

echo.
echo Starting Backend Server...
start cmd /k "cd backend && npm start"

echo.
echo Starting Frontend Server...
start cmd /k "cd frontend && npm start"

echo.
echo All servers started! The dashboard will be available at http://localhost:3000
echo.
echo Press any key to stop all servers...
pause > nul

taskkill /f /im node.exe
taskkill /f /im python.exe

echo All servers stopped.
pause