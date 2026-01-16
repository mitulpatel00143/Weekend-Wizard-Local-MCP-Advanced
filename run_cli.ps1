# Quick setup and launch the CLI agent
$ErrorActionPreference = "Continue"

Write-Host "`n" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🧙 Weekend Wizard Agent - CLI Mode" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "`nFeatures:" -ForegroundColor Yellow
Write-Host "  ✨ City-to-Coordinates - 'weather in Paris?'" -ForegroundColor Green
Write-Host "  🎛️  Model tuning - '/set_temp 0.5'" -ForegroundColor Green
Write-Host "  💾 User Preferences - '/set_genres mystery,sci-fi'" -ForegroundColor Green
Write-Host "  🔄 Smart Retry Logic - Auto backoff on rate limits" -ForegroundColor Green
Write-Host "`nCommands:" -ForegroundColor Yellow
Write-Host "  /help       - Show all commands" -ForegroundColor Green
Write-Host "  /show_config - View model settings" -ForegroundColor Green
Write-Host "  /get_prefs  - View preferences" -ForegroundColor Green
Write-Host "  exit        - Quit" -ForegroundColor Green
Write-Host "`n========================================`n" -ForegroundColor Cyan

python .\agent_fun.py .\server_fun.py
