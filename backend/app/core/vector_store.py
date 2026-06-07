import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings
import os
import logging

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self):
        os.makedirs(settings.chroma_persist_directory, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, ids: list[str], documents: list[str], metadatas: list[dict], embeddings: list[list[float]]):
        """
        Add documents to the vector store with metadata and embeddings.

        Args:
            ids: List of unique document IDs
            documents: List of document texts
            metadatas: List of metadata dictionaries
            embeddings: List of embedding vectors

        Raises:
            ValueError: If input lists have different lengths
            RuntimeError: If Chroma operation fails
        """
        # Validate input
        if not (len(ids) == len(documents) == len(metadatas) == len(embeddings)):
            raise ValueError(
                f"Input lists must have same length: "
                f"ids={len(ids)}, documents={len(documents)}, "
                f"metadatas={len(metadatas)}, embeddings={len(embeddings)}"
            )

        if not ids:
            raise ValueError("No documents to add")

        try:
            # Prepare metadata for Chroma (ensure it's JSON serializable)
            chroma_metadatas = []
            for metadata in metadatas:
                chroma_metadata = {}
                for key, value in metadata.items():
                    # Convert non-serializable types
                    if isinstance(value, (list, dict, str, int, float, bool, type(None))):
                        chroma_metadata[key] = value
                    else:
                        # Convert to string representation
                        chroma_metadata[key] = str(value)
                chroma_metadatas.append(chroma_metadata)

            # Add to collection
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=chroma_metadatas,
                embeddings=embeddings
            )

            logger.info(f"Added {len(ids)} documents to vector store")

        except Exception as e:
            logger.error(f"Failed to add documents to vector store: {e}")
            raise RuntimeError(f"Vector store operation failed: {str(e)}")

    def query(self, query_embeddings: list[list[float]], n_results: int = 10, where: dict = None):
        results = self.collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results,
            where=where
        )
        return results

    def get_all_documents(self):
        return self.collection.get()

    def delete_collection(self):
        self.client.delete_collection(name="documents")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

vector_store = VectorStore()
