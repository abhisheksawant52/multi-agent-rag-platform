"""Unit tests for the planner agent's decomposition behavior."""
from __future__ import annotations

from multi_agent_rag.agents.planner import PlannerAgent
from multi_agent_rag.config import Settings


def test_planner_decomposes_question_into_sub_queries() -> None:
    settings = Settings(max_steps=4)
    planner = PlannerAgent(settings)

    sub_queries = planner.run("What is RAG and how does retrieval work and why use agents?")

    assert isinstance(sub_queries, list)
    assert len(sub_queries) > 0
    assert all(isinstance(q, str) and q for q in sub_queries)


def test_planner_respects_max_steps() -> None:
    settings = Settings(max_steps=2)
    planner = PlannerAgent(settings)

    sub_queries = planner.run("a, b, c, d, e")

    assert len(sub_queries) <= settings.max_steps


def test_planner_returns_empty_list_for_blank_question() -> None:
    settings = Settings()
    planner = PlannerAgent(settings)

    assert planner.run("   ") == []
