# 🤖 Multi-Agent RAG Platform

![Agents](https://img.shields.io/badge/AI-MultiAgent-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Ready-green)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-blue)

## Overview
Enterprise Multi-Agent RAG platform combining planning, retrieval, reasoning and memory agents.

## Architecture

User -> API Gateway -> Planner Agent
                        -> Retriever Agent
                        -> Research Agent
                        -> Memory Agent
                        -> LLM

## Features
- Agent orchestration
- Retrieval-Augmented Generation
- Long-term memory
- Multi-step reasoning
- Kubernetes deployment
- CI/CD

## Run

```bash
docker build -t multi-agent-rag-platform .
docker run -p 8000:8000 multi-agent-rag-platform
```
