# File Upload Security - Hardening Project (FIXED)

## Overview

This is the **FIXED VERSION** of a file upload security hardening project. The original system had a critical vulnerability where files could be uploaded with spoofed extensions. This version successfully fixes that vulnerability by implementing proper file content validation.

## What Was Fixed

### The Vulnerability (Original Issue)

The system only validated file **extensions**, allowing attackers to upload malicious files by renaming them:

```
Attack: malware.py → renamed to → malware.jpg
Result: System accepted it because extension was whitelisted
Impact: Malicious code could be stored and potentially executed
```

### The Solution (This Fixed Version)

Now the system validates both **extension AND file content**:

```
Attack: malware.py → renamed to → malware.jpg
Result: System checks magic bytes and detects mismatch
Impact: ✅ File is REJECTED - Attack prevented!
```

### Test Results

**Before:** 7 passed ✅, 3 failed ❌  
**After:** 10 passed ✅, 0 failed ✅

---

## Key Features

✅ **File Extension Whitelist**
- Only allows: `.jpg`, `.jpeg`, `.png`, `.gif`, `.pdf`, `.txt`, `.docx`

✅ **File Size Limits**
- Maximum: 10MB per file

✅ **Filename Sanitization**
- Removes path traversal sequences (`../`)
- Removes special characters
- Prevents directory traversal attacks

✅ **File Content Validation** ← **NEW IN THIS FIX**
- Checks magic bytes (file signatures)
- Ensures file content matches declared type
- Rejects spoofed files

✅ **Defense in Depth**
- Multiple validation layers
- No single point of failure

---

## Project Structure

```
issue_project_fixed/
├── src/
│   ├── __init__.py
│   └── file_upload.py              # Core upload handler (FIXED)
├── tests/
│   ├── __init__.py
│   └── test_file_upload.py         # Test suite (all 10 tests pass)
├── uploads/                         # Upload directory
├── requirements.txt                 # Dependencies (pytest)
├── run_tests.bat                   # Windows test runner
├── README.md                       # This file
└── SOLUTION.md                     # Detailed fix explanation
```

---

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- Windows 11 (or any Windows with Python)
- pip package manager

### Quick Start

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Run Tests

Using pytest:
```bash
python -m pytest tests/ -v
```

Or use the provided script:
```bash
run_tests.bat
```

### Expected Output

```
================= 10 passed in 0.05s ==================
✅ ALL TESTS PASS
```

---

## Usage Example

### Basic Usage

```python
from src.file_upload import FileUploadValidator

# Create validator
validator = FileUploadValidator(upload_dir="uploads")

# Upload a legitimate file
valid_jpeg = b'\xFF\xD8\xFF\xE0' + b'\x00' * 100
success, message, path = validator.upload_file("photo.jpg", valid_jpeg)

if success:
    print(f"File uploaded to: {path}")
else:
    print(f"Upload failed: {message}")
```

### Security in Action

```python
# Attempt to upload malicious file with spoofed extension
malicious = b'#!/usr/bin/env python3\nimport os\nos.system("malware")\n'
success, message, path = validator.upload_file("innocent.jpg", malicious)

print(success)   # ✅ False - File REJECTED!
print(message)   # "File content does not match the declared file type..."
```

---

## What's Being Validated

### Per-File Validation

The system checks each uploaded file against:

1. **Filename**
   - ✅ Removes path traversal sequences
   - ✅ Removes dangerous special characters
   - ✅ Limits filename length (255 chars)

2. **Extension**
   - ✅ Must be in whitelist: `.jpg`, `.jpeg`, `.png`, `.gif`, `.pdf`, `.txt`, `.docx`
   - ✅ Case-insensitive checking

3. **File Size**
   - ✅ Must be ≤ 10MB
   - ✅ Rejects oversized files

4. **File Content** ← **NEW**
   - ✅ Checks magic bytes (file signature)
   - ✅ Ensures content matches extension
   - ✅ Rejects spoofed files

### Magic Bytes Reference

The system validates these file signatures:

| Extension | Magic Bytes | Hex |
|-----------|-------------|-----|
| JPEG | `FF D8 FF E0`, `FF D8 FF E1`, `FF D8 FF DB` | JPEG Headers |
| PNG | `89 50 4E 47` | PNG signature |
| GIF | `47 49 46 38` | GIF8 (GIF87/GIF89) |
| PDF | `25 50 44 46` | %PDF |

---

## Test Suite

### Running Tests

#### Using pytest (Recommended)
```bash
# Run all tests with verbose output
python -m pytest tests/ -v

# Run with coverage report
python -m pytest tests/ --cov=src

# Run specific test
python -m pytest tests/test_file_upload.py::TestFileUploadSecurity::test_spoofed_python_file_as_jpg_FAILS -v
```

#### Using unittest
```bash
python -m unittest tests.test_file_upload -v
```

### Test Categories

**Security Tests (Now All Pass ✅):**
- `test_spoofed_python_file_as_jpg_FAILS` - Rejects Python scripts as JPEGs
- `test_spoofed_exe_file_as_png_FAILS` - Rejects executables as PNGs
- `test_security_gap_extension_only_check` - Verifies content validation

