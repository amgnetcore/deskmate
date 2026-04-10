import httpx

from app.core.config import config
from app.utils.logger import log_debug

# Shared headers for every Weaviate request
_HEADERS = {
    "Authorization": f"Bearer {config.WEAVIATE_API_KEY}",
    "Content-Type": "application/json",
}


async def check_ready(trace_id: str) -> bool:
    """Ping Weaviate readiness endpoint. Returns True if ready."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{config.WEAVIATE_URL}/v1/.well-known/ready",
            headers=_HEADERS,
        )
    log_debug(step="weaviate_ready_check", trace_id=trace_id, data={"status": resp.status_code})
    return resp.status_code == 200


async def insert(payload: dict, trace_id: str) -> dict:
    """Placeholder — insert a document into Weaviate."""
    # TODO: implement real insertion using Weaviate REST or Python client
    log_debug(step="weaviate_insert", trace_id=trace_id, data={"payload": payload})
    return {"inserted": True}


async def query(query_text: str, trace_id: str) -> list:
    """Placeholder — query Weaviate for nearest vectors."""
    # TODO: implement real vector search
    log_debug(step="weaviate_query", trace_id=trace_id, data={"query": query_text})
    return []
