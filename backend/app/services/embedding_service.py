from typing import List, Optional
import logging
from tenacity import retry, stop_after_attempt, wait_exponential
import openai
from app.core.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self):
        """Initialize embedding service with OpenAI client."""
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = settings.embedding_model
        self.dimensions = 1536  # text-embedding-3-small default

        logger.info(f"Initialized EmbeddingService with model: {self.model}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def generate_embeddings(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: List of text strings to embed
            batch_size: Number of texts to process in each API call

        Returns:
            List of embedding vectors (list of floats)

        Raises:
            ValueError: If texts list is empty
            openai.OpenAIError: If API call fails after retries
        """
        if not texts:
            raise ValueError("Texts list cannot be empty")

        all_embeddings = []

        # Process in batches to avoid rate limits
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]

            try:
                logger.info(f"Generating embeddings for batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}")

                response = self.client.embeddings.create(
                    model=self.model,
                    input=batch,
                    encoding_format="float"
                )

                batch_embeddings = [data.embedding for data in response.data]
                all_embeddings.extend(batch_embeddings)

                logger.info(f"Generated {len(batch_embeddings)} embeddings")

            except openai.OpenAIError as e:
                logger.error(f"OpenAI API error for batch {i//batch_size + 1}: {e}")
                raise
            except Exception as e:
                logger.error(f"Unexpected error generating embeddings: {e}")
                raise

        return all_embeddings

    def generate_single_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Text string to embed

        Returns:
            Embedding vector (list of floats)
        """
        return self.generate_embeddings([text])[0]

    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings.

        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector

        Returns:
            Cosine similarity score (-1 to 1)
        """
        if len(embedding1) != len(embedding2):
            raise ValueError(f"Embedding dimensions don't match: {len(embedding1)} != {len(embedding2)}")

        # Calculate dot product
        dot_product = sum(a * b for a, b in zip(embedding1, embedding2))

        # Calculate magnitudes
        magnitude1 = sum(a * a for a in embedding1) ** 0.5
        magnitude2 = sum(b * b for b in embedding2) ** 0.5

        # Avoid division by zero
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)

    def find_similar_embeddings(
        self,
        query_embedding: List[float],
        candidate_embeddings: List[List[float]],
        top_k: int = 10,
        threshold: Optional[float] = None
    ) -> List[tuple[int, float]]:
        """
        Find most similar embeddings to query embedding.

        Args:
            query_embedding: Query embedding vector
            candidate_embeddings: List of candidate embedding vectors
            top_k: Number of top results to return
            threshold: Optional similarity threshold (only return results above threshold)

        Returns:
            List of (index, similarity) tuples sorted by similarity descending
        """
        similarities = []

        for idx, candidate in enumerate(candidate_embeddings):
            similarity = self.calculate_similarity(query_embedding, candidate)

            if threshold is None or similarity >= threshold:
                similarities.append((idx, similarity))

        # Sort by similarity descending
        similarities.sort(key=lambda x: x[1], reverse=True)

        # Return top_k results
        return similarities[:top_k]

    def validate_embedding(self, embedding: List[float]) -> bool:
        """
        Validate that an embedding vector is valid.

        Args:
            embedding: Embedding vector to validate

        Returns:
            True if embedding is valid
        """
        if not embedding:
            return False

        # Check dimensions
        if len(embedding) != self.dimensions:
            logger.warning(f"Embedding has wrong dimensions: {len(embedding)} != {self.dimensions}")
            return False

        # Check for NaN or infinite values
        for value in embedding:
            if not isinstance(value, (int, float)):
                return False
            if not (float('-inf') < value < float('inf')):
                return False

        return True

    def get_model_info(self) -> dict:
        """Get information about the embedding model."""
        return {
            "model": self.model,
            "dimensions": self.dimensions,
            "provider": "OpenAI",
            "max_tokens": 8191  # text-embedding-3-small limit
        }

# Create a singleton instance
embedding_service = EmbeddingService()