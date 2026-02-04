import os
import re
import time
import uuid
from typing import Tuple, Optional

# Allowed extensions and their magic byte signatures (prefixes)
MAGIC_BYTES = {
    'jpg': [b'\xFF\xD8\xFF'],
    'jpeg': [b'\xFF\xD8\xFF'],
    'png': [b'\x89PNG\r\n\x1a\n'],
    'gif': [b'GIF87a', b'GIF89a'],
    'pdf': [b'%PDF-'],
}

DEFAULT_MAX_SIZE = 5 * 1024 * 1024  # 5 MB
FILENAME_SANITIZE_REGEX = re.compile(r'[^A-Za-z0-9._-]')


class FileUploadValidator:
    """
    Validates and saves uploaded files with content-based type checking (magic bytes).

    Usage:
        validator = FileUploadValidator(upload_dir='uploads')
        success, msg, path = validator.upload_file('image.jpg', bytes_data)
    """

    def __init__(self, upload_dir: str = None, allowed_extensions: Optional[list] = None, max_size: int = DEFAULT_MAX_SIZE):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.upload_dir = upload_dir or os.path.join(base_dir, '..', 'uploads')
        self.upload_dir = os.path.abspath(self.upload_dir)
        os.makedirs(self.upload_dir, exist_ok=True)
        self.allowed_extensions = allowed_extensions or list(MAGIC_BYTES.keys())
        self.max_size = max_size

    def sanitize_filename(self, filename: str) -> str:
        # Remove any path components
        filename = os.path.basename(filename)
        # Replace unwanted characters
        filename = FILENAME_SANITIZE_REGEX.sub('_', filename)
        # Prevent filenames that are only dots or empty
        if not filename or set(filename) <= set('.'):  # all dots
            filename = f'file_{int(time.time())}'
        return filename

    def _get_extension(self, filename: str) -> str:
        return filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''

    def _matches_magic_bytes(self, ext: str, content: bytes) -> bool:
        signatures = MAGIC_BYTES.get(ext)
        if not signatures:
            return False
        for sig in signatures:
            if content.startswith(sig):
                return True
        return False

    def upload_file(self, filename: str, content: bytes) -> Tuple[bool, str, Optional[str]]:
        """
        Validates and saves an uploaded file.

        Returns: (success: bool, message: str, saved_path: Optional[str])
        """
        # Basic checks
        if content is None:
            return False, 'No content provided', None

        if len(content) == 0:
            return False, 'Empty file', None

        if len(content) > self.max_size:
            return False, f'File exceeds maximum size of {self.max_size} bytes', None

        safe_name = self.sanitize_filename(filename)
        ext = self._get_extension(safe_name)

        # Extension must be in whitelist
        if ext not in self.allowed_extensions:
            return False, f'Extension .{ext} is not allowed', None

        # Content-based check: magic bytes
        if not self._matches_magic_bytes(ext, content):
            return False, 'File content does not match extension (magic bytes mismatch)', None

        # Compose a safe unique filename to avoid collisions
        unique_name = f"{os.path.splitext(safe_name)[0]}_{uuid.uuid4().hex[:8]}.{ext}"
        save_path = os.path.join(self.upload_dir, unique_name)
        try:
            with open(save_path, 'wb') as f:
                f.write(content)
        except Exception as e:
            return False, f'Failed to save file: {e}', None

        return True, 'File uploaded successfully', save_path
