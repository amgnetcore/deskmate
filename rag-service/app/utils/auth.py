from fastapi import Header, HTTPException


async def authenticate(authorization: str = Header(default="")) -> None:
    """
    Placeholder — validate JWT or API key here.
    Raise HTTPException(401) if invalid.
    Use as a FastAPI dependency: Depends(authenticate)
    """
    pass


async def authorize(role: str = "user") -> None:
    """
    Placeholder — check role/permissions here.
    Raise HTTPException(403) if unauthorized.
    Use as a FastAPI dependency: Depends(authorize)
    """
    pass
