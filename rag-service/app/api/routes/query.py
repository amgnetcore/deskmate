from fastapi import APIRouter, Header, Depends

from app.controllers.query import query_documents
from app.utils.auth import authenticate

router = APIRouter()


@router.post("/query")
async def query_route(
    body: dict,
    x_request_id: str = Header(default="no-trace"),
    _auth: None = Depends(authenticate),
):
    """
    HTTP layer only — parse headers, delegate to controller, return response.
    No business logic here.
    """
    result = await query_documents(query_text=body.get("query", ""), trace_id=x_request_id)
    return {"status": "ok", "data": result}
