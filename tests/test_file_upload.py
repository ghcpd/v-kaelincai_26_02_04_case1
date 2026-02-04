"""
Test Suite for File Upload Security

These tests demonstrate the security vulnerability:
- Test 1: Shows that malicious files with correct extensions pass validation
- Test 2: Shows that magic byte validation works but isn't used
"""
import os
import sys
import unittest
import tempfile
import shutil
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from file_upload import FileUploadValidator


class TestFileUploadSecurity(unittest.TestCase):
    """
    Test file upload security features and vulnerabilities.
    """
    
    def setUp(self):
        """Create a temporary upload directory for each test."""
        self.test_dir = tempfile.mkdtemp()
        self.validator = FileUploadValidator(upload_dir=self.test_dir)
    
    def tearDown(self):
        """Clean up temporary directory."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_legitimate_jpg_upload(self):
        """Test that a legitimate JPG file is accepted."""
        # Valid JPEG magic bytes: FF D8 FF E0
        valid_jpeg = b'\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01\x00' + b'\x00' * 100
        
        success, message, path = self.validator.upload_file("photo.jpg", valid_jpeg)
        
        self.assertTrue(success, "Legitimate JPEG should be accepted")
        self.assertIsNotNone(path)
        self.assertTrue(os.path.exists(path))
    
    def test_legitimate_png_upload(self):
        """Test that a legitimate PNG file is accepted."""
        # Valid PNG magic bytes: 89 50 4E 47
        valid_png = b'\x89\x50\x4E\x47\x0D\x0A\x1A\x0A' + b'\x00' * 100
        
        success, message, path = self.validator.upload_file("image.png", valid_png)
        
        self.assertTrue(success, "Legitimate PNG should be accepted")
        self.assertIsNotNone(path)
        self.assertTrue(os.path.exists(path))
    
    def test_spoofed_python_file_as_jpg_FAILS(self):
        """
        FAILING TEST: Demonstrates the security vulnerability.
        
        A Python script renamed to .jpg is accepted because only the extension
        is checked, not the actual file content (magic bytes).
        
        Expected: File should be REJECTED (magic bytes don't match)
        Actual: File is ACCEPTED (only extension is checked)
        """
        # This is a Python script, not a JPEG!
        malicious_content = b'#!/usr/bin/env python3\nimport os\nos.system("echo MALICIOUS")\n'
        
        success, message, path = self.validator.upload_file("malicious.jpg", malicious_content)
        
        # THIS ASSERTION FAILS - the file is accepted when it shouldn't be!
        self.assertFalse(
            success,
            "File with spoofed extension should be REJECTED, but it's ACCEPTED! "
            "The system only checks extension, not magic bytes."
        )
    
    def test_spoofed_exe_file_as_png_FAILS(self):
        """
        FAILING TEST: Another example of the vulnerability.
        
        An executable file renamed to .png is accepted.
        
        Expected: File should be REJECTED
        Actual: File is ACCEPTED
        """
        # Windows executable magic bytes: MZ
        exe_content = b'MZ\x90\x00' + b'\x00' * 100
        
        success, message, path = self.validator.upload_file("virus.png", exe_content)
        
        # THIS ASSERTION FAILS
        self.assertFalse(
            success,
            "Executable file disguised as PNG should be REJECTED, but it's ACCEPTED!"
        )
    
    def test_magic_bytes_validator_works_correctly(self):
        """
        Test that the magic bytes validator function works correctly.
        
        This shows that the validation logic EXISTS and works,
        but it's not being called by upload_file()!
        """
        # Valid JPEG
        valid_jpeg = b'\xFF\xD8\xFF\xE0\x00\x10JFIF'
        self.assertTrue(
            self.validator.validate_magic_bytes(valid_jpeg, "test.jpg"),
            "Valid JPEG magic bytes should pass validation"
        )
        
        # Invalid JPEG (Python script disguised as JPEG)
        fake_jpeg = b'#!/usr/bin/env python3\n'
        self.assertFalse(
            self.validator.validate_magic_bytes(fake_jpeg, "test.jpg"),
            "Fake JPEG should fail magic bytes validation"
        )
        
        # Valid PNG
        valid_png = b'\x89\x50\x4E\x47\x0D\x0A\x1A\x0A'
        self.assertTrue(
            self.validator.validate_magic_bytes(valid_png, "test.png"),
            "Valid PNG magic bytes should pass validation"
        )
    
    def test_file_size_limit(self):
        """Test that files exceeding size limit are rejected."""
        # File larger than 10MB
        large_file = b'\xFF\xD8\xFF\xE0' + b'\x00' * (11 * 1024 * 1024)
        
        success, message, path = self.validator.upload_file("large.jpg", large_file)
        
        self.assertFalse(success, "Files exceeding size limit should be rejected")
        self.assertIn("too large", message.lower())
    
    def test_invalid_extension_rejected(self):
        """Test that files with invalid extensions are rejected."""
        content = b'Some content'
        
        success, message, path = self.validator.upload_file("script.exe", content)
        
        self.assertFalse(success, "Files with disallowed extensions should be rejected")
        self.assertIn("not allowed", message.lower())
    
    def test_path_traversal_prevented(self):
        """Test that path traversal attacks are prevented."""
        valid_content = b'\xFF\xD8\xFF\xE0' + b'\x00' * 100
        
        # Try path traversal
        success, message, path = self.validator.upload_file(
            "../../etc/passwd.jpg",
            valid_content
        )
        
        # Should succeed but filename should be sanitized
        self.assertTrue(success, "Upload should succeed with sanitized filename")
        # Path should not contain traversal sequences
        self.assertNotIn("..", path)
        self.assertNotIn(os.path.sep + "etc" + os.path.sep, path)
    
    def test_filename_sanitization(self):
        """Test that special characters in filenames are handled."""
        # Test various problematic filenames
        test_cases = [
            ("file<>:?\"|.jpg", "file_______.jpg"),
            ("../../etc/passwd.jpg", "etcpasswd.jpg"),
            ("file\x00name.jpg", "file_name.jpg"),
        ]
        
        for input_name, expected_pattern in test_cases:
            sanitized = self.validator.sanitize_filename(input_name)
            self.assertNotIn("<", sanitized)
            self.assertNotIn(">", sanitized)
            self.assertNotIn("..", sanitized)


class TestSecurityIssueIsolation(unittest.TestCase):
    """
    Isolated tests that clearly demonstrate the security gap.
    """
    
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.validator = FileUploadValidator(upload_dir=self.test_dir)
    
    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_security_gap_extension_only_check(self):
        """
        Clear demonstration: upload_file() doesn't call validate_magic_bytes().
        
        This is a FAILING TEST that proves the vulnerability.
        """
        # Create a text file masquerading as a PDF
        fake_pdf = b'This is just text, not a real PDF file'
        
        # Manual check shows the content is invalid
        is_valid_content = self.validator.validate_magic_bytes(fake_pdf, "document.pdf")
        self.assertFalse(is_valid_content, "Content should fail magic bytes check")
        
        # But upload_file() accepts it anyway!
        success, message, path = self.validator.upload_file("document.pdf", fake_pdf)
        
        # THIS FAILS: The file is accepted despite invalid content
        self.assertFalse(
            success,
            f"SECURITY ISSUE: File with invalid content was accepted!\n"
            f"The validate_magic_bytes() method exists and works, but upload_file() doesn't call it.\n"
            f"Result: {message}"
        )


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
