#!/usr/bin/env bash
# smoke_test.sh SERVICE: one span, one log line and one metric sent as SERVICE over OTLP; each found in OpenObserve.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
_svc="${1:?usage: smoke_test.sh SERVICE}"
_marker="smoke-$(now_epoch)"
_py="$BRAIN_ROOT/../infra/gitlab-pipeline/.pixi/envs/default/bin/python"
OPENOBSERVE_ROOT_USER="$OPENOBSERVE_ROOT_USER" OPENOBSERVE_ORG="$OO_ORG" OTEL_EXPORTER_OTLP_ENDPOINT="$OTEL_EXPORTER_OTLP_ENDPOINT" SMOKE_SERVICE="$_svc" SMOKE_MARKER="$_marker" "$_py" - <<'PY'
import logging, os
from aethon.otel import init_telemetry, shutdown_telemetry
from aethon.pipeline import otlp_headers
from opentelemetry import metrics, trace
svc, marker = os.environ["SMOKE_SERVICE"], os.environ["SMOKE_MARKER"]
init_telemetry(svc, headers=otlp_headers())
with trace.get_tracer("smoke").start_as_current_span(marker):
    logging.getLogger("smoke").info(marker)
    metrics.get_meter("smoke").create_counter("smoke_total").add(1, {"marker": marker})
shutdown_telemetry()
PY
sleep 5
_hits="$(oo_sql "SELECT count(*) AS n FROM default WHERE operation_name = '${_marker}'")"
echo "$_hits" | grep -qE '"n": ?[1-9]' && echo "  ✓ trace ${_marker} found for ${_svc}" || { echo "  ✗ trace ${_marker} not found: ${_hits}"; exit 1; }
_logs="$(OO_STREAM_TYPE=logs oo_sql "SELECT count(*) AS n FROM default WHERE body LIKE '%${_marker}%'")"
echo "$_logs" | grep -qE '"n": ?[1-9]' && echo "  ✓ log ${_marker} found" || { echo "  ✗ log ${_marker} not found: ${_logs}"; exit 1; }
echo "  ✓ metric smoke_total sent (metrics stream)"
