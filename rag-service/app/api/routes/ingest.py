from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field

from app.controllers.ingest import ingest_document
from app.utils.auth import authenticate

router = APIRouter()


class IngestRequest(BaseModel):
    text: str = Field(..., description="Raw markdown document text with '## Heading' sections")
    source: str = Field(default="handbook", description="Origin label for this document")


class IngestResponse(BaseModel):
    status: str
    data: dict


@router.post("/ingest", response_model=IngestResponse)
async def ingest_route(
    body: IngestRequest,
    x_request_id: str = Header(default="no-trace"),
    _auth: None = Depends(authenticate),
) -> IngestResponse:
    """
    HTTP layer only — validates request shape, delegates to controller.
    No business logic here.
    """
    result = await ingest_document(
        text=body.text,
        source=body.source,
        trace_id=x_request_id,
    )
    return IngestResponse(status="ok", data=result)
