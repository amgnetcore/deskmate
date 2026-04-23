"""
Weaviate vector operations for the Ticket collection.
Uses hybrid search (BM25 + vector) for POST /tickets/search.
Uses near_vector for similarity dedup check on POST /tickets.
"""
import asyncio
from urllib.parse import urlparse

import weaviate
from tenacity import retry, stop_after_attempt, wait_exponential
from weaviate.auth import AuthApiKey
from weaviate.classes.query import Filter, HybridFusion, MetadataQuery

from app.core.config import config
from app.utils.logger import log_debug, log_info, log_warn

_COLLECTION = "Ticket"

_client: weaviate.WeaviateClient | None = None


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

def _build_client() -> weaviate.WeaviateClient:
    parsed = urlparse(config.WEAVIATE_URL)
    host = parsed.hostname or "weaviate"
    port = parsed.port or 8080
    secure = parsed.scheme == "https"

    return weaviate.connect_to_custom(
        http_host=host,
        http_port=port,
        http_secure=secure,
        grpc_host=host,
        grpc_port=50051,
        grpc_secure=secure,
        auth_credentials=AuthApiKey(config.WEAVIATE_API_KEY),
    )


def _ensure_schema() -> None:
    from weaviate.classes.config import DataType, Property
    client = _require_client()
    if client.collections.exists(_COLLECTION):
        return

    client.collections.create(
        name=_COLLECTION,
        properties=[
            Property(name="ticket_id",   data_type=DataType.TEXT),
            Property(name="title",       data_type=DataType.TEXT),
            Property(name="description", data_type=DataType.TEXT),
            Property(name="status",      data_type=DataType.TEXT),
            Property(name="priority",    data_type=DataType.TEXT),
            Property(name="tags",        data_type=DataType.TEXT_ARRAY),
            Property(name="created_at",  data_type=DataType.TEXT),
        ],
    )
    log_info(step="weaviate_ticket_schema_created", trace_id="system",
             data={"collection": _COLLECTION})


async def init() -> None:
    global _client
    _client = await asyncio.to_thread(_build_client)
    await asyncio.to_thread(_ensure_schema)
    log_info(step="weaviate_ticket_connected", trace_id="system",
             data={"url": config.WEAVIATE_URL})


async def close() -> None:
    global _client
    if _client is not None:
        await asyncio.to_thread(_client.close)
        _client = None


def _require_client() -> weaviate.WeaviateClient:
    if _client is None:
        raise RuntimeError("Weaviate client not initialised — was init() called?")
    return _client


# ---------------------------------------------------------------------------
# Operations
# ---------------------------------------------------------------------------

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def find_similar(
    vector: list[float],
    threshold: float,
    trace_id: str,
) -> dict | None:
    """
    Return the most similar ticket if its score exceeds the threshold, else None.
    Score = 1 - (cosine_distance / 2) for unit-normalised vectors.
    """
    def _search() -> dict | None:
        collection = _require_client().collections.get(_COLLECTION)
        result = collection.query.near_vector(
            near_vector=vector,
            limit=1,
            return_metadata=MetadataQuery(distance=True),
        )
        if not result.objects:
            return None
        obj = result.objects[0]
        distance = obj.metadata.distance or 2.0
        score = round(1 - (distance / 2), 4)
        if score < threshold:
            return None
        return {**obj.properties, "score": score}

    hit = await asyncio.to_thread(_search)
    log_debug(
        step="vector_similar_check",
        trace_id=trace_id,
        data={"threshold": threshold, "found": hit is not None},
    )
    return hit


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def insert_ticket(
    ticket_id: str,
    properties: dict,
    vector: list[float],
    trace_id: str,
) -> str:
    """Store a ticket with its pre-computed embedding."""
    def _insert() -> str:
        collection = _require_client().collections.get(_COLLECTION)
        uuid = collection.data.insert(properties=properties, vector=vector)
        return str(uuid)

    uuid = await asyncio.to_thread(_insert)
    log_debug(
        step="vector_ticket_inserted",
        trace_id=trace_id,
        data={"uuid": uuid, "ticket_id": ticket_id},
    )
    return uuid


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def update_ticket_status(
    ticket_id: str,
    new_status: str,
    trace_id: str,
) -> bool:
    """
    Update only the status property in Weaviate for the given ticket_id.
    No re-embedding needed — status is metadata, not part of the search vector.
    Returns True if at least one object was updated.
    """
    def _update() -> bool:
        collection = _require_client().collections.get(_COLLECTION)
        result = collection.query.fetch_objects(
            filters=Filter.by_property("ticket_id").equal(ticket_id),
            limit=1,
        )
        if not result.objects:
            log_warn(
                step="vector_ticket_not_found",
                trace_id=trace_id,
                data={"ticket_id": ticket_id},
            )
            return False
        obj = result.objects[0]
        collection.data.update(uuid=obj.uuid, properties={"status": new_status})
        return True

    updated = await asyncio.to_thread(_update)
    log_debug(
        step="vector_ticket_status_updated",
        trace_id=trace_id,
        data={"ticket_id": ticket_id, "status": new_status, "updated": updated},
    )
    return updated


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def hybrid_search(
    query: str,
    vector: list[float],
    top_k: int,
    status_filter: str | None,
    trace_id: str,
) -> list[dict]:
    """
    Hybrid search: BM25 keyword matching + vector similarity, fused with RELATIVE_SCORE.
    Optional filter by status narrows results before fusion.
    """
    def _search() -> list[dict]:
        collection = _require_client().collections.get(_COLLECTION)

        filters = None
        if status_filter:
            filters = Filter.by_property("status").equal(status_filter)

        result = collection.query.hybrid(
            query=query,
            vector=vector,
            limit=top_k,
            fusion_type=HybridFusion.RELATIVE_SCORE,
            filters=filters,
            return_metadata=MetadataQuery(score=True),
        )

        hits = []
        for obj in result.objects:
            hits.append({
                **obj.properties,
                "score": round(obj.metadata.score or 0.0, 4),
            })
        return hits

    hits = await asyncio.to_thread(_search)
    log_debug(
        step="vector_hybrid_search",
        trace_id=trace_id,
        data={"top_k": top_k, "hits": len(hits), "status_filter": status_filter},
    )
    return hits
