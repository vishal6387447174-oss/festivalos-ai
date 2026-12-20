Write-Host "Starting FESTIVALOS AI Ecosystem (FastAPI Backend :8000 + Next.js Frontend :3000)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location backend; ..\.venv\Scripts\uvicorn.exe main:app --host 0.0.0.0 --port 8000 --reload"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location frontend; npm run dev"
Write-Host "Backend API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Command Center UI: http://localhost:3000" -ForegroundColor Green