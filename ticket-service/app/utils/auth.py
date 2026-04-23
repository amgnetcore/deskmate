from fastapi import Header, HTTPException

from app.core.config import config


async def authenticate(x_api_key: str = Header(...)) -> None:
    if x_api_key != config.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
