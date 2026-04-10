from collections.abc import Callable
from functools import wraps
from typing import Any

from fastapi import HTTPException

from app.utils.logger import log_error


def handle_route(func: Callable) -> Callable:
    """
    Decorator for async route handlers and controllers.
    - Catches unhandled exceptions
    - Logs them with trace_id extracted from kwargs
    - Re-raises as HTTPException(500) so FastAPI returns clean JSON

    Usage:
        @handle_route
        async def ingest(trace_id: str, ...):
            ...
    """
    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        trace_id = kwargs.get("trace_id", "no-trace")
        try:
            return await func(*args, **kwargs)
        except HTTPException:
            # Let FastAPI handle its own HTTP exceptions as-is
            raise
        except Exception as exc:
            log_error(
                step=f"{func.__module__}.{func.__name__}",
                trace_id=str(trace_id),
                error=exc,
            )
            raise HTTPException(status_code=500, detail="Internal server error")

    return wrapper
