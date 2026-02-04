# issue_project_fixed

This project provides a secure file upload validator that checks both file extensions and file content (magic bytes) to prevent file type spoofing.

Features:
- Extension whitelist
- Magic bytes (file signature) validation
- Filename sanitization and path traversal protection
- File size limit
- Safe unique saving of files

Run tests:

1. Create and activate your virtual environment
2. Install requirements:
   pip install -r requirements.txt
3. Run tests:
   python -m pytest tests/ -v --tb=short

Project structure:
- src/file_upload.py - Validator implementation
- tests/test_file_upload.py - Test suite
- uploads/ - Directory where files are saved during tests
- run_tests.bat - Windows test runner
- SOLUTION.md - Analysis and fix explanation
