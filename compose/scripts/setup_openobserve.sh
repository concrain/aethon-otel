#!/usr/bin/env bash
# setup_openobserve.sh [SERVICE…]: the shared dashboards (config/openobserve/dashboards/*.json) and one "<service> overview" per service (the template; canonical otel_services when none given) exist in OpenObserve, created or updated by dashboardId; every failure printed, exit 1 if any.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../config/openobserve/dashboards" && pwd)"
_services=("$@")
[ ${#_services[@]} -gt 0 ] || while IFS= read -r _s; do _services+=("$_s"); done < <(sed -n '/^otel_services:/,/^[^ ]/p' "$BRAIN_ROOT/lib/canonical.yaml" | sed -n 's/^  - //p')
_rc=0
_upsert() {  # JSON (its dashboardId is the key)
  local _id _out; _id="$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["dashboardId"])' "$1")"
  if oo GET "dashboards/${_id}" >/dev/null 2>&1; then
    _out="$(oo PUT "dashboards/${_id}" "$1" 2>&1)" && echo "  ✓ ${_id} updated" || { echo "  ✗ ${_id}: ${_out}"; _rc=1; }
  else
    _out="$(oo POST dashboards "$1" 2>&1)" && echo "  ✓ ${_id} created" || { echo "  ✗ ${_id}: ${_out}"; _rc=1; }
  fi
}
for _f in "$_dir"/*.json; do
  case "$_f" in *.template.json) continue;; esac
  _upsert "$(cat "$_f")"
done
for _svc in "${_services[@]}"; do _upsert "$(sed "s/__SERVICE__/${_svc}/g" "$_dir/service-overview.template.json")"; done
exit $_rc
