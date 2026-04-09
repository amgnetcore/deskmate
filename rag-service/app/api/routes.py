import os
import httpx
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/rag")

WEAVIATE_URL = os.environ["WEAVIATE_URL"]           # e.g. http://weaviate:8080
WEAVIATE_API_KEY = os.environ["WEAVIATE_API_KEY"]   # injected via docker-compose .env

# Shared headers for every Weaviate request
_WEAVIATE_HEADERS = {
    "Authorization": f"Bearer {WEAVIATE_API_KEY}",
    "Content-Type": "application/json",
}


@router.post("/ingest")
async def ingest():
    # Placeholder — replace with real ingest logic
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{WEAVIATE_URL}/v1/.well-known/ready",
            headers=_WEAVIATE_HEADERS,
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=502, detail="Weaviate not ready")

    return {"status": "ok", "message": "Placeholder ingest response"}


@router.post("/query")
async def query():
    # Placeholder — replace with real query logic
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{WEAVIATE_URL}/v1/.well-known/ready",
            headers=_WEAVIATE_HEADERS,
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=502, detail="Weaviate not ready")

    return {"status": "ok", "message": "Placeholder query response"}
