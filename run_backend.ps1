# Run backend from project root (executes from backend dir for correct .env loading)
Set-Location -Path "$PSScriptRoot\backend"
uvicorn main:app --reload --host 0.0.0.0 --port 8000
