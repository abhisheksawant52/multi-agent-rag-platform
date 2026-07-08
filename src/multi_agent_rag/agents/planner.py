"""PlannerAgent: decomposes a user question into retrievable sub-queries."""
from __future__ import annotations

import re

from ..config import Settings
from ..logging_config import get_logger
from .base import Agent

logger = get_logger(__name__)

_SPLIT_PATTERN = re.compile(r"\band\b|;|,", flags=re.IGNORECASE)


class PlannerAgent(Agent):
    """Breaks a complex question down into a bounded list of sub-queries."""

    name = "planner"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def run(self, question: str) -> list[str]:
        """Decompose ``question`` into one or more sub-queries.

        The planner performs a lightweight heuristic decomposition (splitting
        on conjunctions and punctuation) so it works without any external LLM
        call. The number of sub-queries returned never exceeds
        ``Settings.max_steps``.
        """
        question = question.strip()
        if not question:
            return []

        parts = [part.strip() for part in _SPLIT_PATTERN.split(question) if part.strip()]
        if not parts:
            parts = [question]

        max_steps = max(1, self._settings.max_steps)
        sub_queries = parts[:max_steps]
        logger.debug("Planned %d sub-queries for question: %s", len(sub_queries), question)
        return sub_queries
