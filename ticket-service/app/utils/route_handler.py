import functools
import traceback

from fastapi import HTTPException

from app.utils.logger import log_error


def handle_route(fn):
    """
    Decorator for controller functions.
    - Passes through HTTPException unchanged.
    - Catches all other exceptions, logs them, and raises HTTP 500.
    """
    @functools.wraps(fn)
    async def wrapper(*args, **kwargs):
        try:
            return await fn(*args, **kwargs)
        except HTTPException:
            raise
        except Exception as exc:
            trace_id = kwargs.get("trace_id", "unknown")
            log_error(
                step=f"{fn.__name__}_unhandled_error",
                trace_id=trace_id,
                data={"error": str(exc), "traceback": traceback.format_exc()},
            )
            raise HTTPException(status_code=500, detail="Internal server error")

    return wrapper
