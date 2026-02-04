@echo off
REM Run tests for issue_project_fixed
python -m pytest tests/ -v --tb=short
if %ERRORLEVEL% NEQ 0 (
    echo TESTS FAILED
    exit /b %ERRORLEVEL%
)
echo ALL TESTS PASSED
