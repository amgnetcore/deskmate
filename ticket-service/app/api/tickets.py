from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.ticket_schema import (
    CreateTicketRequest,
    FindSimilarRequest,
    GenericResponse,
    SearchTicketsRequest,
    TicketStatus,
    UpdateTicketRequest,
)
from app.services.ticket_service import (
    create_ticket,
    find_similar_ticket,
    search_tickets,
    update_ticket_status,
)
from app.utils.auth import authenticate

router = APIRouter()


@router.post("/tickets", response_model=GenericResponse)
async def create_ticket_route(
    body: CreateTicketRequest,
    x_request_id: str = Header(default="no-trace"),
    session: AsyncSession = Depends(get_session),
    _auth: None = Depends(authenticate),
) -> GenericResponse:
    """
    Create a ticket.
    - Embeds title+description and checks for duplicates (>= 0.85 similarity).
    - Returns action="duplicate_found" with the similar ticket if one exists.
    - Returns action="created" with the new ticket otherwise.
    """
    result = await create_ticket(body=body, session=session, trace_id=x_request_id)
    return GenericResponse(status="ok", data=result)


@router.patch("/tickets/{ticket_id}", response_model=GenericResponse)
async def update_ticket_route(
    ticket_id: str,
    body: UpdateTicketRequest,
    x_request_id: str = Header(default="no-trace"),
    session: AsyncSession = Depends(get_session),
    _auth: None = Depends(authenticate),
) -> GenericResponse:
    """
    Update ticket status only.
    Syncs status to Weaviate metadata without re-embedding.
    """
    result = await update_ticket_status(
        ticket_id=ticket_id,
        new_status=body.status,
        session=session,
        trace_id=x_request_id,
    )
    return GenericResponse(status="ok", data=result)


@router.post("/tickets/find-similar", response_model=GenericResponse)
async def find_similar_route(
    body: FindSimilarRequest,
    x_request_id: str = Header(default="no-trace"),
    _auth: None = Depends(authenticate),
) -> GenericResponse:
    """
    Find the most similar ticket using cosine similarity (near_vector).
    Uses an absolute threshold — returns null if nothing is genuinely similar.
    """
    result = await find_similar_ticket(
        description=body.description,
        threshold=body.threshold,
        status_filter=body.status.value if body.status else None,
        trace_id=x_request_id,
    )
    return GenericResponse(status="ok", data=result)


@router.post("/tickets/search", response_model=GenericResponse)
async def search_tickets_route(
    body: SearchTicketsRequest,
    x_request_id: str = Header(default="no-trace"),
    session: AsyncSession = Depends(get_session),
    _auth: None = Depends(authenticate),
) -> GenericResponse:
    """
    Hybrid search (BM25 + vector) with optional status filter.
    Results are ranked by Weaviate's RELATIVE_SCORE fusion.
    """
    result = await search_tickets(
        query=body.query,
        top_k=body.top_k,
        status_filter=body.status.value if body.status else None,
        session=session,
        trace_id=x_request_id,
    )
    return GenericResponse(status="ok", data=result)
