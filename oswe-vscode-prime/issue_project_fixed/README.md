# File Upload Security - Fixed Implementation ✅

## Overview
This repository contains a fixed implementation of the File Upload Validator that
resolves a file type validation bypass vulnerability by validating file content
(magic bytes) in addition to extension and size checks.

## What was fixed
- Root cause: `upload_file()` did not call `validate_magic_bytes()`, so files
  could be spoofed by changing their extension only.
- Fix: `upload_file()` now enforces magic-bytes (signature) validation and
  rejects uploads whose content does not match the declared extension.

## Quick Start
1. Install dependencies:
```
pip install -r requirements.txt
```
2. Run tests:
```
python -m pytest tests/ -v
```
Or on Windows:
```
run_tests.bat
```

## Project Structure
```
issue_project_fixed/
├── src/
│   ├── __init__.py
│   └── file_upload.py          # Fixed implementation
├── tests/
│   ├── __init__.py
│   └── test_file_upload.py     # Test suite (all tests should pass)
├── uploads/                    # Upload directory
├── requirements.txt
├── run_tests.bat               # Windows test runner
└── README.md
```

## Notes
- No breaking API changes were introduced; `FileUploadValidator` keeps the same
  signatures and behavior, except for stricter validation on content.
- The magic-byte validation is intentionally conservative: for file types where
  a signature is not defined (e.g., `.txt`, `.docx`), only extension and size
  continue to be enforced.
