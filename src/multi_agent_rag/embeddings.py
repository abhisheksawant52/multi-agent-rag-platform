"""Embedding client wrapping the OpenAI embeddings API with a lazy client."""
from __future__ import annotations

import hashlib
import struct

from .config import Settings
from .logging_config import get_logger

logger = get_logger(__name__)

_STUB_DIMENSIONS = 16


class EmbeddingClient:
    """Produces embeddings for text, lazily creating the OpenAI client.

    If ``Settings.openai_api_key`` is not configured, a deterministic
    hash-based stub embedding is returned instead of calling out to OpenAI.
    This keeps the service importable and testable without network access
    or credentials, while remaining a real, coherent code path.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = None

    @property
    def client(self):
        """Lazily construct the OpenAI client on first use."""
        if self._client is None:
            from openai import OpenAI

            self._client = OpenAI(api_key=self._settings.openai_api_key)
        return self._client

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return an embedding vector for each text in ``texts``."""
        if not self._settings.openai_api_key:
            logger.debug("No OPENAI_API_KEY configured; using stub embeddings")
            return [_stub_embedding(text) for text in texts]

        response = self.client.embeddings.create(
            model=self._settings.embedding_model,
            input=texts,
        )
        return [item.embedding for item in response.data]


def _stub_embedding(text: str, dimensions: int = _STUB_DIMENSIONS) -> list[float]:
    """Deterministic pseudo-embedding derived from a hash of the text."""
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values = struct.unpack(">8I", digest[:32])
    unit = [(value % 1000) / 1000.0 for value in values]
    repeats = max(1, dimensions // len(unit))
    return (unit * repeats)[:dimensions]
