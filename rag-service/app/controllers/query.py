import time

from fastapi import HTTPException

from app.repositories import weaviate as weaviate_repo
from app.utils.logger import log_info, log_warn
from app.utils.route_handler import handle_route


@handle_route
async def query_documents(query_text: str, trace_id: str) -> dict:
    """
    Business logic for RAG querying.
    Validates readiness, delegates to repository, returns results.
    """
    log_info(step="query_start", trace_id=trace_id, data={"query": query_text})

    start = time.perf_counter()

    ready = await weaviate_repo.check_ready(trace_id)
    if not ready:
        log_warn(step="weaviate_not_ready", trace_id=trace_id)
        raise HTTPException(status_code=502, detail="Weaviate not ready")

    results = await weaviate_repo.query(query_text, trace_id)

    log_info(
        step="query_complete",
        trace_id=trace_id,
        latency_ms=(time.perf_counter() - start) * 1000,
        data={"result_count": len(results)},
    )
    return {"results": results}
