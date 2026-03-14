@echo off
REM Automated Conda Environment Setup and Installation
REM Travel Planning Agent Project

echo ========================================
echo Travel Planning Agent - Auto Setup
echo ========================================
echo.

REM Check if conda is available
where conda >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] conda not found in PATH
    echo Please add conda to your environment variables first
    echo.
    echo Steps:
    echo 1. Open Anaconda Prompt
    echo 2. Run: conda init
    echo 3. Close and reopen command prompt
    echo 4. Run this script again
    pause
    exit /b 1
)

echo [OK] Conda found
echo.

REM Change to project directory
cd /d D:\VSProjects\travel_agent
echo [OK] Current directory: %CD%
echo.

REM Check if environment.yml exists
if not exist environment.yml (
    echo [ERROR] environment.yml not found
    echo Please make sure you are in the project directory
    pause
    exit /b 1
)

echo [*] Step 1/5: Creating conda environment...
echo This may take 3-5 minutes...
echo.
call conda env create -f environment.yml

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Failed to create environment
    echo.
    echo Possible solutions:
    echo 1. Run: conda update conda
    echo 2. Run: conda clean --all
    echo 3. Check your internet connection
    pause
    exit /b 1
)

echo.
echo [OK] Environment created successfully
echo.

REM Activate the environment
echo [*] Step 2/5: Activating environment...
call conda activate travel-agent

echo [OK] Environment activated
echo.

REM Install the project
echo [*] Step 3/5: Installing project in editable mode...
echo This may take 2-5 minutes...
echo.
call pip install -e .[all]

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Failed to install project
    pause
    exit /b 1
)

echo.
echo [OK] Project installed successfully
echo.

REM Verify installation
echo [*] Step 4/5: Verifying installation...
python -c "import travel_agent; print('Success!')"

if %ERRORLEVEL% neq 0 (
    echo.
    echo [WARNING] Verification failed, but installation may be OK
) else (
    echo.
    echo [OK] Verification passed
)

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Environment: travel-agent
echo Python:
python --version
echo.
echo ========================================
echo Next Steps:
echo ========================================
echo.
echo To start using the application:
echo.
echo 1. Activate environment:
echo    conda activate travel-agent
echo.
echo 2. Start Web UI:
echo    python scripts/run_web.py
echo.
echo 3. Or run demo:
echo    python -m travel_agent.main run-demo
echo.
echo 4. Configure LLM (optional):
echo    copy .env.example .env
echo    notepad .env
echo.
echo ========================================
echo.

pause
