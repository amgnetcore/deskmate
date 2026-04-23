"""
Ticket business logic.
Orchestrates: DB (SQLAlchemy async) + Vector (Weaviate) operations.
"""
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import config
from app.db.models import Ticket
from app.schemas.ticket_schema import (
    CreateTicketRequest,
    TicketPriority,
    TicketStatus,
)
from app.services import embedding_service as emb
from app.services import vector_service as vec
from app.utils.logger import log_info, log_warn
from app.utils.route_handler import handle_route


@handle_route
async def create_ticket(
    body: CreateTicketRequest,
    session: AsyncSession,
    trace_id: str,
) -> dict:
    """
    1. Embed the combined title + description text.
    2. Check Weaviate for an existing ticket with similarity >= threshold.
    3a. If duplicate found → return it with action="duplicate_found".
    3b. If new → persist to SQLite and index in Weaviate → return with action="created".
    """
    combined_text = f"{body.title}. {body.description}"
    vector = await emb.get_embedding_service().embed(combined_text)

    # --- Dedup check ----------------------------------------------------------
    similar = await vec.find_similar(
        vector=vector,
        threshold=config.SIMILARITY_THRESHOLD,
        trace_id=trace_id,
    )
    if similar:
        log_warn(
            step="ticket_duplicate_detected",
            trace_id=trace_id,
            data={"similar_ticket_id": similar.get("ticket_id"), "score": similar.get("score")},
        )
        return {
            "action": "duplicate_found",
            "message": "A similar ticket already exists.",
            "similar_ticket": similar,
        }

    # --- Create ---------------------------------------------------------------
    ticket_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)

    db_ticket = Ticket(
        ticket_id=ticket_id,
        title=body.title,
        description=body.description,
        status=TicketStatus.open,
        priority=body.priority,
        tags=body.tags,
        created_at=now,
        updated_at=now,
    )
    session.add(db_ticket)
    await session.commit()
    await session.refresh(db_ticket)

    # Index in Weaviate — store metadata alongside vector
    weaviate_props = {
        "ticket_id":   ticket_id,
        "title":       body.title,
        "description": body.description,
        "status":      TicketStatus.open,
        "priority":    body.priority,
        "tags":        body.tags,
        "created_at":  now.isoformat(),
    }
    await vec.insert_ticket(
        ticket_id=ticket_id,
        properties=weaviate_props,
        vector=vector,
        trace_id=trace_id,
    )

    log_info(
        step="ticket_created",
        trace_id=trace_id,
        data={"ticket_id": ticket_id, "priority": body.priority},
    )

    return {
        "action":  "created",
        "ticket":  _to_dict(db_ticket),
    }


@handle_route
async def update_ticket_status(
    ticket_id: str,
    new_status: TicketStatus,
    session: AsyncSession,
    trace_id: str,
) -> dict:
    """
    Update ticket status in SQLite and Weaviate.
    No re-embedding — status is metadata only.
    """
    result = await session.execute(
        select(Ticket).where(Ticket.ticket_id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    if ticket is None:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")

    ticket.status = new_status
    ticket.updated_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(ticket)

    # Best-effort Weaviate sync — don't fail the request if vector update fails
    try:
        await vec.update_ticket_status(
            ticket_id=ticket_id,
            new_status=new_status,
            trace_id=trace_id,
        )
    except Exception as exc:
        log_warn(
            step="vector_status_sync_failed",
            trace_id=trace_id,
            data={"ticket_id": ticket_id, "error": str(exc)},
        )

    log_info(
        step="ticket_status_updated",
        trace_id=trace_id,
        data={"ticket_id": ticket_id, "status": new_status},
    )
    return {"ticket": _to_dict(ticket)}


@handle_route
async def search_tickets(
    query: str,
    top_k: int,
    status_filter: str | None,
    session: AsyncSession,
    trace_id: str,
) -> dict:
    """
    Hybrid search: embed query → Weaviate hybrid (BM25 + vector) → return ranked results.
    Optional status filter narrows results before fusion.
    """
    vector = await emb.get_embedding_service().embed(query)

    hits = await vec.hybrid_search(
        query=query,
        vector=vector,
        top_k=top_k,
        status_filter=status_filter,
        trace_id=trace_id,
    )

    log_info(
        step="ticket_search_complete",
        trace_id=trace_id,
        data={"query": query, "hits": len(hits), "status_filter": status_filter},
    )
    return {
        "query":        query,
        "result_count": len(hits),
        "results":      hits,
    }


@handle_route
async def find_similar_ticket(
    description: str,
    threshold: float,
    status_filter: str | None,
    trace_id: str,
) -> dict:
    """
    Find the most similar ticket to the description using cosine similarity (near_vector).
    Unlike hybrid search, this uses an absolute threshold so unrelated tickets are never returned.
    """
    vector = await emb.get_embedding_service().embed(description)

    hit = await vec.find_similar(
        vector=vector,
        threshold=threshold,
        trace_id=trace_id,
    )

    # Apply optional status filter after vector check
    if hit and status_filter and hit.get("status") != status_filter:
        hit = None

    log_info(
        step="ticket_find_similar_complete",
        trace_id=trace_id,
        data={"found": hit is not None, "threshold": threshold},
    )
    return {"match": hit}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _to_dict(ticket: Ticket) -> dict:
    return {
        "ticket_id":   ticket.ticket_id,
        "title":       ticket.title,
        "description": ticket.description,
        "status":      ticket.status,
        "priority":    ticket.priority,
        "tags":        ticket.tags,
        "created_at":  ticket.created_at.isoformat(),
        "updated_at":  ticket.updated_at.isoformat(),
    }
