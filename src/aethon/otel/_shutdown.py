"""
Graceful shutdown — flush + shutdown all OTel providers.

Calls force_flush(timeout_millis=5000) + shutdown() on TracerProvider,
LoggerProvider, and MeterProvider.

Sync-only: never call from a running asyncio event loop — it blocks for
up to 5s. Safe from atexit (runs after the event loop exits). If manual
shutdown is needed from async code, use asyncio.to_thread(shutdown_telemetry).

Caveats: atexit does NOT run on SIGKILL, os._exit(), or forked child
processes. Docker SIGTERM → Python clean exit → atexit fires (happy path).
"""

import logging

logger = logging.getLogger(__name__)

_FLUSH_TIMEOUT_MS = 5000  # must be < Docker's 10s stop grace period


def shutdown_telemetry() -> None:
    """Flush and shut down all OTel providers.

    Safe to call multiple times (providers handle double-shutdown).
    """
    _shutdown_tracer()
    _shutdown_logger()
    _shutdown_meter()


def _shutdown_tracer() -> None:
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider

        provider = trace.get_tracer_provider()
        if isinstance(provider, TracerProvider):
            provider.force_flush(timeout_millis=_FLUSH_TIMEOUT_MS)
            provider.shutdown()
    except Exception as exc:
        logger.warning("TracerProvider shutdown failed: %s", exc)


def _shutdown_logger() -> None:
    try:
        from opentelemetry._logs import get_logger_provider
        from opentelemetry.sdk._logs import LoggerProvider

        provider = get_logger_provider()
        if isinstance(provider, LoggerProvider):
            provider.force_flush(timeout_millis=_FLUSH_TIMEOUT_MS)
            provider.shutdown()
    except Exception as exc:
        logger.warning("LoggerProvider shutdown failed: %s", exc)


def _shutdown_meter() -> None:
    try:
        from opentelemetry import metrics
        from opentelemetry.sdk.metrics import MeterProvider

        provider = metrics.get_meter_provider()
        if isinstance(provider, MeterProvider):
            provider.force_flush(timeout_millis=_FLUSH_TIMEOUT_MS)
            provider.shutdown()
    except Exception as exc:
        logger.warning("MeterProvider shutdown failed: %s", exc)
