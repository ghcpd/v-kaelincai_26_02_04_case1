"""
File Upload Handler with Security Validation

FIXED: This implementation now validates both file extensions AND actual file 
content (magic bytes). The validate_magic_bytes() method is now called during 
upload validation to prevent file type spoofing attacks.
"""
import os
import re
from pathlib import Path
from typing import Tuple, Optional
import hashlib


class FileUploadValidator:
    """
    Validates uploaded files before saving them.
    
    Security features:
    - File extension whitelist
    - File size limits
    - Filename sanitization
    - Path traversal prevention
    - File content validation (magic bytes verification)
    """
    
    # Allowed file extensions (whitelist)
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.pdf', '.txt', '.docx'}
    
    # Maximum file size: 10MB
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    # Maximum filename length
    MAX_FILENAME_LENGTH = 255
    
    def __init__(self, upload_dir: str = "uploads"):
        """
        Initialize the validator.
        
        Args:
            upload_dir: Directory where uploaded files will be stored
        """
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(exist_ok=True)
    
    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize the filename to prevent security issues.
        
        Removes:
        - Path traversal sequences (../, ..\\)
        - Special characters that could cause issues
        - Leading/trailing whitespace and dots
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename
        """
        # Remove path traversal attempts
        filename = filename.replace('../', '').replace('..\\', '')
        
        # Remove special characters (keep alphanumeric, dash, underscore, dot)
        filename = re.sub(r'[^\w\-.]', '_', filename)
        
        # Remove leading/trailing dots and whitespace
        filename = filename.strip('. ')
        
        # Limit length
        if len(filename) > self.MAX_FILENAME_LENGTH:
            # Keep the extension
            name, ext = os.path.splitext(filename)
            name = name[:self.MAX_FILENAME_LENGTH - len(ext)]
            filename = name + ext
        
        return filename
    
    def validate_extension(self, filename: str) -> bool:
        """
        Validate file extension against whitelist.
        
        Args:
            filename: File name to validate
            
        Returns:
            True if extension is allowed, False otherwise
        """
        ext = Path(filename).suffix.lower()
        return ext in self.ALLOWED_EXTENSIONS
    
    def validate_file_size(self, file_content: bytes) -> bool:
        """
        Validate that file size is within limits.
        
        Args:
            file_content: File content as bytes
            
        Returns:
            True if size is acceptable, False otherwise
        """
        return len(file_content) <= self.MAX_FILE_SIZE
    
    def validate_magic_bytes(self, file_content: bytes, filename: str) -> bool:
        """
        Validate file content by checking magic bytes (file signature).
        
        This method ensures that the actual file content matches the declared
        file type, preventing attackers from uploading malicious files with
        spoofed extensions (e.g., a Python script renamed to .jpg).
        
        Args:
            file_content: File content as bytes
            filename: File name (to determine expected type)
            
        Returns:
            True if magic bytes match the file extension, False otherwise
        """
        if len(file_content) < 4:
            return False
        
        # Magic bytes for common file types
        magic_bytes_map = {
            '.jpg': [b'\xFF\xD8\xFF\xE0', b'\xFF\xD8\xFF\xE1', b'\xFF\xD8\xFF\xDB'],
            '.jpeg': [b'\xFF\xD8\xFF\xE0', b'\xFF\xD8\xFF\xE1', b'\xFF\xD8\xFF\xDB'],
            '.png': [b'\x89\x50\x4E\x47'],
            '.gif': [b'\x47\x49\x46\x38'],
            '.pdf': [b'\x25\x50\x44\x46'],
        }
        
        ext = Path(filename).suffix.lower()
        if ext not in magic_bytes_map:
            # For extensions we don't have magic bytes for, skip this check
            return True
        
        expected_signatures = magic_bytes_map[ext]
        for signature in expected_signatures:
            if file_content.startswith(signature):
                return True
        
        return False
    
    def upload_file(self, filename: str, file_content: bytes) -> Tuple[bool, str, Optional[str]]:
        """
        Upload and save a file after validation.
        
        FIXED: Now calls validate_magic_bytes() to verify file content matches
        the declared file type. This prevents file type spoofing attacks where
        malicious files are renamed with allowed extensions.
        
        Args:
            filename: Original filename
            file_content: File content as bytes
            
        Returns:
            Tuple of (success: bool, message: str, saved_path: Optional[str])
        """
        # Sanitize filename
        safe_filename = self.sanitize_filename(filename)
        
        if not safe_filename:
            return False, "Invalid filename", None
        
        # Validate extension
        if not self.validate_extension(safe_filename):
            return False, f"File type not allowed. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}", None
        
        # Validate file size
        if not self.validate_file_size(file_content):
            return False, f"File too large. Maximum size: {self.MAX_FILE_SIZE} bytes", None
        
        # SECURITY FIX: Now validate the actual file content (magic bytes)
        # This ensures that the file content matches the declared file type
        if not self.validate_magic_bytes(file_content, safe_filename):
            return False, "File content does not match the declared file type. The file may be corrupted or falsely named.", None
        
        # Generate unique filename to prevent overwrites
        file_hash = hashlib.md5(file_content).hexdigest()[:8]
        name, ext = os.path.splitext(safe_filename)
        unique_filename = f"{name}_{file_hash}{ext}"
        
        # Save file
        save_path = self.upload_dir / unique_filename
        
        try:
            with open(save_path, 'wb') as f:
                f.write(file_content)
            return True, "File uploaded successfully", str(save_path)
        except Exception as e:
            return False, f"Failed to save file: {str(e)}", None
    
    def get_uploaded_files(self) -> list:
        """
        Get list of uploaded files.
        
        Returns:
            List of uploaded file paths
        """
        if not self.upload_dir.exists():
            return []
        return [str(f) for f in self.upload_dir.iterdir() if f.is_file()]
