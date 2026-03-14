@echo off
REM Conda Environment Setup Script for Windows
REM Travel Planning Agent Project

chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ========================================
echo Travel Planning Agent - Conda Setup
echo ========================================
echo.

REM Check if conda is installed
where conda >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] conda command not found
    echo Please install Miniconda or Anaconda first:
    echo https://docs.conda.io/en/latest/miniconda.html
    echo.
    pause
    exit /b 1
)

echo [OK] Conda found
echo.

REM Ask user to choose environment type
echo Select environment type:
echo   1. Full environment     - Includes Web UI and LLM support (Recommended)
echo   2. Basic environment    - Core features only
echo.
set /p env_choice="Choose (1 or 2, default: 1): "
if "!env_choice!"=="" set env_choice=1

REM Create environment based on choice
if "!env_choice!"=="2" (
    echo.
    echo [*] Creating basic environment...
    call conda env create -f environment-basic.yml
    set "ENV_NAME=travel-agent-basic"
) else (
    echo.
    echo [*] Creating full environment...
    call conda env create -f environment.yml
    set "ENV_NAME=travel-agent"
)

echo.
echo [*] Verifying environment...
conda info --envs | findstr /C:"!ENV_NAME!" >nul
if %ERRORLEVEL% equ 0 (
    echo [OK] Environment "!ENV_NAME!" created successfully
    echo.
    echo ========================================
    echo Setup Complete!
    echo ========================================
    echo.
    echo Environment Name: !ENV_NAME!
    echo.
    echo Next Steps:
    echo.
    echo 1. Activate environment:
    echo    conda activate !ENV_NAME!
    echo.
    echo 2. Install project (in editable mode):
    echo    pip install -e .[all]
    echo.
    echo 3. (Optional) Configure LLM API keys:
    echo    copy .env.example .env
    echo    notepad .env
    echo.
    echo 4. Start Web UI:
    echo    python scripts/run_web.py
    echo.
    echo 5. Run demo:
    echo    python -m travel_agent.main run-demo
    echo.
    echo ========================================
    echo Quick Start Commands:
    echo ========================================
    echo.
    echo Activate:
    echo   conda activate !ENV_NAME!
    echo.
    echo Verify installation:
    echo   python -c "import travel_agent; print('Ready!')"
    echo.
    echo Start web interface:
    echo   python scripts/run_web.py
    echo.
) else (
    echo.
    echo [ERROR] Environment creation failed
    echo.
    echo Possible solutions:
    echo 1. Check if environment.yml exists
    echo 2. Try: conda update conda
    echo 3. Try: conda clean --all
    echo.
    pause
    exit /b 1
)

echo.
echo Press any key to exit...
pause >nul
endlocal
