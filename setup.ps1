# Smart Insurance Claim Automation System - Windows Setup Script

Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  SMART INSURANCE CLAIM AUTOMATION SYSTEM - SETUP" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Check Docker
Write-Host "Checking Docker..." -ForegroundColor Yellow
if (Get-Command docker -ErrorAction SilentlyContinue) {
    Write-Host "✓ Docker is installed" -ForegroundColor Green
    docker --version
} else {
    Write-Host "✗ Docker is not installed" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from https://www.docker.com/products/docker-desktop/" -ForegroundColor Yellow
    exit 1
}

# Check Python
Write-Host "`nChecking Python..." -ForegroundColor Yellow
if (Get-Command python -ErrorAction SilentlyContinue) {
    Write-Host "✓ Python is installed" -ForegroundColor Green
    python --version
} else {
    Write-Host "⚠ Python is not installed (optional for local development)" -ForegroundColor Yellow
}

# Check Node.js
Write-Host "`nChecking Node.js..." -ForegroundColor Yellow
if (Get-Command node -ErrorAction SilentlyContinue) {
    Write-Host "✓ Node.js is installed" -ForegroundColor Green
    node --version
} else {
    Write-Host "⚠ Node.js is not installed (optional for local development)" -ForegroundColor Yellow
}

Write-Host "`n================================================================" -ForegroundColor Cyan
Write-Host "✓ Setup Complete!" -ForegroundColor Green
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "`nNext Steps:" -ForegroundColor Yellow
Write-Host "1. Start Docker Desktop" -ForegroundColor White
Write-Host "2. Run: docker-compose up -d" -ForegroundColor White
Write-Host "3. Run: docker exec -it insurance_backend python seed_data.py" -ForegroundColor White
Write-Host "4. Open: http://localhost:3000" -ForegroundColor White
Write-Host "`nLogin with:" -ForegroundColor Yellow
Write-Host "Email: demo@example.com" -ForegroundColor White
Write-Host "Password: demo123" -ForegroundColor White