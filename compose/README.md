---
module: infra/sidecar/otel/compose
type: infrastructure
owner: god-node
depends: []
consumers: [infra/gitlab-pipeline, brain/gates]
last-verified: 2026-12-21T06:50:12Z
---

# infra/sidecar/otel/compose

The observability service: OpenObserve, one binary for traces, logs and metrics (OTLP gRPC :5081, HTTP + UI + API :5080; WAL and Parquet on `openobserve_data`).

| part | what |
|------|------|
| `docker-compose.observability.yml` | the one service; the root user is `OPENOBSERVE_ROOT_USER` (canonical) with `OPENOBSERVE_ROOT_PASSWORD` from the Vault projection `infra/vault/.env` |
| `scripts/lib.sh` | `oo METHOD PATH [json]`, `oo_sql SQL` (traces by default; `OO_STREAM_TYPE=logs\|metrics`) from the host; the password comes from Vault at the call |
| `scripts/verify_stack.sh` | healthy, the root user reads, OTLP gRPC open |
| `scripts/smoke_test.sh SERVICE` | one span, one log line, one metric as SERVICE; each found |
| `config/otel-collector/generate.py [--check]` | `otel-collector/config.yaml` from canonical `otel_infra`: one receiver per entry by its kind (`KINDS`: redis, rabbitmq, postgresql, docker); the Infrastructure panels and the trace check's presence test come from the same entries |
| `scripts/setup_openobserve.sh` | every dashboard from `config/openobserve/dashboards.py` (`aethon` at 1000 ft; `<service> overview` at 100 ft for each canonical `otel_services` entry), validated against `sidecar/schemas/openobserve-dashboard/v5`, exists once, by title |
| `scripts/open-dashboards.sh` | the UI in the browser |

Every service sends through `aethon.otel.init_telemetry(name, headers=…)` with `Authorization: Basic root:password` read from Vault by the service at the call (`aethon.otel.openobserve_headers()`); `aethon.otel.trace_all(cls)` gives every public method a span `Class.method`; `aethon_chassis.TRACED` lists the hop classes traced at import.

```bash
docker compose -f docker-compose.observability.yml up -d
bash scripts/verify_stack.sh && bash scripts/smoke_test.sh gitlab-projector && bash scripts/setup_openobserve.sh
```
