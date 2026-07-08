"""RagService: application-facing facade over the Orchestrator."""
from __future__ import annotations

from dataclasses import dataclass, field

from .config import Settings
from .logging_config import get_logger
from .orchestrator import Orchestrator

logger = get_logger(__name__)


@dataclass
class AnswerResult:
    """Result returned to API callers for a single query."""

    answer: str
    sources: list[str] = field(default_factory=list)


class RagService:
    """Top-level service used by the API layer to answer questions."""

    def __init__(self, settings: Settings, orchestrator: Orchestrator | None = None) -> None:
        self._settings = settings
        self._orchestrator = orchestrator or Orchestrator(settings)

    def is_ready(self) -> bool:
        """Return whether the service has the minimum configuration to run.

        The service can operate in a degraded (stub) mode without an OpenAI
        API key, so readiness only checks that settings were loaded.
        """
        return self._settings is not None

    def answer(self, question: str, top_k: int | None = None) -> AnswerResult:
        """Answer ``question`` by delegating to the Orchestrator."""
        logger.info("Answering question: %s", question)
        result = self._orchestrator.run(question, top_k=top_k)
        return AnswerResult(answer=result.answer, sources=result.sources)
