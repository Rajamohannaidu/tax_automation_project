# Tax Automation Project - Windows Setup Script
# PowerShell script to automate virtual environment setup and package installation

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Tax Automation System - Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "Step 1: Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found! Please install Python 3.8+ from python.org" -ForegroundColor Red
    exit 1
}

# Check if we're in the correct directory
if (-not (Test-Path "requirements.txt")) {
    Write-Host "✗ requirements.txt not found!" -ForegroundColor Red
    Write-Host "Please run this script from the tax_automation_project directory" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Step 2: Creating virtual environment..." -ForegroundColor Yellow

# Remove old venv if exists
if (Test-Path "venv") {
    Write-Host "Removing old virtual environment..." -ForegroundColor Gray
    Remove-Item -Recurse -Force venv
}

# Create new virtual environment
python -m venv venv

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to create virtual environment!" -ForegroundColor Red
    exit 1
}

Write-Host "✓ Virtual environment created" -ForegroundColor Green

Write-Host ""
Write-Host "Step 3: Activating virtual environment..." -ForegroundColor Yellow

# Activate virtual environment
& .\venv\Scripts\Activate.ps1

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to activate virtual environment!" -ForegroundColor Red
    Write-Host "You may need to run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Virtual environment activated" -ForegroundColor Green

Write-Host ""
Write-Host "Step 4: Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ pip upgraded successfully" -ForegroundColor Green
} else {
    Write-Host "⚠ Warning: pip upgrade failed, continuing anyway..." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Step 5: Installing required packages..." -ForegroundColor Yellow
Write-Host "This may take 5-10 minutes. Please wait..." -ForegroundColor Gray
Write-Host ""

# Install requirements
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Package installation failed!" -ForegroundColor Red
    Write-Host "Try installing packages manually with: pip install <package-name>" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Step 6: Verifying installation..." -ForegroundColor Yellow

# Test imports
$testScript = @"
import pandas
import numpy
import sklearn
import xgboost
import matplotlib
import seaborn
import streamlit
print('✓ All core packages imported successfully!')
"@

$testScript | python

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Package verification successful" -ForegroundColor Green
} else {
    Write-Host "⚠ Warning: Some packages may not be installed correctly" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To run the project:" -ForegroundColor White
Write-Host "  1. Make sure virtual environment is activated (you should see '(venv)' in prompt)" -ForegroundColor White
Write-Host "  2. Run: python main.py" -ForegroundColor Cyan
Write-Host "  OR" -ForegroundColor White
Write-Host "  3. Run: streamlit run app.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "To activate venv in future sessions:" -ForegroundColor White
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host ""
Write-Host "To deactivate venv:" -ForegroundColor White
Write-Host "  deactivate" -ForegroundColor Cyan
Write-Host ""

# List installed packages
Write-Host "Installed packages:" -ForegroundColor Yellow
pip list --format=columns | Select-Object -First 20

Write-Host ""
Write-Host "Press any key to continue..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
