#!/usr/bin/env bash
# setup_openobserve.sh [SERVICE…]: the shared dashboards (config/openobserve/dashboards/*.json) and one "<service> overview" per service (the template; canonical otel_services when none given) exist in OpenObserve, created or updated by title.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../config/openobserve/dashboards" && pwd)"
_services=("$@")
[ ${#_services[@]} -gt 0 ] || while IFS= read -r _s; do _services+=("$_s"); done < <(sed -n '/^otel_services:/,/^[^ ]/p' "$BRAIN_ROOT/lib/canonical.yaml" | sed -n 's/^  - //p')
_existing="$(oo GET dashboards)"
_upsert() {  # TITLE JSON
  local _id
  _id="$(echo "$_existing" | python3 -c '
import json,sys
t=sys.argv[1]
def pick(d,k):
    v=d.get(k)
    if v: return v
    for ver in ("v5","v4","v3","v2","v1"):
        if isinstance(d.get(ver),dict) and d[ver].get(k): return d[ver][k]
    return ""
print(next((pick(d,"dashboardId") for d in json.load(sys.stdin).get("dashboards",[]) if pick(d,"title")==t),""))' "$1")"
  local _out
  if [ -n "$_id" ]; then _out="$(oo PUT "dashboards/${_id}" "$2")" || { echo "  ✗ $1: $_out"; return 1; }; echo "  ✓ $1 updated"
  else _out="$(oo POST dashboards "$2")" || { echo "  ✗ $1: $_out"; return 1; }; echo "  ✓ $1 created"; fi
}
for _f in "$_dir"/*.json; do
  case "$_f" in *.template.json) continue;; esac
  _upsert "$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["title"])' "$_f")" "$(cat "$_f")"
done
for _svc in "${_services[@]}"; do
  _upsert "${_svc} overview" "$(sed "s/__SERVICE__/${_svc}/g" "$_dir/service-overview.template.json")"
done
