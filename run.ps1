<#
Weekend Wizard CLI & UI Runner
Usage:
  .\run.ps1 [cli|ui]
  
  cli - Run command-line agent (default)
  ui  - Run web UI with HTTP API server
#>
param(
    [string]$Mode = "cli"
)

# Create venv if needed
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
}

# Activate venv
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& ".\.venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -q -r requirements.txt

# Optional: pull Ollama model
Write-Host "Checking for Ollama..." -ForegroundColor Cyan
try {
    $ollamaCheck = ollama list 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Ollama found. Pulling mistral:7b if needed..." -ForegroundColor Green
        ollama pull mistral:7b 2>$null
    }
} catch {
    Write-Host "Ollama not available - will use fallback heuristic" -ForegroundColor Yellow
}



# Run selected mode
if ($Mode -eq "ui") {
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "🧙 Weekend Wizard - Web UI Mode" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "API Server: http://localhost:8080/api" -ForegroundColor Green
    Write-Host "Web UI:     http://localhost:8080/ui" -ForegroundColor Green
    Write-Host "`nPress Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host "========================================`n" -ForegroundColor Cyan
    python .\api_server.py .\server_fun.py
} else {
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "🧙 Weekend Wizard - CLI Mode" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Type /help for commands" -ForegroundColor Yellow
    Write-Host "Type 'exit' to quit" -ForegroundColor Yellow
    Write-Host "========================================`n" -ForegroundColor Cyan
    python .\agent_fun.py .\server_fun.py
}

