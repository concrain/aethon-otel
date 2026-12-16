#!/usr/bin/env bash
# open-dashboards.sh: the OpenObserve UI (traces, logs, metrics, dashboards) in the browser.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
echo "${OPENOBSERVE_URL}/web/traces?org_identifier=${OO_ORG}"; open "${OPENOBSERVE_URL}/web/traces?org_identifier=${OO_ORG}"
