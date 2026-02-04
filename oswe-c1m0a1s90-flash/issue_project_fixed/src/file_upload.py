import os
import uuid
from pathlib import Path

ALLOWED_EXT = {'.jpg': b'\xFF\xD8\xFF', '.jpeg': b'\xFF\xD8\xFF', '.png': b'\x89PNG', '.pdf': b'%PDF'}
MAX_SIZE = 5 * 1024 * 1024

class FileUploadValidator:
    def __init__(self, upload_dir=None):
        self.upload_dir = Path(upload_dir or Path(__file__).parent.parent / 'uploads')
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def _sanitize_name(self, filename):
        return os.path.basename(filename)

    def _check_extension(self, filename):
        return Path(filename).suffix.lower() in ALLOWED_EXT

    def _check_magic(self, data, extension):
        sig = ALLOWED_EXT.get(extension)
        if not sig:
            return False
        return data.startswith(sig)

    def upload_file(self, filename, data):
        name = self._sanitize_name(filename)
        ext = Path(name).suffix.lower()
        if not self._check_extension(name):
            return False, 'Extension not allowed', None
        if len(data) == 0 or len(data) > MAX_SIZE:
            return False, 'Invalid size', None
        if not self._check_magic(data, ext):
            return False, 'File content does not match extension', None
        save_name = f"{uuid.uuid4().hex}{ext}"
        path = self.upload_dir / save_name
        with open(path, 'wb') as f:
            f.write(data)
        return True, 'OK', str(path)
