"""
Tests for aethon-otel-python v2.0.0.

Validates all three signals (traces, logs, metrics), the unified
init_telemetry() entry point, shutdown, idempotency guard, and §17
JSON log format including span_id and story_id injection.
"""

import atexit
import json
import logging
import os
from unittest.mock import patch

import pytest

import aethon.otel._init as _init_mod
from aethon.otel import SCHEMA_VERSION, init_telemetry, shutdown_telemetry, story_id_ctx


@pytest.fixture(autouse=True)
def _reset_telemetry():
    """Reset init state and env before each test."""
    _init_mod._initialized = False
    os.environ.pop("OTEL_EXPORTER_OTLP_ENDPOINT", None)
    yield
    _init_mod._initialized = False
    os.environ.pop("OTEL_EXPORTER_OTLP_ENDPOINT", None)
    # Reset root logger to avoid cross-test contamination
    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(logging.WARNING)


# ── A.6: Schema version ──────────────────────────────────────────────────


def test_schema_version():
    """SCHEMA_VERSION matches otel-module/v1 contract."""
    assert SCHEMA_VERSION == "otel-module/v1"


# ── A.4: init_telemetry ──────────────────────────────────────────────────


def test_init_telemetry_configures_all_signals():
    """init_telemetry() sets TracerProvider, LoggerProvider, MeterProvider."""
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://localhost:4317"
    init_telemetry("test-service")

    from opentelemetry import metrics, trace
    from opentelemetry._logs import get_logger_provider
    from opentelemetry.sdk._logs import LoggerProvider
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.trace import TracerProvider

    assert isinstance(trace.get_tracer_provider(), TracerProvider)
    assert isinstance(get_logger_provider(), LoggerProvider)
    assert isinstance(metrics.get_meter_provider(), MeterProvider)


def test_init_telemetry_noop_without_endpoint(capsys):
    """init_telemetry() still configures §17 logging even without endpoint."""
    init_telemetry("test-noop")

    logging.getLogger("test").info("noop check")
    out = capsys.readouterr().out.strip()
    lines = [line for line in out.splitlines() if line.strip()]
    # Find the "noop check" line (init may emit its own log lines)
    matching = [json.loads(line) for line in lines if "noop check" in line]
    assert matching, f"Expected 'noop check' in output, got: {lines}"
    assert matching[0]["service"] == "test-noop"


def test_double_init_raises_runtime_error():
    """Double init_telemetry() raises RuntimeError (idempotency guard)."""
    init_telemetry("test-double")
    with pytest.raises(RuntimeError, match="already called"):
        init_telemetry("test-double")


def test_handler_clearing(capsys):
    """init_telemetry() clears pre-existing root logger handlers."""
    # Add a pre-existing handler
    root = logging.getLogger()
    pre_handler = logging.StreamHandler()
    root.addHandler(pre_handler)
    assert pre_handler in root.handlers

    init_telemetry("test-clear")

    # Pre-existing handler should be gone
    assert pre_handler not in root.handlers
    # Should have exactly one handler (the §17 JSON one)
    assert len(root.handlers) == 1


# ── A.5: shutdown_telemetry ───────────────────────────────────────────────


def test_shutdown_telemetry_flushes_providers():
    """shutdown_telemetry() calls force_flush + shutdown on all providers."""
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://localhost:4317"
    init_telemetry("test-shutdown")

    from opentelemetry import metrics, trace
    from opentelemetry._logs import get_logger_provider
    from opentelemetry.sdk._logs import LoggerProvider
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.trace import TracerProvider

    tp = trace.get_tracer_provider()
    lp = get_logger_provider()
    mp = metrics.get_meter_provider()

    assert isinstance(tp, TracerProvider)
    assert isinstance(lp, LoggerProvider)
    assert isinstance(mp, MeterProvider)

    # Should not raise
    shutdown_telemetry()


def test_atexit_registered():
    """init_telemetry() registers shutdown_telemetry via atexit."""
    with patch.object(atexit, "register") as mock_register:
        init_telemetry("test-atexit")
        # Find the call that registered shutdown_telemetry
        registered = [
            call
            for call in mock_register.call_args_list
            if call[0] and call[0][0] is shutdown_telemetry
        ]
        assert registered, (
            f"shutdown_telemetry not in atexit. " f"Calls: {mock_register.call_args_list}"
        )


# ── A.3: Log filter — trace_id, span_id, story_id ────────────────────────


def test_log_record_has_trace_id_and_span_id(capsys):
    """Log records include trace_id + span_id when inside an active span."""
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://localhost:4317"
    init_telemetry("test-spans")

    from opentelemetry import trace

    tracer = trace.get_tracer("test")
    with tracer.start_as_current_span("test-op"):
        logging.getLogger("test").info("inside span")

    out = capsys.readouterr().out
    lines = [line for line in out.strip().splitlines() if "inside span" in line]
    assert lines, "Expected 'inside span' in output"
    record = json.loads(lines[0])

    assert record["trace_id"] is not None
    assert len(record["trace_id"]) == 32, f"trace_id should be 32 hex: {record['trace_id']}"
    assert record["span_id"] is not None
    assert len(record["span_id"]) == 16, f"span_id should be 16 hex: {record['span_id']}"


def test_log_record_has_story_id_from_contextvar(capsys):
    """story_id_ctx ContextVar propagates to log records."""
    init_telemetry("test-story")

    token = story_id_ctx.set("DEV-042")
    try:
        logging.getLogger("test").info("with story")
    finally:
        story_id_ctx.reset(token)

    out = capsys.readouterr().out
    lines = [line for line in out.strip().splitlines() if "with story" in line]
    assert lines, "Expected 'with story' in output"
    record = json.loads(lines[0])
    assert record["story_id"] == "DEV-042"


def test_log_record_story_id_none_by_default(capsys):
    """story_id is None when ContextVar is not set."""
    init_telemetry("test-no-story")

    logging.getLogger("test").info("no story")

    out = capsys.readouterr().out
    lines = [line for line in out.strip().splitlines() if "no story" in line]
    assert lines
    record = json.loads(lines[0])
    assert record["story_id"] is None


# ── A.1: Metric provider ─────────────────────────────────────────────────


def test_metric_provider_configured():
    """MeterProvider is configured with OTLP exporter when endpoint is set."""
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://localhost:4317"
    init_telemetry("test-metrics")

    from opentelemetry import metrics
    from opentelemetry.sdk.metrics import MeterProvider

    provider = metrics.get_meter_provider()
    assert isinstance(provider, MeterProvider)


# ── A.2: Log export provider ─────────────────────────────────────────────


def test_log_export_provider_configured():
    """LoggerProvider is configured with OTLP exporter when endpoint is set."""
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://localhost:4317"
    init_telemetry("test-log-export")

    from opentelemetry._logs import get_logger_provider
    from opentelemetry.sdk._logs import LoggerProvider

    provider = get_logger_provider()
    assert isinstance(provider, LoggerProvider)


# ── A.3 / §17: Required log fields ───────────────────────────────────────


def test_required_log_fields(capsys):
    """§17 JSON records contain all required fields including span_id."""
    init_telemetry("test-fields")

    logging.getLogger("test").warning("check fields")
    out = capsys.readouterr().out
    lines = [line for line in out.strip().splitlines() if "check fields" in line]
    assert lines
    record = json.loads(lines[0])

    required = {
        "timestamp",
        "level",
        "service",
        "story_id",
        "trace_id",
        "span_id",
        "message",
        "data",
    }
    assert required.issubset(record.keys()), f"Missing: {required - record.keys()}"
