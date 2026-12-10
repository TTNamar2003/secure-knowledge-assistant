
# Secure Knowledge Assistant

A team-aware knowledge assistant that retrieves information from internal documents, enforces role-based access control, and generates grounded answers with source citations.

The solution supports both a REST API and an MCP (Model Context Protocol) interface. It uses a LangGraph workflow to retrieve relevant information, assess evidence, retry retrieval when necessary, and abstain when the available documents do not support an answer.

## Key Features

- **Document ingestion:** Loads Markdown documents, extracts metadata, and splits documents into section-aware chunks.
- **Semantic retrieval:** Uses Ollama embeddings and ChromaDB for vector-based document retrieval.
- **Team-based access control:** Restricts document visibility based on the authenticated user's team.
- **Version-aware retrieval:** Considers document versions when retrieving information.
- **Reranking:** Uses a Cross-Encoder model to improve the relevance of retrieved results.
- **Grounded responses:** Generates answers using retrieved document content and provides source citations.
- **Evidence validation:** Uses LangGraph to assess retrieved evidence, retry retrieval once when needed, and abstain when evidence is insufficient.
- **REST API:** Exposes a protected `POST /ask` endpoint through FastAPI.
- **MCP integration:** Exposes knowledge retrieval functionality through MCP tools.
- **Audit logging:** Records MCP tool calls and `POST /ask` requests (team, query, outcome) in `logs/mcp_audit.log` without logging raw API keys.

## Assignment POC scope

This repository implements the **Secure Knowledge Assistant** individual project as a proof of concept:

| Deliverable | Status |
|---|---|
| Section-aware ingestion, embeddings, reranking, team metadata | Implemented under `src/rag/` and `src/vectorstore/` |
| MCP tools (`search_knowledge`, `get_document_section`, `list_sources`) | `src/mcp/server.py` |
| LangGraph agent (retrieve → assess → rewrite once → answer / abstain) | `src/agent/` |
| `POST /ask` + Docker Compose | `src/api/main.py`, `docker-compose.yml` |
| Server-side ACL + generic not-found | `src/security/access_control.py`, Chroma `where` filters |
| Evaluation report | [`docs/EVALUATION_REPORT.md`](docs/EVALUATION_REPORT.md) |

The assignment describes ~40 documents; this POC uses **12 representative Markdown files** in `data/raw/ttn-docs/` (HR, finance, and `all`-team policies, including multiple versions). The same ingestion pipeline scales to a larger corpus without code changes.

Abstention uses a single generic message (`ABSTENTION_MESSAGE` in `src/config.py`) instead of literal “I don't know,” so restricted and missing content receive the same user-facing reply.

## Architecture

```mermaid
flowchart TD
    A[User Query] --> B{Interface}
    B --> C[FastAPI POST /ask]
    B --> D[MCP Server]

    C --> E[API Key Authentication]
    D --> F[MCP API Key Middleware]

    E --> G[LangGraph Workflow]
    F --> H[MCP Tools]

    H --> I[Access Control]
    I --> JR[Knowledge Retrieval]
    G --> JR

    JR --> K[ChromaDB]
    K --> L[Cross-Encoder Reranking]
    L --> M[Evidence Assessment]

    M -->|Sufficient Evidence| N[Answer Generation]
    M -->|Insufficient Evidence| O[Rewrite Query and Retry Once]

    O --> JR
    M -->|Still insufficient| P[Abstain]

    N --> LG[LLM Judge]
    P --> LG
    LG --> Q[Response with Citations or Abstention]

    H --> S[Audit Logging]
    G --> S
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| Agent Workflow | LangGraph |
| LLM | Ollama |
| Embedding Model | nomic-embed-text |
| Chat Model | qwen3:4b |
| Vector Database | ChromaDB |
| Reranking | Sentence Transformers Cross-Encoder |
| MCP | FastMCP |
| Demo UI | Gradio (`app.py`) — REST `/ask` + MCP tools |
| Containerization | Docker and Docker Compose |

## Project Structure

```text
secure-knowledge-assistant/
│
├── data/
│   └── raw/
│       └── ttn-docs/             # Company knowledge documents
│
├── logs/                         # Application and audit logs
│
├── prompts/                      # LLM prompt templates
│
├── scripts/
│   ├── docker_ingest.py
│   ├── evaluate_assistant.py
│   ├── evaluate_retrieval.py
│   ├── evaluation_dataset.py
│   ├── inspect_ingestion.py
│   ├── run_ingestion.py
│   └── ...
│
├── src/
│   ├── agent/                    # LangGraph workflow
│   ├── api/                      # FastAPI application and authentication
│   ├── embeddings/               # Ollama embedding integration
│   ├── llm/                      # LLM client and prompt loading
│   ├── mcp/                      # MCP server and tools
│   ├── rag/                      # document_loader, chunker, ingestion, retrieval, reranker, assistant
│   ├── security/                 # Access control and audit logging
│   └── vectorstore/              # ChromaDB integration
│
├── tests/                        # Test modules
│
├── .dockerignore
├── .env.example
├── .gitignore
├── app.py                        # Unified demo UI (REST /ask + MCP tools)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Prerequisites

