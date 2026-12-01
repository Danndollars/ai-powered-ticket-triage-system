# AI-Powered Customer Support Ticket Triage & RAG System

An asynchronous, fault-tolerant microservices platform that automatically classifies incoming customer support tickets, routes them across departments, retrieves relevant policy documentation via vector similarity search, and drafts grounded responses.

Built with **FastAPI**, **Celery**, **Redis**, **PostgreSQL**, **Qdrant**, **SentenceTransformers**, **Prometheus**, and **Grafana**.

---

## System Architecture

```text
  [Client / Swagger UI]
           │
           ▼  POST /tickets (202 Accepted in <50ms)
    ┌─────────────┐         ┌────────────────────────┐
    │   FastAPI   │────────▶│ PostgreSQL (AsyncPG)   │
    └──────┬──────┘         └───────────▲────────────┘
           │                            │
           ▼                            │ (State Updates & Rollbacks)
    ┌─────────────┐         ┌───────────┴────────────┐
    │    Redis    │────────▶│     Celery Worker      │
    └─────────────┘         └─┬─────────┬──────────┬─┘
                              │         │          │
             1. Classify ─────┘         │          └───── 3. Grounded Synthesis
                 │                      │                        │
                 ▼                      ▼                        ▼
        [OpenRouter LLMs]      [Qdrant Vector DB]       [OpenRouter LLMs]
        (Multi-Model Fallback) (Local CPU Embeddings)   (Strict Context Guardrails)
```

### Core Pipeline Flow
1. **Non-Blocking Ingestion (`FastAPI`)**: Incoming tickets are validated via Pydantic schemas, persisted in PostgreSQL with status `pending`, and queued into Redis—returning an immediate `202 Accepted` response without blocking the client on slow LLM inference.
2. **Intent & Department Triage (`Celery + OpenRouter`)**: A background worker extracts structured JSON metadata (`intent`, `sentiment`, `priority`, `department`, `confidence_score`) using multi-model fallback routing.
3. **Deterministic Workflow Routing**: Rule-based business logic evaluates confidence scores and urgency, escalating low-confidence or critical tickets to human queues.
4. **Semantic Retrieval (`Qdrant + Local Bi-Encoder`)**: Ticket descriptions are embedded locally on CPU using `SentenceTransformers` (`all-MiniLM-L6-v2`) and queried against Qdrant using metadata payload filtering (`department`) with automatic global fallback.
5. **Grounded Response Generation**: Retrieved knowledge base chunks are injected into a strict system prompt that prevents hallucination by instructing the LLM to decline answering if context is missing.
6. **Telemetry & Observability (`Prometheus + Grafana`)**: FastAPI exposes real-time HTTP metrics (`/metrics`) scraped by Prometheus and visualized in Grafana.

---

## Key Engineering Decisions & Trade-offs

### 1. Asynchronous Queueing (FastAPI + Celery + Redis) vs. Synchronous Requests
* **Decision**: Offloaded the entire LLM classification and vector search pipeline to Celery workers backed by Redis.
* **Trade-off**: Increases infrastructure complexity (managing separate worker containers and serialization), but prevents HTTP request timeouts (`504 Gateway Timeout`) and keeps API p95 latency under `100ms` even when external LLM providers experience 10–30 second latency spikes.

### 2. Local CPU Embeddings vs. External Embedding APIs
* **Decision**: Bundled a local HuggingFace `SentenceTransformer` model inside the Docker image (`HF_HUB_OFFLINE=1`) rather than calling OpenAI/Cohere embedding endpoints.
* **Trade-off**: Increases Docker image size and container RAM footprint (~1.5GB), but eliminates per-token embedding costs, removes network round-trips during vectorization, and guarantees zero rate-limiting during bulk knowledge base ingestion.

### 3. Multi-Model Fallback & Graceful Degradation vs. Single-Model Dependency
* **Decision**: Built cascading model fallback loops (`openrouter/free` -> backup models) paired with strict JSON extraction guards and default baseline schemas (`intent: "not_determined"`).
* **Trade-off**: Slightly higher worst-case latency when primary providers fail or return plain-text safety filters, but prevents cascading worker crashes and ensures every ticket reaches a terminal, auditable state (`resolved` or `waiting_for_human`).

### 4. Metadata Filtering with Global Fallback in Qdrant
* **Decision**: Applied strict payload filtering (`department`) during vector search, automatically dropping the filter to execute a global semantic search if `0` documents match.
* **Trade-off**: Prevents false-negative empty retrievals when the LLM classifier assigns a slightly mismatched department tag, prioritizing recall over rigid partitioning.

### 5. Unified Async Event Loop Disposal in Celery
* **Decision**: Managed a dedicated `asyncio` event loop per Celery task execution and explicitly called `await engine.dispose()` before loop termination.
* **Trade-off**: Re-initializes connection pool handles per task rather than sharing a global pool across forks, completely eliminating `asyncpg` `InterfaceError` and `Event loop is closed` concurrency collisions.

---

## Tech Stack

* **API Framework**: FastAPI, Uvicorn, Pydantic v2
* **Background Processing**: Celery (`--pool=solo`), Redis
* **Relational Database**: PostgreSQL 17, SQLAlchemy 2.0 (Async), AsyncPG, Alembic
* **Vector Database & ML**: Qdrant, SentenceTransformers, PyTorch (CPU), FAISS
* **Observability**: Prometheus, Grafana, `prometheus-fastapi-instrumentator`
* **Testing**: Pytest, `pytest-asyncio`, `unittest.mock`
* **Containerization**: Docker, Docker Compose

---

## Quickstart (Local Deployment)

### 1. Clone & Configure Environment
```bash
git clone https://github.com
cd ai-powered-ticket-triage-system
cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY and DB credentials
```

### 2. Download Local Embedding Model
Run the setup script once to cache the embedding model locally for offline container execution:
```bash
python app/retrieval/download_kb.py
```

### 3. Build & Launch Microservices
```bash
docker compose up -d --build
```

### 4. Initialize Database & Vector Collection
```bash
# Run database migrations
docker compose exec -e DB_HOST=postgres api alembic upgrade head

# Create Qdrant collection and ingest knowledge base articles
docker compose exec -e PYTHONPATH=. api python app/retrieval/setup_qdrant.py
docker compose exec -e PYTHONPATH=. api python app/retrieval/ingest_kb.py
```

### 5. Access Services
* **Swagger API Docs**: `http://localhost:8000/docs`
* **Prometheus Targets**: `http://localhost:9090/targets`
* **Grafana Dashboards**: `http://localhost:3000` (Default: `admin` / `admin`)

---

## Running Automated Tests
The test suite uses mocked LLM and Qdrant responses to validate JSON fallback parsing and filter recovery without consuming API credits:
```bash
docker compose exec -e PYTHONPATH=. api pytest -v tests/
```
