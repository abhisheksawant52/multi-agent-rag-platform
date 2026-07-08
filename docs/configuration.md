# Configuration

All configuration is read from environment variables, optionally via a local
`.env` file (see `.env.example`). Settings are loaded through
`multi_agent_rag.config.Settings`, a `pydantic-settings` model.

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | *(empty)* | API key for OpenAI. When unset, embeddings and synthesis fall back to deterministic stub behavior. |
| `LLM_MODEL` | `gpt-4o` | Chat model used by `SynthesizerAgent` to compose answers. |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model used by `EmbeddingClient`. |
| `VECTOR_STORE_PATH` | `./data/index.json` | Path to the JSON file backing the `VectorStore`. |
| `MAX_STEPS` | `4` | Maximum number of sub-queries/retrieval steps the `Orchestrator` will run per question. |
| `TOP_K` | `5` | Default number of passages retrieved per sub-query. |
| `LOG_LEVEL` | `INFO` | Root logging level (e.g. `DEBUG`, `INFO`, `WARNING`). |

## Loading order

1. Explicit process environment variables.
2. A `.env` file in the working directory (if present).
3. The defaults defined on `Settings`.

## Overriding per request

`TOP_K` can also be overridden per call via the `top_k` field on the
`POST /query` request body; when omitted, the configured `TOP_K` setting is
used.
