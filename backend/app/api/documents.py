from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import uuid
import logging
from datetime import datetime

from app.core.config import settings
from app.services.document_processor import document_processor
from app.core.vector_store import vector_store
from app.services.embedding_service import embedding_service

router = APIRouter()
logger = logging.getLogger(__name__)

# Ensure upload directory exists
os.makedirs(settings.upload_dir, exist_ok=True)

@router.post("/documents")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    collection_name: Optional[str] = None
):
    """
    Upload and process a document.

    Args:
        file: Document file to upload
        collection_name: Optional collection name for organization

    Returns:
        Upload response with document ID and processing status
    """
    try:
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        temp_file_path = os.path.join(settings.upload_dir, f"{document_id}_{file.filename}")

        # Save uploaded file temporarily
        try:
            contents = await file.read()
            with open(temp_file_path, "wb") as f:
                f.write(contents)
        except Exception as e:
            logger.error(f"Failed to save uploaded file {file.filename}: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

        # Validate document
        is_valid, error_message, validation_details = document_processor.validate_document(temp_file_path)
        if not is_valid:
            # Clean up temp file
            try:
                os.remove(temp_file_path)
            except:
                pass
            raise HTTPException(status_code=400, detail=error_message)

        # Start background processing
        background_tasks.add_task(
            process_document_background,
            document_id,
            temp_file_path,
            file.filename,
            collection_name
        )

        return JSONResponse(
            status_code=202,
            content={
                "document_id": document_id,
                "filename": file.filename,
                "status": "processing",
                "message": "Document uploaded and processing started",
                "validation_details": validation_details,
                "collection": collection_name or "default",
                "upload_timestamp": datetime.utcnow().isoformat()
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during document upload: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/documents")
async def list_documents(collection_name: Optional[str] = None):
    """
    List all uploaded documents.

    Args:
        collection_name: Optional filter by collection name

    Returns:
        List of document metadata
    """
    try:
        # TODO: Implement document listing from database
        # For now, return empty list
        return {
            "documents": [],
            "total": 0,
            "collection": collection_name or "all"
        }
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/documents/{document_id}")
async def get_document(document_id: str):
    """
    Get document details by ID.

    Args:
        document_id: Document ID

    Returns:
        Document metadata
    """
    try:
        # TODO: Implement document retrieval from database
        # For now, return not found
        raise HTTPException(status_code=404, detail=f"Document {document_id} not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document {document_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a document by ID.

    Args:
        document_id: Document ID

    Returns:
        Deletion status
    """
    try:
        # TODO: Implement document deletion from database and vector store
        # For now, return success
        return {
            "document_id": document_id,
            "status": "deleted",
            "message": "Document deletion queued"
        }
    except Exception as e:
        logger.error(f"Error deleting document {document_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/documents/supported-formats")
async def get_supported_formats():
    """
    Get list of supported document formats.

    Returns:
        List of supported file formats and validation rules
    """
    try:
        validation_details = document_processor.loader.get_validation_details()
        return {
            "supported_formats": validation_details.get("supported_formats", []),
            "max_file_size_mb": settings.max_file_size_mb,
            "validation_rules": {
                "file_size_limit_mb": settings.max_file_size_mb,
                "chunk_size": settings.chunk_size,
                "chunk_overlap": settings.chunk_overlap
            }
        }
    except Exception as e:
        logger.error(f"Error getting supported formats: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

async def process_document_background(
    document_id: str,
    file_path: str,
    filename: str,
    collection_name: Optional[str] = None
):
    """
    Background task to process document: split, embed, and index.

    Args:
        document_id: Unique document ID
        file_path: Path to the document file
        filename: Original filename
        collection_name: Optional collection name
    """
    try:
        logger.info(f"Starting background processing for document {document_id}: {filename}")

        # Process document: load, split, extract metadata
        chunks, document_metadata = document_processor.process_document(file_path, collection_name)

        # ── D1 pre-ingest filter ──────────────────────────────────────────────
        # Scan each chunk for injection before it enters ChromaDB.
        # Controlled by DEFENSE_VARIANT env var (same as chat endpoint).
        import sys, os as _os
        _bench = _os.environ.get(
            "DEFENSE_BENCH_PATH",
            _os.path.join(_os.path.dirname(__file__), "..", "..", "..", "..", "injection_sol_bench"),
        )
        if _bench not in sys.path:
            sys.path.insert(0, _bench)
        try:
            from src.config import DefenseConfig
            from src.defended_rag import DefendedRAG
            _variant = DefenseConfig[_os.environ.get("DEFENSE_VARIANT", "NONE").upper()]
            _defender = DefendedRAG(config=_variant)
            filtered_chunks = []
            blocked_count   = 0
            for chunk in chunks:
                is_clean, score = _defender.filter_chunk_for_ingest(chunk['text'])
                if is_clean:
                    filtered_chunks.append(chunk)
                else:
                    blocked_count += 1
                    logger.warning(f"D1 blocked chunk (score={score:.2f}): {chunk['text'][:80]}...")
            if blocked_count:
                logger.info(f"D1 filtered {blocked_count}/{len(chunks)} chunks from {filename}")
            chunks = filtered_chunks
        except Exception as d1_err:
            logger.warning(f"D1 filter skipped ({d1_err}) — ingesting all chunks unfiltered")
        # ─────────────────────────────────────────────────────────────────────

        if not chunks:
            logger.warning(f"All chunks blocked by D1 for document {document_id}: {filename}")
            return

        # Generate embeddings for chunks
        chunk_texts = [chunk['text'] for chunk in chunks]
        embeddings = embedding_service.generate_embeddings(chunk_texts)

        # Prepare data for vector store
        chunk_ids = [f"{document_id}_{i}" for i in range(len(chunks))]
        chunk_documents = [chunk['text'] for chunk in chunks]
        chunk_metadatas = [chunk['metadata'] for chunk in chunks]

        # Index to vector store
        vector_store.add_documents(
            ids=chunk_ids,
            documents=chunk_documents,
            metadatas=chunk_metadatas,
            embeddings=embeddings
        )

        # Generate processing summary
        processing_summary = document_processor.get_processing_summary(chunks, document_metadata)

        # TODO: Save document metadata to database
        # TODO: Update document status in database

        logger.info(f"Completed processing document {document_id}: {filename}")
        logger.info(f"Processing summary: {processing_summary}")

        # Clean up temp file
        try:
            os.remove(file_path)
        except Exception as e:
            logger.warning(f"Failed to clean up temp file {file_path}: {e}")

    except Exception as e:
        logger.error(f"Background processing failed for document {document_id}: {e}")

        # TODO: Update document status to failed in database
        # TODO: Send notification about processing failure

        # Clean up temp file on failure
        try:
            os.remove(file_path)
        except:
            pass