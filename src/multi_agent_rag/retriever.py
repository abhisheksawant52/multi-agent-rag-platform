"""A minimal JSON-backed vector store used for retrieval."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

from .config import Settings
from .embeddings import EmbeddingClient
from .logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class Document:
    """A single indexed document."""

    text: str
    source: str
    embedding: list[float] = field(default_factory=list)


@dataclass
class RetrievedPassage:
    """A retrieval hit returned from the vector store."""

    text: str
    source: str
    score: float


class VectorStore:
    """A cosine-similarity vector store persisted as a JSON file.

    The store is lazily populated: if the backing file at
    ``Settings.vector_store_path`` does not exist yet, ``search`` falls back
    to a small set of stub documents so the service remains functional
    without a pre-built index.
    """

    def __init__(self, settings: Settings, embedding_client: EmbeddingClient | None = None) -> None:
        self._settings = settings
        self._embedding_client = embedding_client or EmbeddingClient(settings)
        self._documents: list[Document] | None = None

    @property
    def _path(self) -> Path:
        return Path(self._settings.vector_store_path)

    def _load(self) -> list[Document]:
        if self._documents is not None:
            return self._documents

        if self._path.exists():
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            self._documents = [Document(**item) for item in raw]
            logger.info("Loaded %d documents from %s", len(self._documents), self._path)
        else:
            logger.warning("Vector store file %s not found; using stub documents", self._path)
            self._documents = self._stub_documents()
        return self._documents

    def _stub_documents(self) -> list[Document]:
        texts = [
            "The planner agent decomposes a question into focused sub-queries.",
            "The retriever agent fetches relevant passages for each sub-query.",
            "The synthesizer agent composes the final answer with citations.",
        ]
        return [
            Document(
                text=text,
                source=f"stub://doc-{i}",
                embedding=self._embedding_client.embed([text])[0],
            )
            for i, text in enumerate(texts)
        ]

    def add(self, texts: list[str], sources: list[str] | None = None) -> None:
        """Embed and add new documents to the index, then persist it."""
        documents = self._load()
        sources = sources or [f"doc://{len(documents) + i}" for i in range(len(texts))]
        embeddings = self._embedding_client.embed(texts)
        for text, source, embedding in zip(texts, sources, embeddings):
            documents.append(Document(text=text, source=source, embedding=embedding))
        self._documents = documents
        self._persist()

    def _persist(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = [doc.__dict__ for doc in self._documents or []]
        self._path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def search(self, query: str, top_k: int | None = None) -> list[RetrievedPassage]:
        """Return the ``top_k`` documents most similar to ``query``."""
        documents = self._load()
        if not documents:
            return []

        top_k = top_k or self._settings.top_k
        query_embedding = self._embedding_client.embed([query])[0]

        scored = [
            RetrievedPassage(
                text=doc.text,
                source=doc.source,
                score=_cosine_similarity(query_embedding, doc.embedding),
            )
            for doc in documents
        ]
        scored.sort(key=lambda passage: passage.score, reverse=True)
        return scored[:top_k]


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Return the cosine similarity between two equal-length vectors."""
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)
