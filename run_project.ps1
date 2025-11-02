# Water Quality Monitoring System - Project Runner Script

# Configuration
$SERIAL_PORT = "COM3"  # Change this to your Arduino's COM port
$BACKEND_PORT = 3001
$FRONTEND_PORT = 3000

# Display header
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "      Water Quality Monitoring System Runner     " -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Arduino is connected
Write-Host "[1/4] Checking Arduino connection..." -ForegroundColor Yellow

$portExists = Get-CimInstance -Class Win32_PnPEntity | Where-Object { $_.Caption -like "*($SERIAL_PORT)*" }

if ($portExists) {
    Write-Host "✓ Arduino detected on $SERIAL_PORT" -ForegroundColor Green
} else {
    Write-Host "⚠ Warning: Arduino not detected on $SERIAL_PORT" -ForegroundColor Red
    Write-Host "Available ports:" -ForegroundColor Yellow
    Get-CimInstance -Class Win32_PnPEntity | Where-Object { $_.Caption -like "*(COM*)*" } | ForEach-Object { Write-Host "  - $($_.Caption)" }
    
    $continue = Read-Host "Do you want to continue anyway? (y/n)"
    if ($continue -ne "y") {
        Write-Host "Exiting..."
        exit
    }
}

# Install backend dependencies
Write-Host ""
Write-Host "[2/4] Installing backend dependencies..." -ForegroundColor Yellow
Set-Location -Path "$PSScriptRoot\backend"
Write-Host "Running: npm install"
npm install

# Install frontend dependencies
Write-Host ""
Write-Host "[3/4] Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location -Path "$PSScriptRoot\frontend"
Write-Host "Running: npm install"
npm install

# Start the services
Write-Host ""
Write-Host "[4/4] Starting services..." -ForegroundColor Yellow

# Start backend in a new window
Write-Host "Starting backend server on port $BACKEND_PORT..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PSScriptRoot\backend'; `$env:SERIAL_PORT='$SERIAL_PORT'; npm start"

# Wait a moment for backend to initialize
Start-Sleep -Seconds 3

# Start frontend in a new window
Write-Host "Starting frontend server on port $FRONTEND_PORT..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PSScriptRoot\frontend'; npm start"

# Final instructions
Write-Host ""
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "      Water Quality Monitoring System Started     " -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend running at: http://localhost:$BACKEND_PORT" -ForegroundColor Green
Write-Host "Frontend running at: http://localhost:$FRONTEND_PORT" -ForegroundColor Green
Write-Host ""
Write-Host "Open your browser and navigate to: http://localhost:$FRONTEND_PORT" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C in each terminal window to stop the servers when done." -ForegroundColor Yellow