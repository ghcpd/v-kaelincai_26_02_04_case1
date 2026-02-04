import os
import sys
import shutil
import tempfile
# Ensure project src package is importable when running tests
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.file_upload import FileUploadValidator

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')


def setup_function():
    # Ensure uploads directory is clean before each test
    if os.path.exists(UPLOAD_DIR):
        shutil.rmtree(UPLOAD_DIR)
    os.makedirs(UPLOAD_DIR, exist_ok=True)


def teardown_function():
    if os.path.exists(UPLOAD_DIR):
        shutil.rmtree(UPLOAD_DIR)


def test_valid_jpeg_is_accepted():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    # Minimal JPEG magic bytes + padding
    jpeg = b'\xFF\xD8\xFF\xE0' + b'\x00' * 100
    success, msg, path = validator.upload_file('photo.jpg', jpeg)
    assert success is True
    assert os.path.exists(path)


def test_spoofed_python_file_as_jpg_FAILS():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    malicious = b"#!/usr/bin/env python3\nprint('malicious')\n"
    success, msg, path = validator.upload_file('innocent.jpg', malicious)
    assert success is False
    assert 'magic' in msg.lower()


def test_spoofed_exe_file_as_png_FAILS():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    # Simulated PE header for .exe (MZ)
    exe = b'MZ' + b'\x00' * 100
    success, msg, path = validator.upload_file('icon.png', exe)
    assert success is False
    assert 'magic' in msg.lower()


def test_security_gap_extension_only_check():
    # Ensure that relying on extension only would pass; our validator must reject
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    # Script with .jpg extension
    malicious = b"#!/usr/bin/env python3\nprint('malicious')\n"
    # If extension-only check were used it would accept; we assert it's rejected
    success, msg, _ = validator.upload_file('bad.jpg', malicious)
    assert success is False


def test_png_is_accepted():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    png = b'\x89PNG\r\n\x1a\n' + b'\x00' * 50
    success, msg, path = validator.upload_file('pic.png', png)
    assert success is True
    assert os.path.exists(path)


def test_pdf_is_accepted():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    pdf = b'%PDF-1.4\n' + b'0' * 20
    success, msg, path = validator.upload_file('doc.pdf', pdf)
    assert success is True
    assert os.path.exists(path)


def test_empty_file_rejected():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    success, msg, path = validator.upload_file('empty.jpg', b'')
    assert success is False
    assert 'empty' in msg.lower()


def test_file_size_limit_enforced():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR, max_size=1024)
    big = b'\xFF\xD8\xFF' + b'0' * 2000
    success, msg, path = validator.upload_file('big.jpg', big)
    assert success is False
    assert 'exceed' in msg.lower()


def test_filename_sanitization_and_prevent_traversal():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    jpeg = b'\xFF\xD8\xFF\xE0' + b'\x00' * 10
    success, msg, path = validator.upload_file('../etc/passwd.jpg', jpeg)
    assert success is True
    # Saved path should be inside upload_dir
    assert os.path.commonpath([os.path.abspath(path), os.path.abspath(UPLOAD_DIR)]) == os.path.abspath(UPLOAD_DIR)


def test_unallowed_extension_rejected():
    validator = FileUploadValidator(upload_dir=UPLOAD_DIR)
    data = b'RandomData'
    success, msg, path = validator.upload_file('file.exe', data)
    assert success is False
    assert 'not allowed' in msg.lower()
