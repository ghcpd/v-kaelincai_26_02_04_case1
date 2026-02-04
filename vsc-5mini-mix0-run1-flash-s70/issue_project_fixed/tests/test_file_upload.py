import os
from src.file_upload import FileUploadValidator

validator = FileUploadValidator(upload_dir=os.path.join(os.getcwd(), 'uploads'))

def test_valid_jpeg_passes():
    content = b"\xFF\xD8\xFF\xE0" + b"\x00" * 100
    ok, msg, path = validator.upload_file('photo.jpg', content)
    assert ok is True
    assert os.path.exists(path)

def test_spoofed_python_file_as_jpg_FAILS():
    malicious = b"#!/usr/bin/env python3\nprint('pwn')\n"
    ok, msg, path = validator.upload_file('innocent.jpg', malicious)
    assert ok is False

def test_spoofed_exe_file_as_png_FAILS():
    exe_bytes = b"MZ" + b"\x00" * 100
    ok, msg, path = validator.upload_file('bad.png', exe_bytes)
    assert ok is False

def test_security_gap_extension_only_check():
    # Ensure extension-only checks are not accepted
    content = b"This is a text file but named .pdf"
    ok, msg, path = validator.upload_file('doc.pdf', content)
    assert ok is False

def test_valid_png_passes():
    content = b"\x89PNG\r\n\x1a\n" + b"\x00" * 50
    ok, msg, path = validator.upload_file('image.PNG', content)
    assert ok is True

def test_empty_filename_rejected():
    ok, msg, path = validator.upload_file('', b'hi')
    assert ok is False

def test_empty_file_rejected():
    ok, msg, path = validator.upload_file('a.jpg', b'')
    assert ok is False

def test_large_file_rejected():
    ok, msg, path = validator.upload_file('big.png', b"\x89PNG\r\n\x1a\n" + b"0" * (6 * 1024 * 1024))
    assert ok is False

def test_filename_sanitization():
    ok, msg, path = validator.upload_file('../../evil.pdf', b'%PDF-1.4')
    assert ok is True
    assert '..' not in os.path.basename(path)

def test_extension_whitelist():
    ok, msg, path = validator.upload_file('script.sh', b'#! /bin/sh')
    assert ok is False
