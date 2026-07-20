#!/usr/bin/env bash
# setup_kibana.sh — Create Kibana data view for OTLP logs
#
# Usage: ./scripts/setup_kibana.sh
#
# Environment overrides:
#   KIBANA_URL   (default: http://localhost:5601)

set -euo pipefail

KIBANA_URL="${KIBANA_URL:?Set KIBANA_URL — source brain/claude/env.sh (D10: no defaults for infra targets)}"
DATA_VIEW_ID="aethon-logs"
INDEX_PATTERN="aethon-logs"
TIME_FIELD="@timestamp"

# ── Check if data view already exists ───────────────────────────────────────

echo "[1/2] Checking for existing data view: ${DATA_VIEW_ID} ..."

EXISTING=$(curl -sf -o /dev/null -w "%{http_code}" \
    -H "kbn-xsrf: true" \
    "${KIBANA_URL}/api/data_views/data_view/${DATA_VIEW_ID}" 2>/dev/null || true)

if [[ "$EXISTING" == "200" ]]; then
    echo "  -> Data view '${DATA_VIEW_ID}' already exists, skipping."
    echo "Done."
    exit 0
fi

# ── Create data view ───────────────────────────────────────────────────────

echo "[2/2] Creating data view: ${DATA_VIEW_ID} ..."

PAYLOAD=$(cat <<DVJSON
{
  "data_view": {
    "id": "${DATA_VIEW_ID}",
    "title": "${INDEX_PATTERN}",
    "timeFieldName": "${TIME_FIELD}",
    "name": "Aethon OTLP Logs",
    "fieldFormats": {
      "resource.service.name": { "id": "string" },
      "severity_text": { "id": "string" },
      "body": { "id": "string" },
      "trace_id": { "id": "string" },
      "span_id": { "id": "string" }
    }
  }
}
DVJSON
)

curl -sf -X POST \
    -H "kbn-xsrf: true" \
    -H "Content-Type: application/json" \
    -d "${PAYLOAD}" \
    "${KIBANA_URL}/api/data_views/data_view" > /dev/null

echo "  -> Data view '${DATA_VIEW_ID}' created."
echo "Done. Kibana data view URL: ${KIBANA_URL}/app/management/kibana/dataViews"
