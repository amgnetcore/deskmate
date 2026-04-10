import json
import os
import sys
import traceback
from datetime import datetime, timezone
from typing import Any

# Service name is fixed — every log from this process is tagged "rag-service"
# so log aggregators (Datadog, Loki, etc.) can filter by service without
# inspecting the message body.
_SERVICE = "rag-service"

# Read from env so Docker / CI can override without a code change.
# Matches LOG_LEVEL convention used in the Node.js orchestrator.
_LOG_LEVEL = os.environ.get("LOG_LEVEL", "info").lower()

# Numeric rank lets us skip below-threshold levels cheaply with one comparison.
_LEVEL_RANK = {"debug": 0, "info": 1, "warn": 2, "error": 3}
_MIN_RANK = _LEVEL_RANK.get(_LOG_LEVEL, 1)


def log(
    *,
    level: str,
    step: str,
    trace_id: str,
    data: dict[str, Any] | None = None,
    error: Exception | str | None = None,
    latency_ms: float | None = None,
) -> None:
    """
    Emit one structured JSON log line to stdout.

    All parameters are keyword-only (the * forces this) so call sites are
    explicit and refactor-safe — no positional argument surprises.

    Parameters
    ----------
    level     : "debug" | "info" | "warn" | "error"
    step      : human-readable action label, e.g. "rag_query", "weaviate_call"
    trace_id  : propagated from the orchestrator's x-request-id header —
                never generated here so the trace stays continuous across services
    data      : arbitrary key/value payload for this log line
    error     : exception object or plain string; stack trace is included
                automatically when an Exception is passed
    latency_ms: elapsed time for the operation being logged
    """
    # Skip levels below the configured threshold — keeps debug logs out of prod
    # without changing any call sites.
    if _LEVEL_RANK.get(level, 1) < _MIN_RANK:
        return

    # ISO 8601 with UTC timezone — matches the Node.js pino timestamp format
    # so both services sort correctly in a unified log view.
    timestamp = datetime.now(timezone.utc).isoformat()

    entry: dict[str, Any] = {
        "timestamp": timestamp,
        "level": level,
        "service": _SERVICE,
        "step": step,
        # Field name matches the Node.js side (camelCase) intentionally —
        # the orchestrator sets x-request-id and forwards it as traceId.
        "traceId": trace_id,
    }

    if data is not None:
        entry["data"] = data

    if latency_ms is not None:
        entry["latency_ms"] = round(latency_ms, 3)

    if error is not None:
        if isinstance(error, Exception):
            # Include the full stack so engineers don't have to guess the origin.
            entry["error"] = {
                "type": type(error).__name__,
                "message": str(error),
                # traceback.format_exc() only works inside an except block;
                # format_exception works from the exception object directly.
                "stack": "".join(
                    traceback.format_exception(type(error), error, error.__traceback__)
                ),
            }
        else:
            # Plain string errors (e.g. HTTP error messages) are stored as-is.
            entry["error"] = {"message": str(error)}

    # Print to stdout (not stderr) so Docker log drivers and log shippers
    # (Fluentd, Logstash) capture it on the standard stream.
    # ensure_ascii=False preserves unicode characters in data payloads.
    print(json.dumps(entry, ensure_ascii=False), flush=True)


# ---------------------------------------------------------------------------
# Convenience wrappers — thin aliases so call sites read naturally:
#   log_info(...)  instead of  log(level="info", ...)
# These add zero logic; they just fix the `level` argument.
# ---------------------------------------------------------------------------

def log_info(step: str, trace_id: str, **kwargs: Any) -> None:
    log(level="info", step=step, trace_id=trace_id, **kwargs)


def log_debug(step: str, trace_id: str, **kwargs: Any) -> None:
    log(level="debug", step=step, trace_id=trace_id, **kwargs)


def log_warn(step: str, trace_id: str, **kwargs: Any) -> None:
    log(level="warn", step=step, trace_id=trace_id, **kwargs)


def log_error(step: str, trace_id: str, **kwargs: Any) -> None:
    log(level="error", step=step, trace_id=trace_id, **kwargs)
