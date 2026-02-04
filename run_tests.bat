@echo off
REM File Upload Security Test Runner
REM This script sets up the environment and runs tests

echo ========================================
echo File Upload Security - Test Runner
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
python -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [2/3] Setting up test environment...
if not exist uploads mkdir uploads

echo [3/3] Running tests...
echo.
echo ========================================
echo TEST RESULTS
echo ========================================
echo.

REM Run tests with pytest
python -m pytest tests/ -v --tb=short

echo.
echo ========================================
echo.
echo Expected Results:
echo   - 7 tests should PASS (legitimate files, size limits, etc.)
echo   - 3 tests should FAIL (demonstrating the security vulnerability)
echo.
echo The failing tests show that files with spoofed extensions
echo are accepted when they should be rejected.
echo.
echo See KNOWN_ISSUE.md for details on the vulnerability.
echo ========================================
echo.

pause
