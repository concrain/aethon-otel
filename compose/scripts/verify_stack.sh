#!/usr/bin/env bash
# verify_stack.sh: OpenObserve healthy, the root user can read, OTLP gRPC port open.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
for _i in $(seq 1 30); do curl -sf -m 3 "${OPENOBSERVE_URL}/healthz" | grep -q ok && break; sleep 2; done
curl -sf -m 3 "${OPENOBSERVE_URL}/healthz" | grep -q '"ok"' && echo "  ✓ openobserve healthy at ${OPENOBSERVE_URL}" || { echo "  ✗ openobserve not healthy"; exit 1; }
oo GET "streams" | grep -q "" && echo "  ✓ root user reads the streams" || { echo "  ✗ the root user cannot read (password in Vault vs ZO_ROOT_USER_PASSWORD)"; exit 1; }
_grpc="${OTEL_EXPORTER_OTLP_ENDPOINT#http://}"; _grpc="${_grpc#https://}"
python3 -c 'import socket,sys; h,p=sys.argv[1].rsplit(":",1); s=socket.create_connection((h,int(p)),3); s.close()' "$_grpc" && echo "  ✓ OTLP gRPC open at ${_grpc}" || { echo "  ✗ OTLP gRPC closed at ${_grpc}"; exit 1; }
