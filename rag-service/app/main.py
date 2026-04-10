from fastapi import FastAPI

from app.api.routes.ingest import router as ingest_router
from app.api.routes.query import router as query_router

app = FastAPI(title="RAG Service")

app.include_router(ingest_router, prefix="/rag")
app.include_router(query_router, prefix="/rag")


@app.get("/health")
def health():
    return {"status": "ok", "service": "rag-service"}