Install the following before running the application locally:

- Python 3.12
- Ollama
- Git
- Docker Desktop (for containerized execution)

Pull the required Ollama models:

```bash
ollama pull qwen3:4b
ollama pull nomic-embed-text
```

The Cross-Encoder model is loaded through Sentence Transformers.

## Configuration

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the following environment variables:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3:4b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
CROSS_ENCODER=cross-encoder/ms-marco-MiniLM-L-6-v2

HR_API_KEY=your_hr_api_key
FINANCE_API_KEY=your_finance_api_key
GENERAL_API_KEY=your_general_api_key
```

Use unique, securely generated API keys for each team. Never commit the actual `.env` file or real API keys to the repository.

## Local Setup

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd secure-knowledge-assistant
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Ensure Ollama is running and the required models are available.

## Document Ingestion

The assignment documents are stored in:

```text
data/raw/ttn-docs/
```

Run the ingestion script:

```bash
python scripts/docker_ingest.py
```

The ingestion pipeline:

1. Loads documents and extracts metadata.
2. Splits documents into section-aware chunks.
3. Generates embeddings using Ollama.
4. Stores document chunks and metadata in ChromaDB.

Preview loaded documents and chunk counts without embeddings:

```bash
python scripts/inspect_ingestion.py
```

If you previously ingested legacy data, delete the local `chroma_db` directory and re-run ingestion so only `secure_company_knowledge` is populated.

## Running the REST API

Start the FastAPI application:

```bash
uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

### Ask Endpoint

**Endpoint:**

```http
POST /ask
```

The endpoint requires a valid API key in the request headers.

