"""
aethon-otel-python — §17 structured JSON logging + OTel tracer init.

Implements: aethon/infra/schemas/observability-module/v1/code-contract.json
ADR: ADR-036, ADR-023

Public API:
    configure_logging(service_name, level)  — install §17 JSON handler
    init_tracer(service_name)               — configure OTel tracer provider
    SCHEMA_VERSION                          — contract this package implements
"""

from aethon.otel._log import configure_logging
from aethon.otel._trace import init_tracer

SCHEMA_VERSION = "observability-module/v1"

__all__ = ["configure_logging", "init_tracer", "SCHEMA_VERSION"]
