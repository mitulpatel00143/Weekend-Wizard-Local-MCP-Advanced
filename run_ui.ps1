# Run the Web UI API Server for Weekend Wizard
# Prerequisites: Python 3.10+, virtual environment activated, dependencies installed

# Setup if needed
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& ".\.venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -q -e .
pip install -q -r requirements.txt

# Optional: Pull Ollama model if Ollama is available
Write-Host "Checking for Ollama..." -ForegroundColor Cyan
try {
    $ollamaCheck = ollama list 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Ollama found. Pulling mistral:7b if needed..." -ForegroundColor Green
        ollama pull mistral:7b
    }
} catch {
    Write-Host "Ollama not available - will use fallback heuristic" -ForegroundColor Yellow
}

# Run API server
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "🧙 Starting Weekend Wizard Web UI Server" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "API Server: http://localhost:8080/api" -ForegroundColor Green
Write-Host "Web UI:     http://localhost:8080/ui" -ForegroundColor Green
Write-Host "`nPress Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host "========================================`n" -ForegroundColor Cyan

python .\api_server.py .\server_fun.py
