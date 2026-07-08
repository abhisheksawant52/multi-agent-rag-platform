"""Application settings loaded from environment variables / a .env file."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for Multi-Agent RAG Platform.

    Values are read from environment variables (or a local ``.env`` file)
    and fall back to sensible defaults so the service is importable and
    runnable without any external configuration.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    llm_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"
    vector_store_path: str = "./data/index.json"
    max_steps: int = 4
    top_k: int = 5
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return a cached, process-wide :class:`Settings` instance."""
    return Settings()
