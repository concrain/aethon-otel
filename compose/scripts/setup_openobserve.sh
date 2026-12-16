#!/usr/bin/env bash
# setup_openobserve.sh: every dashboard from config/openobserve/dashboards.py (validated against sidecar/schemas/openobserve-dashboard/v5 first) exists once in OpenObserve, matched by title: duplicates deleted, the one updated, the missing created; every failure printed, exit 1 if any.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
_gen="$(cd "$(dirname "${BASH_SOURCE[0]}")/../config/openobserve" && pwd)/dashboards.py"
_py="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/.pixi/envs/default/bin/python"
"$_py" "$_gen" validate || exit 1
_existing="$(oo GET dashboards)" || exit 1
_rc=0
_ids_for() {  # TITLE → every dashboardId with that title, oldest first
  echo "$_existing" | "$_py" -c '
import json, sys
t = sys.argv[1]
def get(d, k):
    for v in ("v5", "v4", "v3", "v2", "v1"):
        if isinstance(d.get(v), dict) and d[v].get(k) is not None: return d[v][k]
    return d.get(k)
ds = [d for d in json.load(sys.stdin).get("dashboards", []) if get(d, "title") == t]
ds.sort(key=lambda d: str(get(d, "created") or ""))
print("\n".join(str(get(d, "dashboardId")) for d in ds))' "$1"
}
while IFS= read -r _title; do
  _json="$("$_py" "$_gen" render "$_title")"
  _ids=(); while IFS= read -r _i; do [ -n "$_i" ] && _ids+=("$_i"); done < <(_ids_for "$_title")
  for _dup in "${_ids[@]:1}"; do _out="$(oo DELETE "dashboards/${_dup}" 2>&1)" && echo "  ✓ ${_title}: duplicate ${_dup} deleted" || { echo "  ✗ ${_title}: duplicate ${_dup}: ${_out}"; _rc=1; }; done
  if [ ${#_ids[@]} -gt 0 ]; then
    _hash="$(oo GET "dashboards/${_ids[0]}" | "$_py" -c 'import json,sys; print(json.load(sys.stdin).get("hash",""))')"
    _out="$(oo PUT "dashboards/${_ids[0]}?hash=${_hash}" "$_json" 2>&1)" && echo "  ✓ ${_title} updated" || { echo "  ✗ ${_title}: ${_out}"; _rc=1; }
  else
    _out="$(oo POST dashboards "$_json" 2>&1)" && echo "  ✓ ${_title} created" || { echo "  ✗ ${_title}: ${_out}"; _rc=1; }
  fi
done < <("$_py" "$_gen" list)
echo "$_existing" | "$_py" -c '
import json, subprocess, sys
own = set(subprocess.run([sys.executable, sys.argv[1], "list"], capture_output=True, text=True, check=True).stdout.splitlines())
def get(d, k):
    for v in ("v5", "v4", "v3", "v2", "v1"):
        if isinstance(d.get(v), dict) and d[v].get(k) is not None: return d[v][k]
    return d.get(k)
for d in json.load(sys.stdin).get("dashboards", []):
    if get(d, "title") not in own: print("%s\t%s" % (get(d, "dashboardId"), get(d, "title")))' "$_gen" > "${TMPDIR:-/tmp}/oo-foreign.tsv"
while IFS=$'\t' read -r _id _title; do  # the folder is generated: a dashboard the generator does not produce is deleted
  [ -n "$_id" ] || continue
  _out="$(oo DELETE "dashboards/${_id}" 2>&1)" && echo "  ✓ ${_title} (${_id}) deleted: not generated" || { echo "  ✗ ${_title} (${_id}) not deleted: ${_out}"; _rc=1; }
done < "${TMPDIR:-/tmp}/oo-foreign.tsv"
exit $_rc
