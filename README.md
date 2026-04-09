# Deskmate

Multi-service skeleton. Start everything with:

```bash
docker-compose up --build
```

## Services

| Service       | Port | URL                        |
|---------------|------|----------------------------|
| Frontend      | 5173 | http://localhost:5173      |
| Orchestrator  | 3000 | http://localhost:3000      |
| RAG Service   | 8000 | http://localhost:8000      |
| Weaviate      | 8080 | http://localhost:8080      |

## Endpoints

**Orchestrator**
- `POST /api/chat` — placeholder chat
- `POST /api/debug` — placeholder debug
- `GET  /health`

**RAG Service**
- `POST /rag/ingest` — placeholder ingest
- `POST /rag/query` — placeholder query
- `GET  /health`

## Network

All services communicate over the `deskmate-net` Docker bridge network using service names as hostnames.
