# Architecture

## Overview

Multi-Agent RAG Platform answers complex questions by coordinating three
cooperating agents through a central `Orchestrator`. The design favors small,
single-purpose components that are easy to test in isolation and that degrade
gracefully (via deterministic stub behavior) when no `OPENAI_API_KEY` is
configured.

## Components

| Component | Module | Responsibility |
|---|---|---|
| API layer | `multi_agent_rag.main` | FastAPI app exposing `/health`, `/ready`, and `/query`. |
| RagService | `multi_agent_rag.service` | Application-facing facade; checks readiness and delegates to the Orchestrator. |
| Orchestrator | `multi_agent_rag.orchestrator` | Wires the three agents together and caps the pipeline at `MAX_STEPS` steps. |
| PlannerAgent | `multi_agent_rag.agents.planner` | Decomposes the incoming question into a bounded list of sub-queries. |
| RetrieverAgent | `multi_agent_rag.agents.retriever_agent` | Runs a vector-store similarity search for each sub-query. |
| SynthesizerAgent | `multi_agent_rag.agents.synthesizer` | Composes the final answer and citation list from retrieved passages. |
| VectorStore | `multi_agent_rag.retriever` | Cosine-similarity search over a JSON-backed document index. |
| EmbeddingClient | `multi_agent_rag.embeddings` | Lazily wraps the OpenAI embeddings API, with a deterministic stub fallback. |

## Orchestration loop

1. A client sends a question to `POST /query`.
2. `RagService.answer()` delegates to `Orchestrator.run()`.
3. `PlannerAgent.run()` splits the question into at most `MAX_STEPS` sub-queries.
4. `RetrieverAgent.run()` executes a `VectorStore.search()` call for each
   sub-query, returning the top `TOP_K` passages per sub-query.
5. `SynthesizerAgent.run()` merges the retrieved passages into a single
   answer string and a de-duplicated, sorted list of source citations.
6. The `Orchestrator` returns an `OrchestratorResult`; `RagService` maps it to
   an `AnswerResult` that the API serializes as JSON.

```mermaid
flowchart LR
    User -->|question| API[FastAPI API]
    API --> Orchestrator
    Orchestrator --> Planner[PlannerAgent]
    Planner --> Retriever[RetrieverAgent]
    Retriever --> VectorStore[(Vector Store)]
    Retriever --> Synthesizer[SynthesizerAgent]
    Synthesizer -->|answer + sources| API
```

## Design notes

- **Step cap.** `MAX_STEPS` bounds both the number of sub-queries the planner
  may emit and the number of retrieval calls the orchestrator performs,
  preventing runaway fan-out for pathological inputs.
- **Lazy clients.** `EmbeddingClient` and `SynthesizerAgent` construct the
  OpenAI client only on first use, so importing the package or instantiating
  the service never makes a network call.
- **Degraded mode.** Without `OPENAI_API_KEY`, embeddings fall back to a
  deterministic hash-based vector and the synthesizer falls back to an
  extractive summary, so the full pipeline remains exercisable in tests and
  local development.