Example request:

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_TEAM_API_KEY" \
  -d "{\"question\":\"What is the leave policy?\"}"
```

**Response** (in addition to `answer`):

| Field | Meaning |
|---|---|
| `team` | Resolved team for the API key (`hr`, `finance`, `general`) |
| `is_sufficient` | Whether the pipeline found enough evidence |
| `retry_count` | Query rewrite retries (max 1) |
| `judge` | Ollama **LLM judge** after answer/abstain: `passed`, `score` (0–1), `rationale`, `metrics` (`faithfulness`, `completeness`, `correctness`, `helpfulness`, each 0–1) |

The graph flow is: retrieve → assess → answer or abstain → **llm_judge** → end. Export a diagram with `python scripts/export_langgraph_diagram.py` → [`docs/langgraph_agent.png`](docs/langgraph_agent.png).

The authenticated API key determines the user's team. The team is not accepted from the question or request body.

## Demo UI

For presentations, use the unified Gradio demo instead of Swagger or MCP Inspector.

**Docker (recommended):**

```bash
docker compose up --build -d
```

Open **http://127.0.0.1:7860**. The sidebar lets you switch between:

| Mode | What it does |
|------|----------------|
| **REST API (`/ask`)** | Chat UI calling the LangGraph pipeline on port **8000** — each turn is logged to **Evaluation → Live REST Q&A** (team, judge, optional rule if the question matches the dataset) |
| **MCP tools** | Calls `search_knowledge`, `get_document_section`, and `list_sources` on port **8001** (`/mcp`) — raw JSON chunks/metadata |
| **Evaluation** | **Live REST Q&A**: log from your REST chat. **Dataset evaluation**: run the fixed test suite via **Run evaluation** (sidebar); LangGraph diagram in sidebar |

Paste the team **X-API-Key** in the sidebar (password field). Use the same values as `HR_API_KEY`, `FINANCE_API_KEY`, or `GENERAL_API_KEY` from your `.env`. 

**Local** (API and MCP already running on 8000 and 8001):

```bash
python app.py
```

Optional overrides:

```env
DEMO_API_BASE_URL=http://127.0.0.1:8000
DEMO_MCP_BASE_URL=http://127.0.0.1:8001
DEMO_PORT=7860
```

Opening **http://127.0.0.1:8001** in a browser without `X-API-Key` returns **401 Unauthorized** — that is expected. Use the demo UI or authenticated clients.

If MCP calls fail with **421 Invalid Host header** from Docker, rebuild after pulling the latest code: the MCP server allowlists Docker service hostnames (`mcp:8001`, etc.). Override with `MCP_ALLOWED_HOSTS` in `.env` if needed.

When running **`python app.py` on your laptop** (not the Docker `demo` container), keep `DEMO_API_BASE_URL` and `DEMO_MCP_BASE_URL` at **`http://127.0.0.1:8000`** and **`http://127.0.0.1:8001`** — do not use `http://api:8000`; that hostname only works inside Compose.

Verify backends before opening the UI:

```bash
python scripts/test_demo_clients.py
```

FastAPI interactive docs remain at `http://127.0.0.1:8000/docs` for low-level API exploration.

## Running the MCP Server

Start the MCP server:

```bash
uvicorn src.mcp.server:app --host 127.0.0.1 --port 8001
```

The MCP server exposes the following tools:

| Tool | Description |
|---|---|
| `search_knowledge` | Searches accessible knowledge documents |
| `get_document_section` | Retrieves a specific document section |
| `list_sources` | Lists documents accessible to the authenticated team |

MCP authentication uses the API key supplied through the request headers. The authenticated team determines which documents and sections can be accessed.

## Security and Access Control

The application implements team-based document access.

| Team | Document Access |
|---|---|
| HR | HR documents and documents marked for all teams |
| Finance | Finance documents and documents marked for all teams |
| General | Documents marked for all teams |

Security measures include:

- API key authentication for REST API requests.
- API key authentication middleware for MCP requests.
- Server-side team identification and access enforcement.
- Restricted documents are not exposed to unauthorized teams.
- Generic not-found behavior for inaccessible and nonexistent document sections.
- Audit logging of MCP tool calls, `POST /ask` (`post_ask`), and outcomes in `logs/mcp_audit.log`.
- API keys are not written to audit logs.

## Evaluation and Testing

Committed results: **[`docs/EVALUATION_REPORT.md`](docs/EVALUATION_REPORT.md)** (retrieval MRR / Precision@5, access control, answer and abstention pass rates).

Regenerate the report (requires Ollama, ingested ChromaDB, and dependencies from `requirements.txt`):

```bash
# Local (from repo root, PYTHONPATH=. )
python scripts/evaluate_retrieval.py --output docs/EVALUATION_REPORT.md

# Or via Docker (uses compose volumes and Ollama)
docker compose run --rm -v "./docs:/app/docs" api \
  python scripts/evaluate_retrieval.py --output docs/EVALUATION_REPORT.md
```

Dataset: `scripts/evaluation_dataset.py`. Full pipeline runner: `scripts/evaluate_retrieval.py`. `scripts/evaluate_assistant.py` is a single-question smoke test only.

Run unit tests:

```bash
python -m pytest tests -q
```

### Manual smoke tests (requires Ollama and ingested ChromaDB)

```bash
python scripts/docker_ingest.py
uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

Optional MCP server:

```bash
uvicorn src.mcp.server:app --host 127.0.0.1 --port 8001
```

Use the [Demo UI](#demo-ui) at `http://127.0.0.1:7860` for interactive demos.

## Docker Setup

Build and start the services using Docker Compose:

```bash
docker compose up --build -d
```

Check running services:

```bash
docker compose ps
```

The configured services include:

| Service | Port |
|---|---|
| Demo UI | 7860 |
| REST API | 8000 |
| MCP Server | 8001 |
| Ollama | 11434 |

The Docker Compose setup provisions the required Ollama models and prepares the knowledge collections before starting the API and MCP services.

Stop the services:

```bash
docker compose down
```

## Notes

- Knowledge documents live under `data/raw/ttn-docs/` only.
- `app.py` is the demo UI only; production-style access uses `src.api.main` (`POST /ask`) and `src.mcp.server`.
- The REST API and MCP server use the same document access-control rules.
- The assistant abstains when evidence is insufficient and cites retrieved document sections in answers.
