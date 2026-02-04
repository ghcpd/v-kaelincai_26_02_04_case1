@echo off
python -m pytest tests/ -v --tb=short
if %ERRORLEVEL% neq 0 (
    echo Tests failed.
    exit /b %ERRORLEVEL%
)
exit /b 0
