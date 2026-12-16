#!/usr/bin/env bash
# The OpenObserve API from the host: `oo GET|POST PATH [json]`; the root password comes from Vault at the call (brain/gates/lib/vault-secret.sh).
_here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BRAIN_ROOT="${BRAIN_ROOT:-$_here/../../../../../brain}"
set +u; . "$BRAIN_ROOT/lib/env.sh"; set -u
source "$BRAIN_ROOT/gates/lib/vault-secret.sh"
source "$BRAIN_ROOT/lib/clock.sh"
: "${OPENOBSERVE_URL:?OPENOBSERVE_URL (lib/env-topology.sh)}"
_canon_id() { sed -n "s/^  $1: *\"\{0,1\}\([^\"]*\)\"\{0,1\} *$/\1/p" "$BRAIN_ROOT/lib/canonical.yaml" | head -1; }
OPENOBSERVE_ROOT_USER="$(_canon_id OPENOBSERVE_ROOT_USER)"; OO_ORG="$(_canon_id OPENOBSERVE_ORG)"
: "${OPENOBSERVE_ROOT_USER:?OPENOBSERVE_ROOT_USER (lib/canonical.yaml identifiers)}" "${OO_ORG:?OPENOBSERVE_ORG (lib/canonical.yaml identifiers)}"
oo() {  # METHOD PATH [JSON-BODY]
  local _pw; _pw="$(vault_get_secret secret/data/shared OPENOBSERVE_ROOT_PASSWORD)" || return 1
  if [ -n "${3:-}" ]; then
    curl -sS --fail-with-body -m 20 -u "${OPENOBSERVE_ROOT_USER}:${_pw}" -X "$1" -H 'Content-Type: application/json' -d "$3" "${OPENOBSERVE_URL}/api/${OO_ORG}/$2"
  else
    curl -sS --fail-with-body -m 20 -u "${OPENOBSERVE_ROOT_USER}:${_pw}" -X "$1" "${OPENOBSERVE_URL}/api/${OO_ORG}/$2"
  fi
}
oo_sql() {  # SQL [FROM-EPOCH-US TO-EPOCH-US] → the hits as JSON; OO_STREAM_TYPE=traces|logs|metrics (traces)
  local _from="${2:-$(( $(now_epoch) - 3600 ))000000}" _to="${3:-$(now_epoch)000000}"
  oo POST "_search?type=${OO_STREAM_TYPE:-traces}" "$(python3 -c 'import json,sys; print(json.dumps({"query": {"sql": sys.argv[1], "start_time": int(sys.argv[2]), "end_time": int(sys.argv[3]), "size": 1000}}))' "$1" "$_from" "$_to")" | python3 -c 'import sys,json; print(json.dumps(json.load(sys.stdin).get("hits", [])))'
}
