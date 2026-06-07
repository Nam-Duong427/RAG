from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List, Dict, Optional
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class DocumentSplitter:
    def __init__(self, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None):
        """
        Initialize text splitter with configuration.

        Args:
            chunk_size: Size of each chunk in characters (default from settings)
            chunk_overlap: Overlap between chunks in characters (default from settings)
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

        logger.info(f"Initialized RecursiveCharacterTextSplitter with chunk_size={self.chunk_size}, chunk_overlap={self.chunk_overlap}")

    def split_document(self, pages: List[Dict[str, any]], metadata: Dict[str, any]) -> List[Dict[str, any]]:
        """
        Split document pages into chunks with metadata.

        Args:
            pages: List of page dicts with 'text' and 'page' keys
            metadata: Base metadata to attach to all chunks (filename, file_type, etc.)

        Returns:
            List of chunk dicts with text and enhanced metadata
        """
        if not pages:
            raise ValueError("No pages provided for splitting")

        # Combine all pages into a single text with page markers
        combined_text = ""
        page_markers = []

        for page in pages:
            page_text = page.get('text', '')
            page_num = page.get('page', 1)
            page_metadata = {k: v for k, v in page.items() if k not in ['text', 'page']}

            if page_text.strip():
                # Add page marker
                page_marker = f"\n--- Page {page_num} ---\n"
                combined_text += page_marker + page_text + "\n"
                page_markers.append({
                    'start': len(combined_text) - len(page_text) - len(page_marker),
                    'end': len(combined_text) - 1,
                    'page': page_num,
                    'metadata': page_metadata
                })

        if not combined_text.strip():
            raise ValueError("No text content to split")

        # Split the combined text
        chunks = self.splitter.split_text(combined_text)

        # Assign metadata to each chunk
        chunks_with_metadata = []
        for i, chunk_text in enumerate(chunks):
            # Determine which page(s) this chunk belongs to
            chunk_start = combined_text.find(chunk_text)
            chunk_end = chunk_start + len(chunk_text)

            # Find overlapping pages
            chunk_pages = []
            chunk_page_metadata = []
            for marker in page_markers:
                if (chunk_start <= marker['end'] and chunk_end >= marker['start']):
                    chunk_pages.append(marker['page'])
                    chunk_page_metadata.append(marker.get('metadata', {}))

            # Use first page if multiple, or default to 1
            chunk_page = chunk_pages[0] if chunk_pages else 1
            primary_page_metadata = chunk_page_metadata[0] if chunk_page_metadata else {}

            # Create chunk metadata
            chunk_metadata = metadata.copy()
            chunk_metadata.update({
                'chunk_id': i,
                'total_chunks': len(chunks),
                'page': chunk_page,
                'chunk_size': len(chunk_text),
                'pages_covered': chunk_pages if len(chunk_pages) > 1 else [chunk_page],
                'page_metadata': primary_page_metadata
            })

            # If chunk spans multiple pages, include all page metadata
            if len(chunk_pages) > 1:
                chunk_metadata['all_page_metadata'] = chunk_page_metadata

            chunks_with_metadata.append({
                'text': chunk_text,
                'metadata': chunk_metadata
            })

        logger.info(f"Split {len(pages)} pages into {len(chunks_with_metadata)} chunks")
        return chunks_with_metadata

    def split_single_text(self, text: str, metadata: Dict[str, any]) -> List[Dict[str, any]]:
        """
        Split a single text string into chunks.

        Args:
            text: Text to split
            metadata: Base metadata to attach to all chunks

        Returns:
            List of chunk dicts with text and metadata
        """
        if not text or not text.strip():
            raise ValueError("Text is empty")

        chunks = self.splitter.split_text(text)

        chunks_with_metadata = []
        for i, chunk_text in enumerate(chunks):
            chunk_metadata = metadata.copy()
            chunk_metadata.update({
                'chunk_id': i,
                'total_chunks': len(chunks),
                'page': 1,
                'chunk_size': len(chunk_text)
            })

            chunks_with_metadata.append({
                'text': chunk_text,
                'metadata': chunk_metadata
            })

        logger.info(f"Split text into {len(chunks_with_metadata)} chunks")
        return chunks_with_metadata

    def get_configuration(self) -> Dict[str, any]:
        """Get splitter configuration."""
        return {
            'chunk_size': self.chunk_size,
            'chunk_overlap': self.chunk_overlap,
            'separators': self.splitter._separators,
            'type': 'RecursiveCharacterTextSplitter'
        }