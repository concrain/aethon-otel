"""
aethon-otel-python — unified telemetry init.

Implements: observability-module/v2 (infra/sidecar/schemas)
ADR: ADR-036, ADR-023

Public API:
    init_telemetry(service_name, *, level)  — traces + logs + metrics in one call
    shutdown_telemetry()                    — flush + shutdown all providers
    story_id_ctx                            — ContextVar for story_id injection
    SCHEMA_VERSION                          — contract identifier
"""

from aethon.otel._headers import openobserve_headers
from aethon.otel._init import init_telemetry
from aethon.otel._log import story_id_ctx
from aethon.otel._shutdown import shutdown_telemetry
from aethon.otel._trace import trace_all

SCHEMA_VERSION = "observability-module/v2"

__all__ = [
    "openobserve_headers",
    "init_telemetry",
    "shutdown_telemetry",
    "trace_all",
    "story_id_ctx",
    "SCHEMA_VERSION",
]
