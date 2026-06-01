"""
§17 structured JSON logging handler.

Emits newline-delimited JSON to stdout. Every record includes:
  timestamp, level, service, story_id, trace_id, span_id, message, data

Log levels follow otel-module/v1 contract:
  DEBUG | INFO | WARNING | ERROR | CRITICAL  (Python standard names)
"""

import json
import logging
import sys
from contextvars import ContextVar
from datetime import datetime, timezone

# Services set this once per request/story. All logs carry it automatically.
# Propagates through asyncio.create_task() and asyncio.to_thread().
# Does NOT propagate through loop.run_in_executor() — story_id will be
# None in thread-pool logs. This is a Python limitation, not a bug.
story_id_ctx: ContextVar[str | None] = ContextVar("story_id", default=None)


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
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "service": self._service,
            "story_id": getattr(record, "story_id", None),
            "trace_id": getattr(record, "trace_id", None),
            "span_id": getattr(record, "span_id", None),
            "message": record.getMessage(),
            "data": data,
        }
        return json.dumps(entry, default=str)


class _OTelLogFilter(logging.Filter):
    """Injects trace_id, span_id, and story_id into every LogRecord.

    trace_id + span_id: read from the active OTel span context.
    story_id: read from story_id_ctx ContextVar.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        # trace_id + span_id from active span
        try:
            from opentelemetry import trace

            ctx = trace.get_current_span().get_span_context()
            if ctx.is_valid:
                record.trace_id = format(ctx.trace_id, "032x")
                record.span_id = format(ctx.span_id, "016x")
            else:
                record.trace_id = None
                record.span_id = None
        except Exception:
            record.trace_id = None
            record.span_id = None

        # story_id from ContextVar
        try:
            record.story_id = story_id_ctx.get()
        except Exception:
            record.story_id = None

        return True


def _configure_logging(service_name: str, level: int = logging.INFO) -> None:
    """Install §17 JSON handler on the root logger.

    Called by init_telemetry(). Not part of the public API.
    Clears all existing handlers (exclusive root logger ownership).

    Args:
        service_name: Value for the 'service' field in every log record.
        level:        Root log level. Defaults to logging.INFO.
    """
    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(_JsonFormatter(service_name))
    handler.addFilter(_OTelLogFilter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
