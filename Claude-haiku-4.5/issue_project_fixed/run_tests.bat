@echo off
REM File Upload Security Test Runner - FIXED VERSION
REM This script sets up the environment and runs tests

echo ========================================
echo File Upload Security - Test Runner (FIXED)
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
echo EXPECTED RESULTS (FIXED VERSION):
echo   - ALL 10 tests should PASS
echo   - Including the 3 security validation tests
echo.
echo The security vulnerability has been fixed:
echo   - File content (magic bytes) is now validated
echo   - Files with spoofed extensions are correctly REJECTED
echo   - Legitimate files with proper content are ACCEPTED
echo.
echo See SOLUTION.md for details on the fix.
echo ========================================
echo.

pause
