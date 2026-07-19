#!/usr/bin/env bash
# open-dashboards.sh -- open all observability dashboards in the default browser
#
# Usage: ./scripts/open-dashboards.sh [service-name]
#
# Environment overrides (match docker-compose.observability.yml):
#   GRAFANA_PORT      (default: 3000)
#   PROMETHEUS_PORT   (default: 9090)
#   JAEGER_PORT       (default: 16686)
#   KIBANA_PORT       (default: 5601)

set -euo pipefail

GRAFANA_PORT="${GRAFANA_PORT:-3000}"
PROMETHEUS_PORT="${PROMETHEUS_PORT:-9090}"
JAEGER_PORT="${JAEGER_PORT:-16686}"
KIBANA_PORT="${KIBANA_PORT:-5601}"
SERVICE="${1:-}"

if command -v open >/dev/null 2>&1; then
  OPEN_CMD="open"
elif command -v xdg-open >/dev/null 2>&1; then
  OPEN_CMD="xdg-open"
else
  echo "No browser opener found (need 'open' or 'xdg-open')" >&2
  exit 1
fi

JAEGER_URL="http://localhost:${JAEGER_PORT}/search"
[ -n "$SERVICE" ] && JAEGER_URL="http://localhost:${JAEGER_PORT}/search?service=${SERVICE}"

echo "Opening observability dashboards..."
"$OPEN_CMD" "http://localhost:${GRAFANA_PORT}/dashboards"
"$OPEN_CMD" "$JAEGER_URL"
"$OPEN_CMD" "http://localhost:${PROMETHEUS_PORT}/targets"
"$OPEN_CMD" "http://localhost:${KIBANA_PORT}/app/discover"

_lines=(
  "Grafana     http://localhost:${GRAFANA_PORT}/dashboards"
  "Jaeger      ${JAEGER_URL}"
  "Prometheus  http://localhost:${PROMETHEUS_PORT}/targets"
  "Kibana      http://localhost:${KIBANA_PORT}/app/discover"
)
_bw=0; for _l in "${_lines[@]}"; do (( ${#_l} > _bw )) && _bw=${#_l}; done
_bw=$(( _bw + 4 ))
printf '\n'
printf '┌'; printf '─%.0s' $(seq 1 "$_bw"); printf '┐\n'
for _l in "${_lines[@]}"; do
  printf '│  %-*s  │\n' "$(( _bw - 4 ))" "$_l"
done
printf '└'; printf '─%.0s' $(seq 1 "$_bw"); printf '┘\n'
