from PyPDF2 import PdfReader
from typing import List, Dict
import logging
import os

logger = logging.getLogger(__name__)

class PDFLoader:
    def load(self, file_path: str) -> List[Dict[str, any]]:
        """
        Load PDF file and extract text with page numbers.

        Returns:
            List of dicts with 'text' and 'page' keys

        Raises:
            ValueError: If PDF is corrupted, encrypted, or cannot be read
            OSError: If file cannot be accessed
            ImportError: If PyPDF2 is not installed
        """
        try:
            # Check if file is accessible
            if not os.path.exists(file_path):
                raise OSError(f"File not found: {file_path}")

            reader = PdfReader(file_path)

            # Check if PDF is encrypted
            if reader.is_encrypted:
                raise ValueError("PDF is encrypted and cannot be read")

            pages = []
            total_pages = len(reader.pages)

            for page_num, page in enumerate(reader.pages, start=1):
                try:
                    text = page.extract_text()
                    if text and text.strip():
                        # Extract additional page metadata if available
                        page_metadata = {
                            'text': text.strip(),
                            'page': page_num,
                            'page_size': {
                                'width': float(page.mediabox.width) if hasattr(page.mediabox, 'width') else None,
                                'height': float(page.mediabox.height) if hasattr(page.mediabox, 'height') else None
                            }
                        }

                        # Check for rotation
                        try:
                            rotation = page.get('/Rotate', 0)
                            if rotation != 0:
                                page_metadata['rotation'] = rotation
                        except (AttributeError, KeyError):
                            pass  # Rotation attribute not available

                        pages.append(page_metadata)
                    else:
                        logger.warning(f"Page {page_num} of {file_path} contains no extractable text")
                except Exception as page_error:
                    logger.warning(f"Error extracting text from page {page_num} of {file_path}: {page_error}")
                    # Continue with other pages

            if not pages:
                raise ValueError(f"No extractable text found in PDF: {file_path}")

            logger.info(f"Loaded PDF with {len(pages)}/{total_pages} pages from {file_path}")
            return pages

        except FileNotFoundError as e:
            logger.error(f"File not found: {file_path}")
            raise OSError(f"File not found: {file_path}") from e
        except PermissionError as e:
            logger.error(f"Permission denied: {file_path}")
            raise OSError(f"Permission denied: {file_path}") from e
        except ValueError as e:
            # Re-raise validation errors
            logger.error(f"PDF validation error: {file_path} - {e}")
            raise
        except ImportError as e:
            logger.error(f"Missing PyPDF2 dependency: {e}")
            raise ImportError("PyPDF2 is required for PDF processing") from e
        except Exception as e:
            logger.error(f"Unexpected error loading PDF {file_path}: {e}")
            raise ValueError(f"Failed to load PDF: {str(e)}") from e
