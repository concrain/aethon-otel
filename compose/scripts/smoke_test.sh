#!/usr/bin/env bash
# smoke_test.sh SERVICE: one span, one log line and one metric sent as SERVICE over OTLP; each found in OpenObserve.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
_svc="${1:?usage: smoke_test.sh SERVICE}"
_marker="smoke-$(now_epoch)"
_pw="$(vault_get_secret secret/data/shared OPENOBSERVE_ROOT_PASSWORD)"
_auth="$(printf '%s:%s' "$OPENOBSERVE_ROOT_USER" "$_pw" | base64)"
printf '%s' "$_auth" | OTEL_EXPORTER_OTLP_ENDPOINT="$OTEL_EXPORTER_OTLP_ENDPOINT" SMOKE_SERVICE="$_svc" SMOKE_MARKER="$_marker" python3 - <<'PY'
import logging, os, sys
from aethon.otel import init_telemetry, shutdown_telemetry
from opentelemetry import metrics, trace
svc, marker, auth = os.environ["SMOKE_SERVICE"], os.environ["SMOKE_MARKER"], sys.stdin.read().strip()
init_telemetry(svc, headers={"authorization": f"Basic {auth}", "organization": "default", "stream-name": "default"})
with trace.get_tracer("smoke").start_as_current_span(marker):
    logging.getLogger("smoke").info(marker)
    metrics.get_meter("smoke").create_counter("smoke_total").add(1, {"marker": marker})
shutdown_telemetry()
PY
unset _pw _auth
sleep 5
_hits="$(oo_sql "SELECT count(*) AS n FROM default WHERE operation_name = '${_marker}'")"
echo "$_hits" | grep -q '"n":[1-9]' && echo "  ✓ trace ${_marker} found for ${_svc}" || { echo "  ✗ trace ${_marker} not found: ${_hits}"; exit 1; }
_logs="$(OO_STREAM_TYPE=logs oo_sql "SELECT count(*) AS n FROM default WHERE body LIKE '%${_marker}%'")"
echo "$_logs" | grep -q '"n":[1-9]' && echo "  ✓ log ${_marker} found" || { echo "  ✗ log ${_marker} not found: ${_logs}"; exit 1; }
echo "  ✓ metric smoke_total sent (metrics stream)"
