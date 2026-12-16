#!/usr/bin/env bash
# setup_openobserve.sh: every dashboard in config/openobserve/dashboards/*.json exists in OpenObserve (created or updated by title).
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
_dir="$(dirname "${BASH_SOURCE[0]}")/../config/openobserve/dashboards"
_existing="$(oo GET dashboards)"
for _f in "$_dir"/*.json; do
  [ -f "$_f" ] || continue
  _title="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["title"])' "$_f")"
  _id="$(echo "$_existing" | python3 -c 'import json,sys; t=sys.argv[1]; print(next((d.get("dashboardId") or d.get("dashboard_id","") for d in json.load(sys.stdin).get("dashboards", []) if (d.get("title") or d.get("name"))==t), ""))' "$_title")"
  if [ -n "$_id" ]; then oo PUT "dashboards/${_id}" "$(cat "$_f")" >/dev/null && echo "  ✓ ${_title} updated"; else oo POST dashboards "$(cat "$_f")" >/dev/null && echo "  ✓ ${_title} created"; fi
done
