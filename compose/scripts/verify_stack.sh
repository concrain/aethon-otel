#!/usr/bin/env bash
# verify_stack.sh — Health-check all observability stack components
#
# Usage: ./scripts/verify_stack.sh
#
# Environment overrides (match docker-compose.observability.yml):
#   GRAFANA_PORT      (default: 3000)
#   PROMETHEUS_PORT   (default: 9090)
#   JAEGER_PORT       (default: 16686)
#   ELASTICSEARCH_PORT (default: 9200)
#   KIBANA_PORT       (default: 5601)
#   OTEL_METRICS_PORT (default: 8889)

set -euo pipefail

GRAFANA_PORT="${GRAFANA_PORT:-3000}"
PROMETHEUS_PORT="${PROMETHEUS_PORT:-9090}"
JAEGER_PORT="${JAEGER_PORT:-16686}"
ELASTICSEARCH_PORT="${ELASTICSEARCH_PORT:-9200}"
KIBANA_PORT="${KIBANA_PORT:-5601}"
OTEL_METRICS_PORT="${OTEL_METRICS_PORT:-8889}"

MAX_ATTEMPTS=30
SLEEP_SECONDS=2
FAILURES=0

# ── Helpers ─────────────────────────────────────────────────────────────────

wait_for() {
    local name="$1" url="$2"
    local attempt=1

    echo -n "  ${name} (${url}) ..."

    while [[ $attempt -le $MAX_ATTEMPTS ]]; do
        if curl -sf -o /dev/null "${url}" 2>/dev/null; then
            echo " OK (attempt ${attempt})"
            return 0
        fi
        sleep "$SLEEP_SECONDS"
        attempt=$((attempt + 1))
    done

    echo " FAIL (after ${MAX_ATTEMPTS} attempts)"
    return 1
}

# ── Health checks ───────────────────────────────────────────────────────────

echo "[1/2] Checking component health ..."

wait_for "Jaeger"        "http://localhost:${JAEGER_PORT}" || FAILURES=$((FAILURES + 1))
wait_for "Elasticsearch" "http://localhost:${ELASTICSEARCH_PORT}/_cluster/health" || FAILURES=$((FAILURES + 1))
wait_for "Kibana"        "http://localhost:${KIBANA_PORT}/api/status" || FAILURES=$((FAILURES + 1))
wait_for "OTel Collector" "http://localhost:${OTEL_METRICS_PORT}/metrics" || FAILURES=$((FAILURES + 1))
wait_for "Prometheus"    "http://localhost:${PROMETHEUS_PORT}/-/healthy" || FAILURES=$((FAILURES + 1))
wait_for "Grafana"       "http://localhost:${GRAFANA_PORT}/api/health" || FAILURES=$((FAILURES + 1))

# ── Span-to-metrics pipeline verification ───────────────────────────────────

echo ""
echo "[2/2] Verifying span-to-metrics pipeline ..."

echo -n "  Prometheus duration_milliseconds_bucket metric ..."
PROM_RESULT=$(curl -sf "http://localhost:${PROMETHEUS_PORT}/api/v1/query?query=duration_milliseconds_bucket" 2>/dev/null || true)

if echo "$PROM_RESULT" | grep -q '"result":\[{'; then
    echo " OK (metric found)"
else
    echo " WARN (metric not yet populated — expected if no spans sent)"
fi

# ── Summary ─────────────────────────────────────────────────────────────────

echo ""
if [[ $FAILURES -eq 0 ]]; then
    echo "All components healthy."
    exit 0
else
    echo "FAIL: ${FAILURES} component(s) did not pass health check."
    exit 1
fi
