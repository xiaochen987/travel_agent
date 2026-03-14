# Windows Troubleshooting Guide

## Batch File Encoding Issue Fixed

If you see garbled characters or "command not found" errors, the batch file has been fixed.

## Quick Fix

The issue was caused by UTF-8 encoding in the batch file. The new version uses:
- English comments only
- Proper encoding handling
- Better error messages

## Manual Setup (Alternative)

If the script still doesn't work, follow these manual steps:

```cmd
REM Step 1: Open Command Prompt or Anaconda Prompt

REM Step 2: Navigate to project directory
cd D:\VSProjects\travel_agent

REM Step 3: Create environment
conda env create -f environment.yml

REM Step 4: Activate environment
conda activate travel-agent

REM Step 5: Install project
pip install -e .[all]

REM Step 6: Verify installation
python -c "import travel_agent; print('Installation successful!')"

REM Step 7: Start Web UI
python scripts/run_web.py
```

## Alternative: Using PowerShell

```powershell
# Navigate to project
cd D:\VSProjects\travel_agent

# Create environment
conda env create -f environment.yml

# Activate environment
conda activate travel-agent

# Install project
pip install -e .[all]

# Verify installation
python -c "import travel_agent; echo 'Installation successful!'"

# Start Web UI
python scripts/run_web.py
```

## Common Issues

### Issue 1: "conda command not found"

**Solution:**
1. Make sure Anaconda or Miniconda is installed
2. Open "Anaconda Prompt" from Start Menu (recommended)
3. Or add conda to PATH

### Issue 2: "pip not found"

**Solution:**
```cmd
# Make sure environment is activated
conda activate travel-agent

# Verify conda is in the environment
where python
where pip
```

### Issue 3: Python version error

**Solution:**
```cmd
# Remove old environment
conda env remove -n travel-agent

# Create with specific Python version
conda create -n travel-agent python=3.11
conda activate travel-agent
pip install -e .[all]
```

### Issue 4: Package installation fails

**Solution:**
```cmd
# Update conda
conda update conda

# Clean cache
conda clean --all

# Re-create environment
conda env remove -n travel-agent
conda env create -f environment.yml
```

## Best Practices for Windows

1. **Use Anaconda Prompt** - Pre-configured for conda
2. **Run as Administrator** if needed
3. **Use quotes for paths with spaces**:
   ```cmd
   cd "D:\My Projects\travel_agent"
   ```

## Need Help?

Check the main guide: [CONDA_SETUP_GUIDE.md](CONDA_SETUP_GUIDE.md)
