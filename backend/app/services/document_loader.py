from app.services.loaders.pdf_loader import PDFLoader
from app.services.loaders.docx_loader import DOCXLoader
from app.services.loaders.text_loader import TextLoader
from app.services.loaders.csv_loader import CSVLoader
from typing import List, Dict
import os
import logging
from typing import List, Dict, Tuple
import mimetypes

logger = logging.getLogger(__name__)

SUPPORTED_FORMATS = {
    '.pdf': PDFLoader,
    '.docx': DOCXLoader,
    '.txt': TextLoader,
    '.md': TextLoader,
    '.csv': CSVLoader
}

# Maximum file size in bytes (50MB)
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024

# MIME type validation
VALID_MIME_TYPES = {
    'application/pdf': '.pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
    'text/plain': '.txt',
    'text/markdown': '.md',
    'text/csv': '.csv',
    'application/csv': '.csv'
}

class DocumentLoader:
    def __init__(self):
        self.loaders = {
            ext: loader_class() for ext, loader_class in SUPPORTED_FORMATS.items()
        }

    def is_supported(self, filename: str) -> bool:
        """Check if file format is supported."""
        ext = os.path.splitext(filename)[1].lower()
        return ext in SUPPORTED_FORMATS

    def validate_file(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate file before processing.

        Args:
            file_path: Path to the file

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if file exists
        if not os.path.exists(file_path):
            return False, f"File not found: {file_path}"

        # Check file size
        try:
            file_size = os.path.getsize(file_path)
            if file_size > MAX_FILE_SIZE_BYTES:
                return False, f"File size {file_size / (1024*1024):.2f}MB exceeds maximum of {MAX_FILE_SIZE_BYTES / (1024*1024)}MB"
        except OSError as e:
            return False, f"Cannot access file size: {str(e)}"

        # Check file extension
        filename = os.path.basename(file_path)
        ext = os.path.splitext(filename)[1].lower()
        if not self.is_supported(filename):
            supported = ', '.join(self.get_supported_formats())
            return False, f"Unsupported file format: {ext}. Supported formats: {supported}"

        # Check MIME type (optional but adds security)
        try:
            mime_type, _ = mimetypes.guess_type(file_path)
            if mime_type and mime_type in VALID_MIME_TYPES:
                expected_ext = VALID_MIME_TYPES[mime_type]
                if ext != expected_ext:
                    logger.warning(f"File extension {ext} doesn't match MIME type {mime_type} (expected {expected_ext})")
        except Exception as e:
            logger.debug(f"MIME type check failed: {e}")

        return True, "File is valid"

    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats."""
        return list(SUPPORTED_FORMATS.keys())

    def get_validation_details(self) -> Dict[str, any]:
        """Get validation configuration details."""
        return {
            "supported_formats": self.get_supported_formats(),
            "max_file_size_mb": MAX_FILE_SIZE_BYTES / (1024 * 1024),
            "valid_mime_types": list(VALID_MIME_TYPES.keys())
        }

    def load(self, file_path: str) -> List[Dict[str, any]]:
        """
        Load document and extract text with metadata.

        Args:
            file_path: Path to the document file

        Returns:
            List of dicts with 'text' and 'page' keys

        Raises:
            ValueError: If file format is not supported or loading fails
            OSError: If file cannot be accessed
            RuntimeError: If file validation fails
        """
        # Validate file before processing
        is_valid, error_message = self.validate_file(file_path)
        if not is_valid:
            logger.error(f"File validation failed: {error_message}")
            raise ValueError(error_message)

        filename = os.path.basename(file_path)
        ext = os.path.splitext(filename)[1].lower()

        try:
            loader = self.loaders[ext]
            pages = loader.load(file_path)

            if not pages:
                error_msg = f"No content extracted from document: {filename}"
                logger.error(error_msg)
                raise ValueError(error_msg)

            logger.info(f"Successfully loaded {filename} with {len(pages)} pages")
            return pages

        except ValueError as e:
            # Re-raise validation errors
            logger.error(f"Validation error loading {filename}: {e}")
            raise
        except OSError as e:
            # File system errors
            error_msg = f"Cannot access file {filename}: {str(e)}"
            logger.error(error_msg)
            raise OSError(error_msg) from e
        except ImportError as e:
            # Missing dependency errors
            error_msg = f"Missing dependency for {ext} files: {str(e)}"
            logger.error(error_msg)
            raise ImportError(error_msg) from e
        except Exception as e:
            # Unexpected errors
            error_msg = f"Unexpected error loading {filename}: {str(e)}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e

document_loader = DocumentLoader()
