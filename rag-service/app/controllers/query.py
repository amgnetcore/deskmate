import time

from fastapi import HTTPException

from app.repositories import weaviate as weaviate_repo
from app.utils.embeddings import generate_embedding
from app.utils.logger import log_info, log_warn
from app.utils.route_handler import handle_route


@handle_route
async def query_documents(query_text: str, top_k: int, trace_id: str) -> dict:
    """
    RAG query pipeline:
      1. Validate input
      2. Embed the question using the same model used during ingestion
      3. Run semantic search against Weaviate (nearest vector neighbours)
      4. Return ranked results with scores
    """
    if not query_text.strip():
        raise HTTPException(status_code=422, detail="Query text cannot be empty")

    log_info(step="query_start", trace_id=trace_id, data={"query": query_text, "top_k": top_k})
    start = time.perf_counter()

    # Embed the question — must use the same model as ingestion so vector
    # spaces are compatible. Mismatched models produce meaningless scores.
    query_vector = await generate_embedding(query_text)

    # Semantic search — Weaviate finds the top_k nearest stored vectors
    results = await weaviate_repo.semantic_search(
        vector=query_vector,
        top_k=top_k,
        trace_id=trace_id,
    )

    latency = (time.perf_counter() - start) * 1000

    log_info(
        step="query_complete",
        trace_id=trace_id,
        latency_ms=latency,
        data={"result_count": len(results), "top_score": results[0]["score"] if results else None},
    )

    return {
        "query":        query_text,
        "results":      results,
        "result_count": len(results),
    }
