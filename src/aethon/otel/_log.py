"""
§17 structured JSON logging handler.

Emits newline-delimited JSON to stdout. Every record includes:
  timestamp, level, service, story_id, trace_id, message, data

Log levels follow observability-module/v1/code-contract.json:
  DEBUG | INFO | WARNING | ERROR | CRITICAL  (Python standard names)
"""

import json
import logging
import sys
from datetime import datetime, timezone


class _JsonFormatter(logging.Formatter):
    """Formats every LogRecord as a single-line §17 JSON object."""

    def __init__(self, service_name: str) -> None:
        super().__init__()
        self._service = service_name

    def format(self, record: logging.LogRecord) -> str:
        data: dict = {}
        if record.exc_info:
            data["traceback"] = self.formatException(record.exc_info)
        if hasattr(record, "data") and isinstance(record.data, dict):  # type: ignore[attr-defined]
            data.update(record.data)  # type: ignore[attr-defined]

        entry = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "service": self._service,
            "story_id": getattr(record, "story_id", None),
            "trace_id": getattr(record, "trace_id", None),
            "message": record.getMessage(),
            "data": data,
        }
        return json.dumps(entry, default=str)


class _TraceFilter(logging.Filter):
    """Injects trace_id from the active OTel span into every LogRecord."""

    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "trace_id"):
            try:
                from opentelemetry import trace

                ctx = trace.get_current_span().get_span_context()
                record.trace_id = format(ctx.trace_id, "032x") if ctx.is_valid else None
            except Exception:
                record.trace_id = None
        return True


def configure_logging(service_name: str, level: int = logging.INFO) -> None:
    """Install §17 JSON handler on the root logger. Call once at startup.

    Args:
        service_name: Value for the 'service' field in every log record.
                      Use the Docker container name without 'aethon-' prefix,
                      e.g. 'webhook-receiver', 'worker-consumer'.
        level:        Root log level. Defaults to logging.INFO.
    """
    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(_JsonFormatter(service_name))
    handler.addFilter(_TraceFilter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
