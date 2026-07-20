#!/usr/bin/env bash
# smoke_test.sh — End-to-end smoke test: trace, log, metric for a service
#
# Usage: ./scripts/smoke_test.sh <SERVICE_NAME>
#
# Sends a test trace and log via OTel SDK, then verifies all three signals
# appear in Jaeger, Elasticsearch, and Prometheus.
#
# Environment overrides:
#   OTEL_EXPORTER_OTLP_ENDPOINT  (default: http://localhost:4317)
#   JAEGER_PORT                  (default: 16686)
#   ELASTICSEARCH_PORT           (default: 9200)
#   PROMETHEUS_PORT              (default: 9090)

set -euo pipefail

# ── Args ────────────────────────────────────────────────────────────────────

SERVICE_NAME="${1:-}"
if [[ -z "$SERVICE_NAME" ]]; then
    echo "Usage: $0 <SERVICE_NAME>"
    exit 1
fi

OTEL_EXPORTER_OTLP_ENDPOINT="${OTEL_EXPORTER_OTLP_ENDPOINT:?Set OTEL_EXPORTER_OTLP_ENDPOINT — source brain/claude/env.sh (D10: no defaults for infra targets)}"
JAEGER_PORT="${JAEGER_PORT:-16686}"
ELASTICSEARCH_PORT="${ELASTICSEARCH_PORT:-9200}"
PROMETHEUS_PORT="${PROMETHEUS_PORT:-9090}"

FAILURES=0

# ── Step 1: Emit test trace + log ──────────────────────────────────────────

echo "[1/4] Emitting test trace and log for service: ${SERVICE_NAME} ..."

python3 - <<PYEOF
"""Emit a single test span and log record via OTLP gRPC."""
import logging

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource

from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter

resource = Resource.create({"service.name": "${SERVICE_NAME}"})

# -- Traces --
tracer_provider = TracerProvider(resource=resource)
tracer_provider.add_span_processor(
    BatchSpanProcessor(
        OTLPSpanExporter(endpoint="${OTEL_EXPORTER_OTLP_ENDPOINT}", insecure=True)
    )
)
trace.set_tracer_provider(tracer_provider)

# -- Logs --
logger_provider = LoggerProvider(resource=resource)
logger_provider.add_log_record_processor(
    BatchLogRecordProcessor(
        OTLPLogExporter(endpoint="${OTEL_EXPORTER_OTLP_ENDPOINT}", insecure=True)
    )
)
handler = LoggingHandler(level=logging.INFO, logger_provider=logger_provider)
logger = logging.getLogger("smoke_test")
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# -- Emit --
tracer = trace.get_tracer("smoke-test")
with tracer.start_as_current_span("smoke-test-span") as span:
    span.set_attribute("test.type", "smoke")
    logger.info("smoke-test-log-marker service=%s", "${SERVICE_NAME}")

tracer_provider.shutdown()
logger_provider.shutdown()
print("  -> Trace and log emitted.")
PYEOF

# ── Step 2: Wait for propagation ───────────────────────────────────────────

echo "[2/4] Waiting 8 seconds for data propagation ..."
sleep 8

# ── Step 3: Verify signals ─────────────────────────────────────────────────

echo "[3/4] Verifying signals ..."

# -- Trace in Jaeger --
echo -n "  Jaeger trace ..."
JAEGER_RESP=$(curl -sf "http://localhost:${JAEGER_PORT}/api/traces?service=${SERVICE_NAME}&limit=1" 2>/dev/null || true)

if echo "$JAEGER_RESP" | grep -q '"traceID"'; then
    echo " PASS"
else
    echo " FAIL (no trace found for service ${SERVICE_NAME})"
    FAILURES=$((FAILURES + 1))
fi

# -- Log in Elasticsearch --
echo -n "  Elasticsearch log ..."
ES_RESP=$(curl -sf "http://localhost:${ELASTICSEARCH_PORT}/aethon-logs/_search" -H 'Content-Type: application/json' -d "{\"query\":{\"term\":{\"Resource.service.name.keyword\":\"${SERVICE_NAME}\"}},\"size\":1}" 2>/dev/null || true)

if echo "$ES_RESP" | grep -q '"hits":{"total":{"value":[1-9]'; then
    echo " PASS"
else
    echo " FAIL (no log found for service ${SERVICE_NAME})"
    FAILURES=$((FAILURES + 1))
fi

# -- Metric in Prometheus --
echo -n "  Prometheus metric ..."
PROM_RESP=$(curl -sf "http://localhost:${PROMETHEUS_PORT}/api/v1/query?query=traces_span_metrics_calls_total%7Bservice_name%3D%22${SERVICE_NAME}%22%7D" 2>/dev/null || true)

if echo "$PROM_RESP" | grep -q '"result":\[{'; then
    echo " PASS"
else
    echo " FAIL (no metric found for service ${SERVICE_NAME})"
    FAILURES=$((FAILURES + 1))
fi

# ── Step 4: Summary ────────────────────────────────────────────────────────

echo ""
echo "[4/4] Summary"

if [[ $FAILURES -eq 0 ]]; then
    echo "All 3 signals verified for ${SERVICE_NAME}."
    exit 0
else
    echo "FAIL: ${FAILURES}/3 signal(s) not found."
    exit 1
fi
