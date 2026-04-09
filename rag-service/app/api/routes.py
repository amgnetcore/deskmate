from fastapi import APIRouter

router = APIRouter(prefix="/rag")


@router.post("/ingest")
def ingest():
    return {"status": "ok", "message": "Placeholder ingest response"}


@router.post("/query")
def query():
    return {"status": "ok", "message": "Placeholder query response"}
