# PowerShell Automated Installation Script
# Travel Planning Agent Project

Write-Host "========================================"  -ForegroundColor Cyan
Write-Host "Travel Planning Agent - Auto Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if conda is available
$condaPath = Get-Command conda -ErrorAction SilentlyContinue

if (-not $condaPath) {
    Write-Host "[ERROR] conda not found in PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please add conda to your environment variables first:"
    Write-Host "1. Open Anaconda Prompt"
    Write-Host "2. Run: conda init"
    Write-Host "3. Close and reopen PowerShell"
    Write-Host "4. Run this script again"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "[OK] Conda found at: $($condaPath.Source)" -ForegroundColor Green
Write-Host ""

# Change to project directory
Set-Location D:\VSProjects\travel_agent
Write-Host "[OK] Current directory: $PWD" -ForegroundColor Green
Write-Host ""

# Check if environment.yml exists
if (-not (Test-Path environment.yml)) {
    Write-Host "[ERROR] environment.yml not found" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Step 1: Create environment
Write-Host "[*] Step 1/5: Creating conda environment..." -ForegroundColor Yellow
Write-Host "This may take 3-5 minutes..." -ForegroundColor Gray
Write-Host ""

$envCreateResult = conda env create -f environment.yml

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[ERROR] Failed to create environment" -ForegroundColor Red
    Write-Host ""
    Write-Host "Possible solutions:" -ForegroundColor Yellow
    Write-Host "1. Run: conda update conda"
    Write-Host "2. Run: conda clean --all"
    Write-Host "3. Check your internet connection"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[OK] Environment created successfully" -ForegroundColor Green
Write-Host ""

# Step 2: Activate and install
Write-Host "[*] Step 2/5: Activating environment..." -ForegroundColor Yellow
conda activate travel-agent

Write-Host "[OK] Environment activated" -ForegroundColor Green
Write-Host ""

# Step 3: Install project
Write-Host "[*] Step 3/5: Installing project in editable mode..." -ForegroundColor Yellow
Write-Host "This may take 2-5 minutes..." -ForegroundColor Gray
Write-Host ""

pip install -e .[all]

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[ERROR] Failed to install project" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[OK] Project installed successfully" -ForegroundColor Green
Write-Host ""

# Step 4: Verify
Write-Host "[*] Step 4/5: Verifying installation..." -ForegroundColor Yellow
python -c "import travel_agent; Write-Host 'Success!'"

Write-Host ""
Write-Host "[OK] Verification passed" -ForegroundColor Green
Write-Host ""

# Step 5: Show next steps
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Environment: travel-agent" -ForegroundColor White
Write-Host "Python:" -ForegroundColor White
python --version
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To start using the application:" -ForegroundColor White
Write-Host ""
Write-Host "1. Activate environment:" -ForegroundColor Yellow
Write-Host "   conda activate travel-agent" -ForegroundColor White
Write-Host ""
Write-Host "2. Start Web UI:" -ForegroundColor Yellow
Write-Host "   python scripts/run_web.py" -ForegroundColor White
Write-Host ""
Write-Host "3. Or run demo:" -ForegroundColor Yellow
Write-Host "   python -m travel_agent.main run-demo" -ForegroundColor White
Write-Host ""
Write-Host "4. Configure LLM (optional):" -ForegroundColor Yellow
Write-Host "   copy .env.example .env" -ForegroundColor White
Write-Host "   notepad .env" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Read-Host "Press Enter to exit"