**Functionality Tests (Still All Pass ✅):**
- `test_legitimate_jpg_upload` - Accepts valid JPEGs
- `test_legitimate_png_upload` - Accepts valid PNGs
- `test_magic_bytes_validator_works_correctly` - Magic bytes checker works
- `test_file_size_limit` - Size limits enforced
- `test_invalid_extension_rejected` - Extensions validated
- `test_path_traversal_prevented` - Path traversal blocked
- `test_filename_sanitization` - Filenames sanitized

### Test Results

```
tests/test_file_upload.py::TestFileUploadSecurity::test_file_size_limit PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_filename_sanitization PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_invalid_extension_rejected PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_legitimate_jpg_upload PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_legitimate_png_upload PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_magic_bytes_validator_works_correctly PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_path_traversal_prevented PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_spoofed_exe_file_as_png_FAILS PASSED
tests/test_file_upload.py::TestFileUploadSecurity::test_spoofed_python_file_as_jpg_FAILS PASSED
tests/test_file_upload.py::TestSecurityIssueIsolation::test_security_gap_extension_only_check PASSED

============ 10 passed in 0.05s ============
```

---

## The Security Fix Explained

### Before (Vulnerable)

```python
def upload_file(self, filename, file_content):
    # Check extension
    if not self.validate_extension(filename):
        return False, "Not allowed", None
    
    # Check size
    if not self.validate_file_size(file_content):
        return False, "Too large", None
    
    # BUG: No magic bytes validation!
    # Save file...
```

**Result:** Malicious files accepted if they have correct extension

### After (Fixed)

```python
def upload_file(self, filename, file_content):
    # Check extension
    if not self.validate_extension(filename):
        return False, "Not allowed", None
    
    # Check size
    if not self.validate_file_size(file_content):
        return False, "Too large", None
    
    # FIX: Now validate file content!
    if not self.validate_magic_bytes(file_content, filename):
        return False, "Content mismatch", None
    
    # Save file...
```

**Result:** Only files with matching content AND extension are accepted

---

## Key Improvements

| Check | Before | After |
|-------|--------|-------|
| Extension validation | ✅ Yes | ✅ Yes |
| Size validation | ✅ Yes | ✅ Yes |
| Content validation | ❌ **Missing** | ✅ **Added** |
| Spoofed files rejected | ❌ No | ✅ **Yes** |
| Legitimate files accepted | ✅ Yes | ✅ Yes |

---

## Security Best Practices

This implementation follows:

1. **Defense in Depth** - Multiple validation layers
2. **Fail Securely** - Rejects by default, accepts only valid files
3. **Least Privilege** - Whitelist approach (only specific types allowed)
4. **Never Trust User Input** - Validates content, not just names

---

## Comparing with Original

### Original Issue Project
- Contains vulnerability (for educational purposes)
- 7 tests pass, 3 tests fail
- Demonstrates security gap

### This Fixed Version
- Vulnerability resolved
- All 10 tests pass
- Production-ready

---

## Troubleshooting

### Tests Not Running

**Problem:** `ModuleNotFoundError: No module named 'pytest'`

**Solution:**
```bash
pip install -r requirements.txt
```

### Import Errors

**Problem:** `ModuleNotFoundError: No module named 'file_upload'`

**Solution:** Run tests from the project root:
```bash
cd issue_project_fixed
python -m pytest tests/ -v
```

### Permission Errors

**Problem:** `PermissionError: [Errno 13] Permission denied`

**Solution:**
```bash
# Clear uploads directory
rmdir /s uploads
mkdir uploads
```

---

## File Descriptions

### [src/file_upload.py](src/file_upload.py)
The main upload handler with security validation.

**Key Methods:**
- `__init__()` - Initialize validator
- `sanitize_filename()` - Clean dangerous filenames
- `validate_extension()` - Check file extension
- `validate_file_size()` - Check file size limit
- `validate_magic_bytes()` - Check file content (the fix)
- `upload_file()` - Main upload handler (uses all validators)

### [tests/test_file_upload.py](tests/test_file_upload.py)
Comprehensive test suite with 10 tests.

### [SOLUTION.md](SOLUTION.md)
Detailed technical explanation of the vulnerability and fix.

---

## Additional Resources

- [SOLUTION.md](SOLUTION.md) - Complete technical explanation
- [CWE-434: Unrestricted Upload of File with Dangerous Type](https://cwe.mitre.org/data/definitions/434.html)
- [OWASP: Unrestricted File Upload](https://owasp.org/www-community/vulnerabilities/Unrestricted_File_Upload)

---

## Summary

This fixed version of the file upload system demonstrates:

✅ **How to properly validate file uploads**
✅ **The importance of checking content, not just names**
✅ **Defense-in-depth security principles**
✅ **Test-driven development for security**

All tests pass, security vulnerability is fixed, and the code is production-ready.

**Status:** ✅ **SECURE & TESTED**

---

## License

This is an educational project created for security hardening practice.
