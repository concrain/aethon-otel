"""
OTel tracer provider init.

Reads OTEL_EXPORTER_OTLP_ENDPOINT from the environment.
No-ops silently when the env var is unset (dev/test without collector).
"""

import logging
import os

logger = logging.getLogger(__name__)


def init_tracer(service_name: str) -> None:
    """Configure the global OTel tracer provider.

    Reads OTEL_EXPORTER_OTLP_ENDPOINT. If unset, tracing is disabled
    and the function returns without error (safe for local dev).

    Args:
        service_name: Value for the OTel 'service.name' resource attribute.
                      Must match the 'service' field used in configure_logging().
    """
    endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "")
    if not endpoint:
        logger.debug("OTEL_EXPORTER_OTLP_ENDPOINT not set — tracing disabled")
        return
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        resource = Resource.create({"service.name": service_name})
        provider = TracerProvider(resource=resource)
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint)))
        trace.set_tracer_provider(provider)
        logger.info("OTel tracer configured service=%r endpoint=%r", service_name, endpoint)
    except Exception as exc:
        logger.warning("OTel setup failed — tracing disabled: %s", exc)
