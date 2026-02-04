import os
import re
import uuid
from typing import Tuple, Optional

# Allowed extensions and simple magic bytes signatures
ALLOWED_EXTENSIONS = {
    'jpg': b"\xFF\xD8\xFF",
    'jpeg': b"\xFF\xD8\xFF",
    'png': b"\x89PNG\r\n\x1a\n",
    'gif': b"GIF8",
    'pdf': b"%PDF",
}

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
FILENAME_SAFE = re.compile(r"[^A-Za-z0-9._-]")

class FileUploadValidator:
    """Secure file upload validator.

    Validates by extension, filename safety, size limit, and crucially by
    checking file magic bytes/signature rather than trusting extensions.
    """
    def __init__(self, upload_dir: Optional[str] = None):
        self.upload_dir = upload_dir or os.path.join(os.getcwd(), 'uploads')
        os.makedirs(self.upload_dir, exist_ok=True)

    def _sanitize_filename(self, filename: str) -> str:
        name = os.path.basename(filename)
        name = FILENAME_SAFE.sub('_', name)
        return name

    def _allowed_extension(self, filename: str) -> Optional[str]:
        if '.' not in filename:
            return None
        ext = filename.rsplit('.', 1)[1].lower()
        return ext if ext in ALLOWED_EXTENSIONS else None

    def _check_magic_bytes(self, content: bytes, expected_ext: str) -> bool:
        """Check that content starts with known signature for expected extension."""
        sig = ALLOWED_EXTENSIONS.get(expected_ext)
        if not sig:
            return False
        return content.startswith(sig)

    def upload_file(self, filename: str, content: bytes) -> Tuple[bool, str, Optional[str]]:
        # Basic checks
        if not filename:
            return False, 'Filename is required', None
        safe_name = self._sanitize_filename(filename)

        ext = self._allowed_extension(safe_name)
        if not ext:
            return False, 'Extension not allowed', None

        if len(content) == 0:
            return False, 'File is empty', None
        if len(content) > MAX_FILE_SIZE:
            return False, 'File too large', None

        # Content validation (crucial) - check magic bytes
        if not self._check_magic_bytes(content, ext):
            return False, 'File content does not match extension (possible spoofing)', None

        # Save file with uuid prefix to avoid collisions
        dest_name = f"{uuid.uuid4().hex}_{safe_name}"
        dest_path = os.path.join(self.upload_dir, dest_name)
        with open(dest_path, 'wb') as f:
            f.write(content)

        return True, 'File uploaded', dest_path
