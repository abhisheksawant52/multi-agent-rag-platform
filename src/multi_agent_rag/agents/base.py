"""Abstract base class shared by all agents in the pipeline."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Agent(ABC):
    """Base class for a single-purpose agent in the multi-agent pipeline.

    Concrete agents implement :meth:`run` to perform their step of the
    planner -> retriever -> synthesizer pipeline coordinated by
    :class:`multi_agent_rag.orchestrator.Orchestrator`.
    """

    name: str = "agent"

    @abstractmethod
    def run(self, *args: Any, **kwargs: Any) -> Any:
        """Execute the agent's task and return its result."""
        raise NotImplementedError
