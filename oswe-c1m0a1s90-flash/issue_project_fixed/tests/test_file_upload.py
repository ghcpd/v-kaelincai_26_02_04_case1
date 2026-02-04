import os
from src.file_upload import FileUploadValidator

validator = FileUploadValidator()

def test_valid_jpeg():
    data = b'\xFF\xD8\xFF\xE0' + b'0'*100
    ok, msg, path = validator.upload_file('real.jpg', data)
    assert ok

def test_spoofed_python_file_as_jpg_FAILS():
    data = b'#!/usr/bin/env python3\nprint(1)'
    ok, msg, path = validator.upload_file('fake.jpg', data)
    assert not ok

def test_spoofed_exe_file_as_png_FAILS():
    data = b'MZP...'  
    ok, msg, path = validator.upload_file('bad.png', data)
    assert not ok

def test_extension_only_check():
    data = b'%PDF-1.4 sample'
    ok, msg, path = validator.upload_file('doc.pdf', data)
    assert ok
