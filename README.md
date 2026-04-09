# Deskmate

Multi-service skeleton: React frontend, Node.js orchestrator, Python RAG service, and Weaviate vector DB.

---

## Running the project

### Option 1: Docker (recommended)

Runs all services together — frontend, orchestrator, rag-service, and weaviate.

```bash
# First time or after dependency changes
docker-compose up --build

# Subsequent runs (no changes to Dockerfiles or deps)
docker-compose up
```

### Option 2: Local dev (JS services only)

Use this when actively developing frontend or orchestrator and want fast hot-reload without rebuilding Docker images. Requires Node.js 20+. RAG service and Weaviate still need Docker.

**Step 1 — Install all dependencies (one time)**
```bash
cd deskmate
npm install
```

**Step 2 — Start everything**
```bash
# Starts rag-service + weaviate in Docker AND Vite + ts-node-dev locally, all in one terminal
npm run dev:local
```

---

## All root-level commands

| Command | What it does |
|---|---|
| `npm install` | Installs deps for frontend + orchestrator in one shot |
| `npm run build` | Compiles orchestrator → `dist/`, builds frontend → Vite output |
| `npm run dev` | Starts Vite HMR (5173) + ts-node-dev (3000) together |
| `npm run dev:local` | Starts rag-service + weaviate in Docker AND JS services locally |
| `npm run watch` | Watches orchestrator `src/`, recompiles to `dist/` on every save |

> `rag-service` is Python — no npm commands apply to it.

---

## Services

| Service      | Port | URL                    | Notes                        |
|--------------|------|------------------------|------------------------------|
| Frontend     | 5173 | http://localhost:5173  | Vite + React + TS            |
| Orchestrator | 3000 | http://localhost:3000  | Express + TS                 |
| RAG Service  | 8000 | http://localhost:8000  | FastAPI (Python)             |
| Weaviate     | 8080 | —                      | Internal only, no host port  |

---

## Endpoints

**Orchestrator**
- `POST /api/chat` — placeholder chat (pings RAG health internally)
- `POST /api/debug` — placeholder debug
- `GET  /health`

**RAG Service**
- `POST /rag/ingest` — placeholder ingest
- `POST /rag/query` — placeholder query
- `GET  /health`

---

## Network

All services communicate over the `deskmate-net` Docker bridge network using service names as hostnames:
- Orchestrator → RAG: `http://rag-service:8000`
- RAG → Weaviate: `http://weaviate:8080`

---

## Environment variables

Copy `.env.example` to `.env` before running. Never commit `.env`.

```bash
cp .env.example .env
```

| Variable | Used by | Description |
|---|---|---|
| `WEAVIATE_API_KEY` | orchestrator, rag-service | Auth key for Weaviate |
| `WEAVIATE_API_USER` | weaviate | Username mapped to the API key |
