from fastapi import APIRouter, Header

from app.repositories import weaviate as weaviate_repo
from app.utils.logger import log_info

router = APIRouter()


@router.delete("/source/{source}")
async def delete_source(
    source: str,
    x_request_id: str = Header(default="no-trace"),
):
    """
    Delete all ingested documents for a given source label.
    Called by the migration script before re-ingesting fresh data.
    """
    deleted = await weaviate_repo.delete_by_source(source=source, trace_id=x_request_id)
    log_info(
        step="source_deleted",
        trace_id=x_request_id,
        data={"source": source, "deleted": deleted},
    )
    return {"status": "ok", "source": source, "deleted": deleted}
