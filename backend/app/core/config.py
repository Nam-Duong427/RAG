from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    openai_api_key: str

    chroma_persist_directory: str = "../data/chroma"

    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0

    upload_dir: str = "../data/uploads"
    max_file_size_mb: int = 50

    embedding_model: str = "text-embedding-3-small"
    chat_model: str = "gpt-4o-mini"

    chunk_size: int = 500
    chunk_overlap: int = 50
    top_k_vector: int = 10
    top_k_bm25: int = 10
    top_k_rerank: int = 20
    top_k_final: int = 5

    cache_embedding_ttl: int = 86400
    cache_retrieval_ttl: int = 3600
    semantic_similarity_threshold: float = 0.95

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
