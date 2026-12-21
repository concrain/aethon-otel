"""
OTel tracer provider init.

Reads OTEL_EXPORTER_OTLP_ENDPOINT from the environment.
No-ops silently when the env var is unset (dev/test without collector).
"""

import logging
import os

logger = logging.getLogger(__name__)


def init_tracer(service_name: str, headers: dict[str, str] | None = None) -> None:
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
        provider.add_span_processor(
            BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint, insecure=True, headers=headers))
        )
        trace.set_tracer_provider(provider)
        logger.info("OTel tracer configured service=%r endpoint=%r", service_name, endpoint)
    except Exception as exc:
        logger.warning("OTel setup failed — tracing disabled: %s", exc)


def trace_all(cls):
    import functools
    import inspect

    from opentelemetry import trace

    tracer = trace.get_tracer(cls.__module__)
    for name, fn in list(vars(cls).items()):
        if name.startswith("_") or not inspect.isfunction(fn):
            continue
        span_name = f"{cls.__name__}.{name}"
        if inspect.iscoroutinefunction(fn):

            @functools.wraps(fn)
            async def awrapped(*a, _fn=fn, _n=span_name, **kw):
                with tracer.start_as_current_span(_n):
                    return await _fn(*a, **kw)

            setattr(cls, name, awrapped)
        else:

            @functools.wraps(fn)
            def wrapped(*a, _fn=fn, _n=span_name, **kw):
                with tracer.start_as_current_span(_n):
                    return _fn(*a, **kw)

            setattr(cls, name, wrapped)
    cls.__traced__ = True
    return cls
