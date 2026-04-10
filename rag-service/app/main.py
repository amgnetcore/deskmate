from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.admin import router as admin_router
from app.api.routes.ingest import router as ingest_router
from app.api.routes.query import router as query_router
from app.repositories import weaviate as weaviate_repo
from app.utils.embeddings import init as init_embeddings
from app.utils.logger import log_error, log_info


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — initialise all dependencies before serving traffic.
    # Order matters: embeddings first (CPU only), then Weaviate (network).
    try:
        await init_embeddings()   # load all-MiniLM-L6-v2 into memory
        await weaviate_repo.init() # connect + ensure schema
        log_info(step="startup_complete", trace_id="system")
    except Exception as exc:
        log_error(step="startup_failed", trace_id="system", error=exc)
        raise

    yield

    # Shutdown — close Weaviate connection cleanly
    await weaviate_repo.close()
    log_info(step="shutdown_complete", trace_id="system")


app = FastAPI(title="RAG Service", lifespan=lifespan)

app.include_router(ingest_router, prefix="/rag")
app.include_router(query_router, prefix="/rag")
app.include_router(admin_router, prefix="/rag")


@app.get("/health")
def health():
    return {"status": "ok", "service": "rag-service"}
