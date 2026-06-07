from docx import Document
from typing import List, Dict
import logging
import os

logger = logging.getLogger(__name__)

class DOCXLoader:
    def load(self, file_path: str) -> List[Dict[str, any]]:
        """
        Load DOCX file and extract text.

        Returns:
            List with single dict containing 'text' and 'page' (set to 1 for DOCX)

        Raises:
            ValueError: If DOCX is corrupted or cannot be read
            OSError: If file cannot be accessed
            ImportError: If python-docx is not installed
        """
        try:
            # Check if file is accessible
            if not os.path.exists(file_path):
                raise OSError(f"File not found: {file_path}")

            doc = Document(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            text = '\n'.join(paragraphs)

            if not text.strip():
                raise ValueError(f"No extractable text found in DOCX: {file_path}")

            logger.info(f"Loaded DOCX with {len(paragraphs)} paragraphs from {file_path}")

            return [{
                'text': text,
                'page': 1
            }]

        except FileNotFoundError as e:
            logger.error(f"File not found: {file_path}")
            raise OSError(f"File not found: {file_path}") from e
        except PermissionError as e:
            logger.error(f"Permission denied: {file_path}")
            raise OSError(f"Permission denied: {file_path}") from e
        except ValueError as e:
            # Re-raise validation errors
            logger.error(f"DOCX validation error: {file_path} - {e}")
            raise
        except ImportError as e:
            logger.error(f"Missing python-docx dependency: {e}")
            raise ImportError("python-docx is required for DOCX processing") from e
        except Exception as e:
            logger.error(f"Unexpected error loading DOCX {file_path}: {e}")
            raise ValueError(f"Failed to load DOCX: {str(e)}") from e
