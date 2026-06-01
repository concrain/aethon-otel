"""
OTLP log export — LoggerProvider + BatchLogRecordProcessor.

Sends structured logs to the OTel collector via gRPC.
Reads OTEL_EXPORTER_OTLP_ENDPOINT from the environment.
No-ops silently when the env var is unset (dev/test without collector).
"""

import logging

logger = logging.getLogger(__name__)


def _init_log_export(service_name: str, endpoint: str) -> object | None:
    """Configure the global OTel LoggerProvider for OTLP export.

    Called by init_telemetry(). Not part of the public API.

    Args:
        service_name: Value for the OTel 'service.name' resource attribute.
        endpoint: OTLP gRPC endpoint (e.g. http://otel-collector:4317).

    Returns:
        The LoggerProvider if configured, None if skipped.
    """
    if not endpoint:
        logger.debug(
            "OTEL_EXPORTER_OTLP_ENDPOINT not set — log export disabled"
        )
        return None
    try:
        from opentelemetry._logs import set_logger_provider
        from opentelemetry.exporter.otlp.proto.grpc._log_exporter import (
            OTLPLogExporter,
        )
        from opentelemetry.sdk._logs import LoggerProvider
        from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
        from opentelemetry.sdk.resources import Resource

        from opentelemetry.sdk._logs import LoggingHandler

        resource = Resource.create({"service.name": service_name})
        provider = LoggerProvider(resource=resource)
        exporter = OTLPLogExporter(endpoint=endpoint, insecure=True)
        provider.add_log_record_processor(BatchLogRecordProcessor(exporter))
        set_logger_provider(provider)

        # Bridge Python logging → OTel LoggerProvider → OTLP collector.
        # This makes every Python log record also flow through the OTel
        # pipeline as an OTLP log, in addition to the §17 JSON stdout.
        otel_handler = LoggingHandler(
            level=logging.NOTSET, logger_provider=provider
        )
        logging.getLogger().addHandler(otel_handler)

        logger.info(
            "OTel log export configured service=%r endpoint=%r",
            service_name,
            endpoint,
        )
        return provider
    except Exception as exc:
        logger.warning(
            "OTel log export setup failed — log export disabled: %s", exc
        )
        return None
