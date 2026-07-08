# Multi-Agent RAG Platform

Multi-agent orchestration over retrieval-augmented generation: a planner, retriever, and synthesizer agent collaborate to answer complex questions.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![CI](https://github.com/abhisheksawant52/multi-agent-rag-platform/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)
![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)

## Overview

Multi-Agent RAG Platform is a FastAPI service that answers complex questions
by coordinating three cooperating agents instead of a single monolithic
prompt. A `PlannerAgent` decomposes a question into focused sub-queries, a
`RetrieverAgent` fetches relevant passages for each sub-query from a vector
store, and a `SynthesizerAgent` composes those passages into a single answer
with citations.

The pipeline is coordinated by an `Orchestrator` that caps the number of
planning/retrieval steps at `MAX_STEPS`, keeping latency and cost bounded even
for open-ended questions. Every external dependency (the OpenAI client, the
vector index) is constructed lazily, and the service degrades gracefully to
deterministic stub behavior when no `OPENAI_API_KEY` is configured, which
keeps the codebase easy to run and test locally.

This repository is meant as a production-shaped starting point: it ships with
a hardened multi-stage Dockerfile, Kubernetes manifests, CI, and open-source
project hygiene (license, contributing guide, security policy) so it can be
adapted into a real internal or public service quickly.

## Architecture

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

Components:

- **PlannerAgent** (`agents/planner.py`) - decomposes a question into a bounded list of sub-queries.
- **RetrieverAgent** (`agents/retriever_agent.py`) - runs a vector-store search per sub-query.
- **SynthesizerAgent** (`agents/synthesizer.py`) - composes the final answer and citations.
- **Orchestrator** (`orchestrator.py`) - wires the agents together, capped at `MAX_STEPS`.
- **VectorStore** (`retriever.py`) - JSON-backed cosine-similarity document index.
- **EmbeddingClient** (`embeddings.py`) - lazy OpenAI embeddings wrapper with a stub fallback.
- **RagService** (`service.py`) - application facade used by the API layer.

See [`docs/architecture.md`](docs/architecture.md) for the full component
breakdown and orchestration loop.

## Features

- Multi-agent decomposition, retrieval, and synthesis pipeline
- Bounded orchestration loop (`MAX_STEPS`) to control cost and latency
- Pluggable vector store with graceful stub fallback when unconfigured
- Lazy external clients - importing the app never triggers network calls
- `/health` and `/ready` probes suitable for container orchestration
- Multi-stage, non-root Docker image with a built-in healthcheck
- Kubernetes Deployment + Service manifests
- CI pipeline (lint, test matrix, Docker build) and pre-commit hooks

## Tech Stack

- Python 3.11+ / FastAPI / Uvicorn
- Pydantic v2 + pydantic-settings for typed configuration
- OpenAI SDK for LLM chat completion and embeddings (optional)
- NumPy for numerical helpers
- Pytest + httpx for testing
- Ruff + Black for linting/formatting
- Docker (multi-stage) + Kubernetes manifests

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- `pip` and `make`
- (Optional) Docker, for containerized runs
- (Optional) An OpenAI API key for live embeddings/synthesis

### Install

```bash
make install
```

### Configure

```bash
cp .env.example .env
# edit .env and set OPENAI_API_KEY if you want live LLM calls
```

### Run

```bash
make run
```

The API is now available at `http://localhost:8000`. Try it:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is retrieval-augmented generation and why use agents?"}'
```

## Project Structure

```
.
├── src/multi_agent_rag/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py            # Abstract Agent base class
│   │   ├── planner.py         # PlannerAgent
│   │   ├── retriever_agent.py # RetrieverAgent
│   │   └── synthesizer.py     # SynthesizerAgent
│   ├── __init__.py
│   ├── config.py              # Settings (pydantic-settings)
│   ├── embeddings.py          # EmbeddingClient
│   ├── logging_config.py      # Logging setup
│   ├── main.py                # FastAPI app
│   ├── orchestrator.py        # Orchestrator
│   ├── retriever.py           # VectorStore
│   └── service.py             # RagService
├── tests/
│   ├── test_health.py
│   └── test_service.py
├── docs/
│   ├── architecture.md
│   └── configuration.md
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── Dockerfile
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Configuration

Settings are loaded from environment variables (or a local `.env` file, see
[`.env.example`](.env.example)):

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | *(empty)* | OpenAI API key; unset runs in stub/degraded mode. |
| `LLM_MODEL` | `gpt-4o` | Chat model used for answer synthesis. |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model for the vector store. |
| `VECTOR_STORE_PATH` | `./data/index.json` | Path to the JSON-backed vector index. |
| `MAX_STEPS` | `4` | Max sub-queries/retrieval steps per question. |
| `TOP_K` | `5` | Default passages retrieved per sub-query. |
| `LOG_LEVEL` | `INFO` | Root logging level. |

Full details in [`docs/configuration.md`](docs/configuration.md).

## Deployment

### Docker

```bash
docker build -t multi-agent-rag-platform:latest .
docker run -p 8000:8000 --env-file .env multi-agent-rag-platform:latest
```

The image is a multi-stage build that runs as a non-root user and exposes a
container `HEALTHCHECK` against `/health`.

### Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

The Deployment probes `/health` (liveness) and `/ready` (readiness), runs as
a non-root user, and declares CPU/memory requests and limits. The Service
exposes port 80, forwarding to container port 8000.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) for
development setup, coding standards, and the pull request process.

## Security

See [SECURITY.md](SECURITY.md) for how to report vulnerabilities responsibly.

## License

Licensed under the [MIT License](LICENSE).
