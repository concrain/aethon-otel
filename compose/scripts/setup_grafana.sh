#!/usr/bin/env bash
# setup_grafana.sh — Configure Grafana datasources and per-service dashboard
#
# Usage: ./scripts/setup_grafana.sh <SERVICE_NAME>
#
# Environment overrides:
#   GRAFANA_URL              (default: http://localhost:3000)
#   GRAFANA_USER             (default: admin)
#   GRAFANA_ADMIN_PASSWORD   (default: admin)

set -euo pipefail

# ── Args ────────────────────────────────────────────────────────────────────
SERVICE_NAME="${1:-}"
if [[ -z "$SERVICE_NAME" ]]; then
    echo "Usage: $0 <SERVICE_NAME>"
    exit 1
fi

GRAFANA_URL="${GRAFANA_URL:?Set GRAFANA_URL — source brain/claude/env.sh (D10: no defaults for infra targets)}"
GRAFANA_USER="${GRAFANA_USER:-admin}"
GRAFANA_PASSWORD="${GRAFANA_ADMIN_PASSWORD:-admin}"
AUTH="${GRAFANA_USER}:${GRAFANA_PASSWORD}"

# ── Helpers ─────────────────────────────────────────────────────────────────

ensure_datasource() {
    local name="$1" type="$2" url="$3" uid="$4"
    shift 4
    local extra_json="${1:-}"

    echo "  Checking datasource: ${name} ..."

    # Check if datasource already exists by UID.
    local status
    status=$(curl -sf -o /dev/null -w "%{http_code}" \
        -u "${AUTH}" \
        "${GRAFANA_URL}/api/datasources/uid/${uid}" 2>/dev/null || true)

    if [[ "$status" == "200" ]]; then
        echo "  -> ${name} datasource already exists, skipping."
        return 0
    fi

    local payload
    payload=$(cat <<DSJSON
{
    "name": "${name}",
    "type": "${type}",
    "url": "${url}",
    "uid": "${uid}",
    "access": "proxy",
    "isDefault": false
    ${extra_json:+, ${extra_json}}
}
DSJSON
)

    curl -sf -X POST \
        -u "${AUTH}" \
        -H "Content-Type: application/json" \
        -d "${payload}" \
        "${GRAFANA_URL}/api/datasources" > /dev/null

    echo "  -> ${name} datasource created."
}

# ── Datasources ─────────────────────────────────────────────────────────────

echo "[1/4] Ensuring Grafana datasources ..."

ensure_datasource "Jaeger" "jaeger" "http://jaeger:16686" "jaeger"

ensure_datasource "Elasticsearch" "elasticsearch" "http://elasticsearch:9200" "elasticsearch" \
    '"database": "aethon-logs"'

ensure_datasource "Prometheus" "prometheus" "http://prometheus:9090" "prometheus" \
    '"isDefault": true'

echo "  Datasources OK."

# ── Per-service dashboard ───────────────────────────────────────────────────

echo "[2/4] Checking for existing dashboard: ${SERVICE_NAME}-overview ..."

DASH_STATUS=$(curl -sf -o /dev/null -w "%{http_code}" \
    -u "${AUTH}" \
    "${GRAFANA_URL}/api/dashboards/uid/${SERVICE_NAME}-overview" 2>/dev/null || true)

if [[ "$DASH_STATUS" == "200" ]]; then
    echo "  -> Dashboard ${SERVICE_NAME}-overview already exists, skipping."
    echo "Done."
    exit 0
fi

echo "[3/4] Creating dashboard: ${SERVICE_NAME}-overview ..."

DASHBOARD_JSON=$(cat <<DASHJSON
{
  "dashboard": {
    "uid": "${SERVICE_NAME}-overview",
    "title": "${SERVICE_NAME} Overview",
    "tags": ["otel", "${SERVICE_NAME}"],
    "timezone": "browser",
    "schemaVersion": 39,
    "panels": [
      {
        "id": 1,
        "title": "P99 Latency",
        "type": "timeseries",
        "gridPos": { "h": 8, "w": 12, "x": 0, "y": 0 },
        "targets": [
          {
            "datasource": { "type": "prometheus", "uid": "prometheus" },
            "expr": "histogram_quantile(0.99, rate(traces_span_metrics_duration_milliseconds_bucket{service_name=\"${SERVICE_NAME}\"}[5m]))",
            "legendFormat": "p99"
          }
        ]
      },
      {
        "id": 2,
        "title": "P99.9 Latency",
        "type": "timeseries",
        "gridPos": { "h": 8, "w": 12, "x": 12, "y": 0 },
        "targets": [
          {
            "datasource": { "type": "prometheus", "uid": "prometheus" },
            "expr": "histogram_quantile(0.999, rate(traces_span_metrics_duration_milliseconds_bucket{service_name=\"${SERVICE_NAME}\"}[5m]))",
            "legendFormat": "p99.9"
          }
        ]
      },
      {
        "id": 3,
        "title": "Request Rate",
        "type": "timeseries",
        "gridPos": { "h": 8, "w": 12, "x": 0, "y": 8 },
        "targets": [
          {
            "datasource": { "type": "prometheus", "uid": "prometheus" },
            "expr": "sum(rate(traces_span_metrics_duration_milliseconds_count{service_name=\"${SERVICE_NAME}\"}[5m]))",
            "legendFormat": "req/s"
          }
        ]
      },
      {
        "id": 4,
        "title": "Error Rate",
        "type": "timeseries",
        "gridPos": { "h": 8, "w": 12, "x": 12, "y": 8 },
        "targets": [
          {
            "datasource": { "type": "prometheus", "uid": "prometheus" },
            "expr": "sum(rate(traces_span_metrics_duration_milliseconds_count{service_name=\"${SERVICE_NAME}\", http_status_code=~\"5..\"}[5m]))",
            "legendFormat": "5xx/s"
          }
        ]
      }
    ]
  },
  "folderId": 0
}
DASHJSON
)

curl -sf -X POST \
    -u "${AUTH}" \
    -H "Content-Type: application/json" \
    -d "${DASHBOARD_JSON}" \
    "${GRAFANA_URL}/api/dashboards/db" > /dev/null

echo "  -> Dashboard ${SERVICE_NAME}-overview created."

echo "[4/4] Done. Dashboard URL: ${GRAFANA_URL}/d/${SERVICE_NAME}-overview"
