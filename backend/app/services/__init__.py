"""
Services package.
"""

from app.services.document_loader import document_loader
from app.services.text_splitter import DocumentSplitter
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import embedding_service

# Create default instances
text_splitter = DocumentSplitter()
document_processor = DocumentProcessor()
