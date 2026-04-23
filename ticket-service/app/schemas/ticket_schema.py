from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TicketStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"


class TicketPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class CreateTicketRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10)
    priority: TicketPriority = Field(default=TicketPriority.medium)
    tags: list[str] = Field(default_factory=list, max_length=10)


class UpdateTicketRequest(BaseModel):
    status: TicketStatus


class SearchTicketsRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=10, ge=1, le=50)
    status: Optional[TicketStatus] = None


class FindSimilarRequest(BaseModel):
    description: str = Field(..., min_length=5)
    threshold: float = Field(default=0.75, ge=0.0, le=1.0)
    status: Optional[TicketStatus] = None


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------

class SimilarTicket(BaseModel):
    ticket_id: str
    title: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    score: float
    created_at: datetime


class TicketResponse(BaseModel):
    ticket_id: str
    title: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    tags: list[str]
    created_at: datetime
    updated_at: datetime


class CreateTicketResponse(BaseModel):
    status: str
    data: dict  # contains ticket or similar_ticket


class GenericResponse(BaseModel):
    status: str
    data: dict
