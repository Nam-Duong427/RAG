from typing import List, Dict, Optional, Tuple
import os
import logging
from datetime import datetime
import hashlib

from app.services.document_loader import document_loader
from app.services.text_splitter import text_splitter
from app.core.config import settings

logger = logging.getLogger(__name__)

class DocumentProcessor:
    def __init__(self):
        """Initialize document processor with loader and splitter."""
        self.loader = document_loader
        self.splitter = text_splitter

    def process_document(self, file_path: str, collection_name: Optional[str] = None) -> Tuple[List[Dict[str, any]], Dict[str, any]]:
        """
        Process a document: load, split, and extract metadata.

        Args:
            file_path: Path to the document file
            collection_name: Optional collection name for organization

        Returns:
            Tuple of (chunks, document_metadata)
        """
        # Extract basic file metadata
        filename = os.path.basename(file_path)
        file_ext = os.path.splitext(filename)[1].lower()
        file_size = os.path.getsize(file_path)
        file_hash = self._calculate_file_hash(file_path)

        # Determine file type
        file_type = self._get_file_type(file_ext)

        # Create base document metadata
        document_metadata = {
            'filename': filename,
            'file_type': file_type,
            'file_extension': file_ext,
            'file_size_bytes': file_size,
            'file_hash': file_hash,
            'upload_timestamp': datetime.utcnow().isoformat(),
            'collection': collection_name or 'default',
            'processing_config': {
                'chunk_size': settings.chunk_size,
                'chunk_overlap': settings.chunk_overlap
            }
        }

        try:
            # Load document pages
            logger.info(f"Loading document: {filename}")
            pages = self.loader.load(file_path)

            # Update metadata with page information
            document_metadata['total_pages'] = len(pages)
            document_metadata['has_content'] = any(page.get('text', '').strip() for page in pages)

            # Split pages into chunks with metadata
            logger.info(f"Splitting {len(pages)} pages into chunks")
            chunks = self.splitter.split_document(pages, document_metadata)

            # Update document metadata with chunk information
            document_metadata['total_chunks'] = len(chunks)
            document_metadata['avg_chunk_size'] = sum(len(chunk['text']) for chunk in chunks) / len(chunks) if chunks else 0

            logger.info(f"Processed {filename}: {len(pages)} pages → {len(chunks)} chunks")
            return chunks, document_metadata

        except Exception as e:
            logger.error(f"Failed to process document {filename}: {e}")
            # Add error to metadata
            document_metadata['processing_error'] = str(e)
            document_metadata['processing_success'] = False
            raise

    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA-256 hash of file."""
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                # Read file in chunks to handle large files
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception as e:
            logger.warning(f"Could not calculate file hash for {file_path}: {e}")
            return "unknown"

    def _get_file_type(self, file_ext: str) -> str:
        """Map file extension to human-readable file type."""
        file_type_map = {
            '.pdf': 'PDF Document',
            '.docx': 'Word Document',
            '.txt': 'Text File',
            '.md': 'Markdown File',
            '.csv': 'CSV Spreadsheet'
        }
        return file_type_map.get(file_ext, 'Unknown File Type')

    def validate_document(self, file_path: str) -> Tuple[bool, str, Dict[str, any]]:
        """
        Validate document before processing.

        Args:
            file_path: Path to the document file

        Returns:
            Tuple of (is_valid, error_message, validation_details)
        """
        validation_details = {}

        # Check if file exists
        if not os.path.exists(file_path):
            return False, f"File not found: {file_path}", validation_details

        filename = os.path.basename(file_path)
        validation_details['filename'] = filename

        # Check file size
        try:
            file_size = os.path.getsize(file_path)
            validation_details['file_size_bytes'] = file_size
            validation_details['file_size_mb'] = file_size / (1024 * 1024)

            if file_size > settings.max_file_size_mb * 1024 * 1024:
                error_msg = f"File size {validation_details['file_size_mb']:.2f}MB exceeds maximum of {settings.max_file_size_mb}MB"
                return False, error_msg, validation_details

        except OSError as e:
            return False, f"Cannot access file size: {str(e)}", validation_details

        # Check file format
        ext = os.path.splitext(filename)[1].lower()
        validation_details['file_extension'] = ext

        if not self.loader.is_supported(filename):
            supported = ', '.join(self.loader.get_supported_formats())
            return False, f"Unsupported file format: {ext}. Supported formats: {supported}", validation_details

        validation_details['file_type'] = self._get_file_type(ext)
        validation_details['is_supported'] = True

        return True, "Document is valid", validation_details

    def get_processing_summary(self, chunks: List[Dict[str, any]], document_metadata: Dict[str, any]) -> Dict[str, any]:
        """Generate a summary of document processing results."""
        if not chunks:
            return {'error': 'No chunks generated'}

        # Calculate chunk statistics
        chunk_sizes = [len(chunk['text']) for chunk in chunks]
        metadata_fields = set()
        for chunk in chunks:
            if 'metadata' in chunk:
                metadata_fields.update(chunk['metadata'].keys())

        return {
            'document': {
                'filename': document_metadata.get('filename'),
                'file_type': document_metadata.get('file_type'),
                'total_pages': document_metadata.get('total_pages', 0),
                'total_chunks': len(chunks)
            },
            'chunks': {
                'count': len(chunks),
                'min_size': min(chunk_sizes) if chunk_sizes else 0,
                'max_size': max(chunk_sizes) if chunk_sizes else 0,
                'avg_size': sum(chunk_sizes) / len(chunk_sizes) if chunk_sizes else 0,
                'metadata_fields': list(metadata_fields)
            },
            'processing': {
                'timestamp': document_metadata.get('upload_timestamp'),
                'config': document_metadata.get('processing_config', {})
            }
        }