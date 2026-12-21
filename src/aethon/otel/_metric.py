"""
OTLP metric export — MeterProvider + PeriodicExportingMetricReader.

Reads OTEL_EXPORTER_OTLP_ENDPOINT from the environment.
No-ops silently when the env var is unset (dev/test without collector).
"""

import logging

logger = logging.getLogger(__name__)


USAGE_METRICS = (
    {  # the usage every service reports: its CPU, its memory, the host's bytes over the wire
        "process.runtime.cpu.time": ["user", "system"],
        "process.runtime.memory": ["rss", "vms"],
        "process.runtime.thread_count": None,
        "system.network.io": ["transmit", "receive"],
    }
)


def _init_metrics(
    service_name: str, endpoint: str, headers: dict[str, str] | None = None
) -> object | None:
    """Configure the global OTel MeterProvider.

    Called by init_telemetry(). Not part of the public API.

    Args:
        service_name: Value for the OTel 'service.name' resource attribute.
        endpoint: OTLP gRPC endpoint (e.g. http://gitlab-openobserve:5081).

    Returns:
        The MeterProvider if configured, None if skipped.
    """
    if not endpoint:
        logger.debug("OTEL_EXPORTER_OTLP_ENDPOINT not set — metrics disabled")
        return None
    try:
        from opentelemetry import metrics
        from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import (
            OTLPMetricExporter,
        )
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.metrics.export import (
            PeriodicExportingMetricReader,
        )
        from opentelemetry.sdk.resources import Resource

        resource = Resource.create({"service.name": service_name})
        exporter = OTLPMetricExporter(endpoint=endpoint, insecure=True, headers=headers)
        reader = PeriodicExportingMetricReader(exporter, export_interval_millis=10_000)
        provider = MeterProvider(resource=resource, metric_readers=[reader])
        metrics.set_meter_provider(provider)
        from opentelemetry.instrumentation.system_metrics import SystemMetricsInstrumentor

        SystemMetricsInstrumentor(config=USAGE_METRICS).instrument(meter_provider=provider)
        logger.info(
            "OTel metrics configured service=%r endpoint=%r",
            service_name,
            endpoint,
        )
        return provider
    except Exception as exc:
        logger.warning("OTel metrics setup failed — metrics disabled: %s", exc)
        return None
