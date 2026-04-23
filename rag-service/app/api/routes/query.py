from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field

from app.controllers.query import query_documents
from app.utils.auth import authenticate

router = APIRouter()


class QueryRequest(BaseModel):
    query: str = Field(..., description="Natural language question to search for")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of results to return (1-20)")


class QueryResult(BaseModel):
    title: str
    content: str
    category: str
    intent_type: str
    keywords: list[str]
    source: str
    score: float


class QueryResponse(BaseModel):
    status: str
    data: dict


@router.post("/query", response_model=QueryResponse)
async def query_route(
    body: QueryRequest,
    x_request_id: str = Header(default="no-trace"),
    _auth: None = Depends(authenticate),
) -> QueryResponse:
    """
    HTTP layer only — validate request, delegate to controller, return response.
    No business logic here.
    """
    result = await query_documents(
        query_text=body.query,
        top_k=body.top_k,
        trace_id=x_request_id,
    )
    return QueryResponse(status="ok", data=result)
