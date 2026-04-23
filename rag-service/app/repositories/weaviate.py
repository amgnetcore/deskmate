import asyncio
from urllib.parse import urlparse

import weaviate
from weaviate.auth import AuthApiKey
from weaviate.classes.config import DataType, Property
from weaviate.classes.query import Filter, MetadataQuery

from app.core.config import config
from app.utils.logger import log_debug, log_info, log_warn

_COLLECTION = "KBArticle"

# Module-level client — initialised once at startup via init(), closed at shutdown.
_client: weaviate.WeaviateClient | None = None


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

def _build_client() -> weaviate.WeaviateClient:
    """Create and return a connected Weaviate sync client."""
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
    """Create the KBArticle collection if it does not exist."""
    client = _require_client()
    if client.collections.exists(_COLLECTION):
        return

    client.collections.create(
        name=_COLLECTION,
        properties=[
            Property(name="title",       data_type=DataType.TEXT),
            Property(name="content",     data_type=DataType.TEXT),
            Property(name="category",    data_type=DataType.TEXT),
            Property(name="intent_type", data_type=DataType.TEXT),
            Property(name="keywords",    data_type=DataType.TEXT_ARRAY),
            Property(name="source",      data_type=DataType.TEXT),
            Property(name="hash",        data_type=DataType.TEXT),
        ],
    )
    log_info(step="weaviate_schema_created", trace_id="system", data={"collection": _COLLECTION})


async def init() -> None:
    """
    Connect to Weaviate and ensure the schema exists.
    Called once from FastAPI lifespan at startup.
    Runs blocking SDK calls in a thread pool via asyncio.to_thread.
    """
    global _client
    _client = await asyncio.to_thread(_build_client)
    await asyncio.to_thread(_ensure_schema)
    log_info(step="weaviate_connected", trace_id="system", data={"url": config.WEAVIATE_URL})


async def close() -> None:
    """Disconnect cleanly. Called from FastAPI lifespan on shutdown."""
    global _client
    if _client is not None:
        await asyncio.to_thread(_client.close)
        _client = None


def _require_client() -> weaviate.WeaviateClient:
    if _client is None:
        raise RuntimeError("Weaviate client is not initialised — was init() called?")
    return _client


# ---------------------------------------------------------------------------
# Operations
# ---------------------------------------------------------------------------

async def hash_exists(content_hash: str, trace_id: str) -> bool:
    """
    Return True if a KBArticle with this hash is already stored.
    Uses a property filter so only one object is fetched at most.
    """
    def _query() -> bool:
        collection = _require_client().collections.get(_COLLECTION)
        result = collection.query.fetch_objects(
            filters=Filter.by_property("hash").equal(content_hash),
            limit=1,
        )
        return len(result.objects) > 0

    exists = await asyncio.to_thread(_query)
    log_debug(
        step="weaviate_hash_check",
        trace_id=trace_id,
        data={"hash": content_hash[:12] + "...", "exists": exists},
    )
    return exists


async def delete_by_source(source: str, trace_id: str) -> int:
    """
    Delete all KBArticle objects matching the given source label.
    Returns the count of deleted objects.
    Used by the migration script to wipe stale data before re-ingesting.
    """
    def _delete() -> int:
        collection = _require_client().collections.get(_COLLECTION)
        result = collection.data.delete_many(
            where=Filter.by_property("source").equal(source),
        )
        return result.successful

    count = await asyncio.to_thread(_delete)
    log_info(
        step="weaviate_delete_by_source",
        trace_id=trace_id,
        data={"source": source, "deleted": count},
    )
    return count


async def semantic_search(
    vector: list[float],
    top_k: int,
    trace_id: str,
) -> list[dict]:
    """
    Find the top_k KBArticle objects nearest to the given query vector.
    Uses Weaviate's near_vector search — no keyword matching, pure vector similarity.

    Returns each result with its properties and a score in [0, 1] where
    1 = identical and 0 = completely dissimilar.
    Score is derived from cosine distance: score = 1 - (distance / 2).
    This works because our vectors are unit-normalised (normalize_embeddings=True).
    """
    def _search() -> list[dict]:
        collection = _require_client().collections.get(_COLLECTION)
        result = collection.query.near_vector(
            near_vector=vector,
            limit=top_k,
            return_metadata=MetadataQuery(distance=True),
        )

        hits = []
        for obj in result.objects:
            distance = obj.metadata.distance or 0.0
            score = round(1 - (distance / 2), 4)
            hits.append({
                "title":       obj.properties.get("title"),
                "content":     obj.properties.get("content"),
                "category":    obj.properties.get("category"),
                "intent_type": obj.properties.get("intent_type"),
                "keywords":    obj.properties.get("keywords", []),
                "source":      obj.properties.get("source"),
                "score":       score,
            })
        return hits

    hits = await asyncio.to_thread(_search)
    log_debug(
        step="weaviate_semantic_search",
        trace_id=trace_id,
        data={"top_k": top_k, "hits": len(hits)},
    )
    return hits


async def insert_article(article: dict, vector: list[float], trace_id: str) -> str:
    """
    Insert a single KBArticle object with its pre-computed embedding vector.
    Passing vector= explicitly bypasses Weaviate's vectorizer (which is set to
    'none') and stores our sentence-transformers embedding directly.
    Expected keys: title, content, category, intent_type, keywords, source, hash.
    """
    def _insert() -> str:
        collection = _require_client().collections.get(_COLLECTION)
        uuid = collection.data.insert(properties=article, vector=vector)
        return str(uuid)

    uuid = await asyncio.to_thread(_insert)
    log_debug(
        step="weaviate_insert",
        trace_id=trace_id,
        data={"uuid": uuid, "title": article.get("title")},
    )
    return uuid
