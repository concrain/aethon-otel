"""
End-to-end integration tests for aethon-otel-python.

Validates the observability-module/v1 code-contract against real Loki + Tempo:

- test_loki_accepts_schema_17_records  — all 5 §17 levels push and query back
- test_tempo_receives_otel_trace       — spans emitted by init_tracer reach Tempo
- test_trace_id_correlation            — trace_id in log record == Tempo span trace_id

Requires:
    docker compose -f tests/integration/docker-compose.integration.yml up -d

OTEL_EXPORTER_OTLP_ENDPOINT must be set to http://localhost:4317 (Tempo gRPC).
"""

import json
import logging
import os
import time

import pytest
import requests
from opentelemetry import trace as otel_trace
from opentelemetry.sdk.trace import TracerProvider

from aethon.otel import SCHEMA_VERSION, configure_logging, init_tracer

LOKI_URL = "http://localhost:3100"
TEMPO_URL = "http://localhost:3200"
SERVICE = "otel-e2e-test"
# No silent default for infra targets — source brain/claude/env.sh (env-topology).
OTLP_ENDPOINT = os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"]

pytestmark = pytest.mark.integration


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _push_to_loki(log_line: str, level: str, ts_ns: int) -> None:
    """Push a single §17 JSON log line directly to Loki's HTTP push API."""
    payload = {
        "streams": [
            {
                "stream": {"service": SERVICE, "level": level},
                "values": [[str(ts_ns), log_line]],
            }
        ]
    }
    r = requests.post(f"{LOKI_URL}/loki/api/v1/push", json=payload, timeout=5)
    assert r.status_code == 204, f"Loki push failed {r.status_code}: {r.text}"


def _query_loki(since_ns: int, limit: int = 50) -> list[dict]:
    """Return parsed §17 records from Loki for SERVICE since since_ns."""
    r = requests.get(
        f"{LOKI_URL}/loki/api/v1/query_range",
        params={
            "query": f'{{service="{SERVICE}"}}',
            "limit": limit,
            "start": str(since_ns),
            "end": str(int(time.time() * 1e9)),
        },
        timeout=5,
    )
    assert r.status_code == 200, f"Loki query failed {r.status_code}: {r.text}"
    streams = r.json()["data"]["result"]
    records = []
    for stream in streams:
        for _ts, line in stream["values"]:
            records.append(json.loads(line))
    return records


def _query_tempo(trace_id: str, retries: int = 6, delay: float = 1.0) -> dict:
    """Fetch a trace from Tempo by trace_id, retrying until found or retries exhausted."""
    for attempt in range(retries):
        r = requests.get(f"{TEMPO_URL}/api/traces/{trace_id}", timeout=5)
        if r.status_code == 200:
            return r.json()
        if r.status_code != 404:
            raise AssertionError(f"Tempo query failed {r.status_code}: {r.text}")
        time.sleep(delay)
    raise AssertionError(f"Trace {trace_id} not found in Tempo after {retries} retries")


def _force_flush_tracer() -> None:
    """Force-flush the active SDK tracer provider (no-op on the default no-op provider)."""
    provider = otel_trace.get_tracer_provider()
    if isinstance(provider, TracerProvider):
        provider.force_flush(timeout_millis=5000)


def _schema_17_record(level: str, message: str, trace_id: str | None = None) -> dict:
    """Build a §17-compliant JSON log record."""
    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()),
        "level": level,
        "service": SERVICE,
        "story_id": None,
        "trace_id": trace_id,
        "message": message,
        "data": {},
    }


def _span_names(tempo_result: dict) -> list[str]:
    names = []
    for batch in tempo_result.get("batches", []):
        for scope_spans in batch.get("scopeSpans", []):
            for span in scope_spans.get("spans", []):
                names.append(span.get("name", ""))
    return names


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_schema_version_is_correct():
    """Sanity: SCHEMA_VERSION matches code-contract id."""
    assert SCHEMA_VERSION == "observability-module/v1"


def test_loki_accepts_schema_17_records():
    """All 5 §17 log levels can be pushed to Loki and queried back with required fields."""
    since_ns = int(time.time() * 1e9)
    levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

    for level in levels:
        record = _schema_17_record(level, f"integration test {level}")
        _push_to_loki(json.dumps(record), level, int(time.time() * 1e9))

    time.sleep(2)  # allow Loki to index

    records = _query_loki(since_ns)
    assert len(records) >= 5, f"Expected 5 records, got {len(records)}"

    required_fields = {"timestamp", "level", "service", "story_id", "trace_id", "message", "data"}
    for rec in records:
        assert required_fields.issubset(rec.keys()), f"Missing fields in: {rec}"

    found_levels = {rec["level"] for rec in records}
    assert found_levels == set(levels), f"Missing levels: {set(levels) - found_levels}"

    for rec in records:
        assert rec["service"] == SERVICE


def test_tempo_receives_otel_trace():
    """OTel spans emitted via init_tracer reach Tempo and are queryable by trace_id."""
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = OTLP_ENDPOINT
    init_tracer(SERVICE)

    tracer = otel_trace.get_tracer(SERVICE)
    trace_id: str | None = None

    with tracer.start_as_current_span("e2e-root") as root:
        with tracer.start_as_current_span("e2e-child"):
            ctx = root.get_span_context()
            trace_id = format(ctx.trace_id, "032x")

    _force_flush_tracer()

    assert trace_id is not None
    result = _query_tempo(trace_id)

    span_names = _span_names(result)
    assert "e2e-root" in span_names, f"e2e-root not found in Tempo. Spans: {span_names}"
    assert "e2e-child" in span_names, f"e2e-child not found in Tempo. Spans: {span_names}"


def test_trace_id_correlation(capsys):
    """trace_id injected into log records matches the active OTel span in Tempo."""
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = OTLP_ENDPOINT
    configure_logging(SERVICE)
    init_tracer(SERVICE)

    tracer = otel_trace.get_tracer(SERVICE)
    since_ns = int(time.time() * 1e9)

    with tracer.start_as_current_span("correlation-root"):
        logger = logging.getLogger("integration.correlation")
        logger.info("trace-id correlation check", extra={"data": {"test": "correlation"}})

    out = capsys.readouterr().out.strip()
    assert out, "No log output captured"

    # stdout may contain multiple JSON lines (e.g. init_tracer status log + test log)
    lines = [line for line in out.splitlines() if line.strip()]
    records = [json.loads(line) for line in lines]
    matching = [r for r in records if r.get("message") == "trace-id correlation check"]
    assert matching, f"Correlation message not found in output. Records: {records}"

    log_record = matching[0]
    trace_id_from_log = log_record["trace_id"]

    assert trace_id_from_log is not None, "trace_id not injected into log record"
    assert len(trace_id_from_log) == 32, f"trace_id must be 32 hex chars, got: {trace_id_from_log}"

    _push_to_loki(json.dumps(log_record), log_record["level"], since_ns + 1)
    _force_flush_tracer()

    time.sleep(2)

    # Verify Loki has the record with the correct trace_id
    loki_records = _query_loki(since_ns)
    correlation_records = [
        r for r in loki_records if r.get("message") == "trace-id correlation check"
    ]
    assert correlation_records, "Correlation log record not found in Loki"
    assert correlation_records[0]["trace_id"] == trace_id_from_log

    # Verify Tempo has the span
    tempo_result = _query_tempo(trace_id_from_log)
    span_names = _span_names(tempo_result)
    assert "correlation-root" in span_names, f"Span not in Tempo. Spans: {span_names}"
