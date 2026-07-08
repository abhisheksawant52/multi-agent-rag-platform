"""SynthesizerAgent: composes the final answer together with citations."""
from __future__ import annotations

from ..config import Settings
from ..logging_config import get_logger
from ..retriever import RetrievedPassage
from .base import Agent

logger = get_logger(__name__)


class SynthesizerAgent(Agent):
    """Combines retrieved passages into a final answer with citations."""

    name = "synthesizer"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def run(
        self, question: str, retrieved: dict[str, list[RetrievedPassage]]
    ) -> tuple[str, list[str]]:
        """Compose a final answer and a list of source citations.

        Without a configured LLM, the synthesizer falls back to a
        deterministic extractive summary built from the retrieved passages.
        """
        passages = [passage for hits in retrieved.values() for passage in hits]
        sources = sorted({passage.source for passage in passages})

        if not passages:
            return f"No relevant information was found to answer: {question!r}", []

        if not self._settings.openai_api_key:
            texts = [passage.text for passage in passages[: self._settings.top_k]]
            answer = f"Based on the retrieved context: {' '.join(texts)}"
            logger.debug("Synthesized extractive answer for question: %s", question)
            return answer, sources

        answer = self._llm_synthesize(question, [passage.text for passage in passages])
        return answer, sources

    def _llm_synthesize(self, question: str, texts: list[str]) -> str:
        """Call the configured LLM to synthesize an answer (lazy client)."""
        from openai import OpenAI

        client = OpenAI(api_key=self._settings.openai_api_key)
        context = "\n".join(f"- {text}" for text in texts)
        response = client.chat.completions.create(
            model=self._settings.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": "Answer the question using only the provided context.",
                },
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
        )
        return response.choices[0].message.content or ""
