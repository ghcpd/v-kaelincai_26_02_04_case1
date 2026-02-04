# File Upload Security - Hardening Project

## Overview
This project demonstrates a **Security Hardening** scenario in a file upload system. It intentionally contains a security vulnerability to illustrate the importance of proper file validation.

## Scenario
A document management system that allows users to upload files (images, PDFs, documents) but has a critical security gap: **it only validates file extensions, not actual file content**.

## The Security Issue

### Problem Type: **File Type Validation Bypass**

**What's Wrong:**
- The system has a `validate_magic_bytes()` method that correctly checks file signatures
- However, `upload_file()` method **does NOT call** this validation
- Only the file extension is checked, allowing attackers to upload malicious files by simply renaming them

**Attack Scenario:**
1. Attacker creates a malicious Python script: `malware.py`
2. Renames it to `malware.jpg`
3. System accepts it because `.jpg` is in the whitelist
4. Malicious file is now stored on the server

### Expected vs Actual Behavior

| Scenario | Expected | Actual | Result |
|----------|----------|--------|--------|
| Upload legitimate.jpg with JPEG magic bytes | ✅ Accept | ✅ Accept | PASS |
| Upload malware.py renamed to malware.jpg | ❌ Reject | ✅ Accept | **FAIL** |
| Upload virus.exe renamed to virus.png | ❌ Reject | ✅ Accept | **FAIL** |

## Project Structure

```
issue_project/
├── src/
│   ├── __init__.py
│   └── file_upload.py          # Core upload handler (contains the issue)
├── tests/
│   ├── __init__.py
│   └── test_file_upload.py     # Test suite (3 tests FAIL due to issue)
├── uploads/                     # Upload directory (created at runtime)
├── requirements.txt             # Dependencies
├── run_tests.bat               # Windows test runner script
├── README.md                   # This file
└── KNOWN_ISSUE.md              # Detailed issue analysis
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Windows 11 (or any Windows with PowerShell)

### Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run tests:**
```bash
python -m pytest tests/ -v
```

Or use the provided script:
```bash
run_tests.bat
```

## Running Tests

### Using pytest (Recommended)
```bash
# Run all tests with verbose output
python -m pytest tests/ -v

# Run with coverage report
python -m pytest tests/ -v --cov=src --cov-report=html

# Run specific test
python -m pytest tests/test_file_upload.py::TestFileUploadSecurity::test_spoofed_python_file_as_jpg_FAILS -v
```

### Using unittest
```bash
python -m unittest tests.test_file_upload -v
```

## Test Results

### Expected Test Outcomes

✅ **PASSING TESTS (7):**
- `test_legitimate_jpg_upload` - Valid JPEG files are accepted
- `test_legitimate_png_upload` - Valid PNG files are accepted
- `test_magic_bytes_validator_works_correctly` - Magic byte validation logic works
- `test_file_size_limit` - Files exceeding size limit are rejected
- `test_invalid_extension_rejected` - Invalid extensions are blocked
- `test_path_traversal_prevented` - Path traversal attacks are blocked
- `test_filename_sanitization` - Special characters are sanitized

❌ **FAILING TESTS (3) - These demonstrate the vulnerability:**
- `test_spoofed_python_file_as_jpg_FAILS` - Python script disguised as JPG
- `test_spoofed_exe_file_as_png_FAILS` - Executable disguised as PNG
- `test_security_gap_extension_only_check` - Proves magic bytes aren't checked

## Security Features Implemented

✅ **Working Security Measures:**
- File extension whitelist
- File size limits (10MB max)
- Filename sanitization
- Path traversal prevention
- Special character filtering
- Unique filename generation (prevents overwrites)

❌ **Missing Security Measure (THE BUG):**
- Magic bytes validation exists but is not invoked

## The Bug Location

**File:** [src/file_upload.py](src/file_upload.py#L93)

**Method:** `upload_file()` (lines 93-140)

**Issue:** Line ~115 should call `validate_magic_bytes()` but doesn't

```python
# Current code (VULNERABLE):
def upload_file(self, filename: str, file_content: bytes):
    # ... sanitization ...
    if not self.validate_extension(safe_filename):  # Only checks extension!
        return False, "File type not allowed", None
    # Missing: if not self.validate_magic_bytes(file_content, safe_filename):
    #              return False, "Invalid file content", None
```

## How to Reproduce the Issue

1. Run the test suite:
   ```bash
   python -m pytest tests/ -v
   ```

2. Observe 3 failing tests related to spoofed file uploads

3. Create a malicious file manually:
   ```python
   from src.file_upload import FileUploadValidator
   
   validator = FileUploadValidator()
   malicious = b'#!/usr/bin/env python3\nprint("malware")'
   success, msg, path = validator.upload_file("harmless.jpg", malicious)
   print(f"Accepted: {success}")  # Prints: Accepted: True (BAD!)
   ```

## Fix Strategy

See [KNOWN_ISSUE.md](KNOWN_ISSUE.md) for detailed fix approach.

**Quick fix:** Add magic bytes validation to `upload_file()` method:
```python
# Add after line ~108 (extension validation)
if not self.validate_magic_bytes(file_content, safe_filename):
    return False, "File content doesn't match extension", None
```

## Technologies Used
- Python 3.8+
- pytest (testing framework)
- Standard library only (no external dependencies for core functionality)

## License
MIT License - Educational purposes

## Author
Created for Security Hardening demonstration
