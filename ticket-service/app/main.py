from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.tickets import router as ticket_router
from app.db.session import init_db
from app.services import vector_service
from app.services.embedding_service import init_embedding_service
from app.utils.logger import log_error, log_info


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    log_info(step="startup_begin", trace_id="system", data={})
    await init_embedding_service()
    await init_db()
    await vector_service.init()
    log_info(step="startup_complete", trace_id="system", data={})
    yield
    # Shutdown
    await vector_service.close()
    log_info(step="shutdown_complete", trace_id="system", data={})


app = FastAPI(title="Ticket Service", lifespan=lifespan)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    log_error(
        step="unhandled_exception",
        trace_id=request.headers.get("x-request-id", "unknown"),
        data={"path": request.url.path, "error": str(exc)},
    )
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(ticket_router, prefix="/api")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
