import json
import sys
import time

from app.core.config import config

_LEVEL_RANK = {"debug": 10, "info": 20, "warn": 30, "error": 40}
_MIN_RANK = _LEVEL_RANK.get(config.LOG_LEVEL.lower(), 20)


def _emit(level: str, *, step: str, trace_id: str, data: dict | None = None,
           latency_ms: float | None = None, **extra) -> None:
    if _LEVEL_RANK.get(level, 0) < _MIN_RANK:
        return
    record: dict = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "level": level,
        "service": "ticket-service",
        "step": step,
        "trace_id": trace_id,
    }
    if latency_ms is not None:
        record["latency_ms"] = round(latency_ms, 2)
    if data:
        record["data"] = data
    record.update(extra)
    print(json.dumps(record), file=sys.stdout, flush=True)


def log_debug(*, step: str, trace_id: str, data: dict | None = None, **kw) -> None:
    _emit("debug", step=step, trace_id=trace_id, data=data, **kw)


def log_info(*, step: str, trace_id: str, data: dict | None = None,
             latency_ms: float | None = None, **kw) -> None:
    _emit("info", step=step, trace_id=trace_id, data=data, latency_ms=latency_ms, **kw)


def log_warn(*, step: str, trace_id: str, data: dict | None = None, **kw) -> None:
    _emit("warn", step=step, trace_id=trace_id, data=data, **kw)


def log_error(*, step: str, trace_id: str, data: dict | None = None, **kw) -> None:
    _emit("error", step=step, trace_id=trace_id, data=data, **kw)
