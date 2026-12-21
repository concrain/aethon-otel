"""
Unified telemetry init — traces + logs + metrics in one call.

Wires all three OTel signals and §17 JSON logging. Call once at startup.
Idempotency guard: double-init raises RuntimeError.
"""

import atexit
import logging
import os

_initialized = False

logger = logging.getLogger(__name__)


def init_telemetry(
    service_name: str, *, level: int = logging.INFO, headers: dict[str, str] | None = None
) -> None:
    """Configure traces, logs, and metrics. Call once at service startup.

    - Traces: TracerProvider + BatchSpanProcessor + OTLPSpanExporter
    - Logs: §17 JSON to stdout + LoggerProvider + OTLP export to collector
    - Metrics: MeterProvider + PeriodicExportingMetricReader + OTLPMetricExporter

    All three OTLP exporters no-op when OTEL_EXPORTER_OTLP_ENDPOINT is unset.
    §17 JSON logging to stdout is always configured regardless of endpoint.

    Registers shutdown_telemetry() via atexit (best-effort — does NOT run
    on SIGKILL, os._exit(), or forked child processes).

    Args:
        service_name: OTel 'service.name' resource attribute and §17 'service' field.
        level: Root log level. Defaults to logging.INFO.

    Raises:
        RuntimeError: If called more than once. Current init_tracer() silently
            overwrites the TracerProvider, orphaning spans in the first
            provider's BatchSpanProcessor — data loss. This guard prevents that.
    """
    global _initialized
    if _initialized:
        raise RuntimeError(
            "init_telemetry() already called. " "Double-init orphans in-flight spans/logs/metrics."
        )

    endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "")

    # 1. §17 JSON logging to stdout (always — even without collector)
    from aethon.otel._log import _configure_logging

    _configure_logging(service_name, level)

    # 2. Traces
    from aethon.otel._trace import init_tracer

    init_tracer(service_name, headers=headers)

    # 3. OTLP log export (logs → collector → Elasticsearch)
    from aethon.otel._log_export import _init_log_export

    _init_log_export(service_name, endpoint, headers=headers)

    # 4. Metrics (metrics → collector → Prometheus)
    from aethon.otel._metric import _init_metrics

    _init_metrics(service_name, endpoint, headers=headers)

    _initialized = True

    # Register graceful shutdown via atexit (best-effort)
    from aethon.otel._shutdown import shutdown_telemetry

    atexit.register(shutdown_telemetry)

    logger.info("Telemetry initialized service=%r", service_name)
