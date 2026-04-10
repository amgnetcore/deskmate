from fastapi import APIRouter, Header, Depends

from app.controllers.ingest import ingest_document
from app.utils.auth import authenticate

router = APIRouter()


@router.post("/ingest")
async def ingest_route(
    body: dict,
    x_request_id: str = Header(default="no-trace"),
    _auth: None = Depends(authenticate),
):
    """
    HTTP layer only — parse headers, delegate to controller, return response.
    No business logic here.
    """
    result = await ingest_document(payload=body, trace_id=x_request_id)
    return {"status": "ok", "data": result}
