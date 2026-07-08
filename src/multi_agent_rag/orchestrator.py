"""Orchestrator: wires the planner, retriever, and synthesizer agents together."""
from __future__ import annotations

from dataclasses import dataclass, field

from .agents.planner import PlannerAgent
from .agents.retriever_agent import RetrieverAgent
from .agents.synthesizer import SynthesizerAgent
from .config import Settings
from .logging_config import get_logger
from .retriever import VectorStore

logger = get_logger(__name__)


@dataclass
class OrchestratorResult:
    """The final output of a single orchestration run."""

    answer: str
    sources: list[str] = field(default_factory=list)
    sub_queries: list[str] = field(default_factory=list)


class Orchestrator:
    """Coordinates PlannerAgent -> RetrieverAgent -> SynthesizerAgent.

    The number of sub-queries the planner may produce, and therefore the
    number of retrieval steps executed, is capped by ``Settings.max_steps``.
    """

    def __init__(self, settings: Settings, vector_store: VectorStore | None = None) -> None:
        self._settings = settings
        vector_store = vector_store or VectorStore(settings)
        self._planner = PlannerAgent(settings)
        self._retriever = RetrieverAgent(vector_store)
        self._synthesizer = SynthesizerAgent(settings)

    def run(self, question: str, top_k: int | None = None) -> OrchestratorResult:
        """Run the full planner -> retriever -> synthesizer pipeline."""
        top_k = top_k or self._settings.top_k

        sub_queries = self._planner.run(question)[: self._settings.max_steps]
        logger.info("Orchestrator planned %d sub-queries (max_steps=%d)", len(sub_queries), self._settings.max_steps)

        retrieved = self._retriever.run(sub_queries, top_k=top_k)
        answer, sources = self._synthesizer.run(question, retrieved)

        return OrchestratorResult(answer=answer, sources=sources, sub_queries=sub_queries)
