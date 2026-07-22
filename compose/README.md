# aethon/infra/observability

Full observability stack: traces, logs, metrics, P99 latency, service
dependency graph, and cross-service trace propagation — out of the box.
Any service gets complete telemetry by calling `init_telemetry()` once
and including this module's docker-compose.

Schema contract: `otel-module/v1`
ADR: ADR-036

---

## Quick start

```bash
# 1. Include in your docker-compose.yml
# 2. Set env vars in .env
# 3. Start
docker compose up -d

# 4. Create per-service dashboards + Kibana data view
GRAFANA_URL=http://localhost:${GRAFANA_PORT:-3000} GRAFANA_ADMIN_PASSWORD=<pw> \
  ./scripts/setup_grafana.sh my-service
KIBANA_URL=http://localhost:5601 ./scripts/setup_kibana.sh

# 5. Verify everything works
./scripts/verify_stack.sh
./scripts/smoke_test.sh my-service
```

---

## Adding a new service

### 1. Install the library

```toml
# pixi.toml
[pypi-dependencies]
aethon-otel-python = "==2.0.1"
```

### 2. Initialize telemetry (one call)

```python
from aethon.otel import init_telemetry, story_id_ctx

# Call once at startup — configures traces, logs, metrics
init_telemetry("my-service")

# Optional: set story_id for log correlation
token = story_id_ctx.set("DEV-042")
```

This single call configures:
- **TracerProvider** + BatchSpanProcessor + OTLP gRPC export → Jaeger
- **LoggerProvider** + BatchLogRecordProcessor + OTLP gRPC export → Elasticsearch
- **MeterProvider** + PeriodicExportingMetricReader + OTLP gRPC export → Prometheus
- **§17 JSON logging** to stdout with trace_id, span_id, story_id injection
- **Graceful shutdown** via atexit (5s flush < Docker 10s grace)

### 3. Create spans (standard OTel API)

```python
from opentelemetry import trace

tracer = trace.get_tracer("my-module")
with tracer.start_as_current_span("my-operation"):
    # All logs inside this block carry trace_id + span_id automatically
    logger.info("Processing request")
```

### 4. Cross-service trace propagation (RabbitMQ)

```python
# PUBLISHER — inject trace context into AMQP headers
from opentelemetry import propagate, trace

tracer = trace.get_tracer("my-service")
with tracer.start_as_current_span("publish", kind=trace.SpanKind.PRODUCER,
    attributes={"messaging.system": "rabbitmq", "messaging.destination": routing_key}):
    headers = {}
    propagate.inject(headers)
    await exchange.publish(
        aio_pika.Message(body=body, headers=headers),
        routing_key=routing_key,
    )

# CONSUMER — extract trace context from AMQP headers
from opentelemetry import context, propagate, trace

carrier = dict(message.headers) if message.headers else {}
parent_ctx = propagate.extract(carrier)
ctx_token = context.attach(parent_ctx)

tracer = trace.get_tracer("my-service")
with tracer.start_as_current_span("consume", kind=trace.SpanKind.CONSUMER):
    # Process message — this span is a child of the producer span
    ...

context.detach(ctx_token)
```

### 5. Add to docker-compose

```yaml
include:
  - path: ${AETHON_OBSERVABILITY_DIR}/docker-compose.observability.yml

services:
  my-service:
    environment:
      OTEL_EXPORTER_OTLP_ENDPOINT: "http://otel-collector:4317"
```

### 6. Add to `.env`

```bash
AETHON_OBSERVABILITY_DIR=/path/to/aethon/infra/sidecar/otel/stack
GRAFANA_ADMIN_PASSWORD=<from Vault — secret/grafana>
```

### 7. Create dashboard

```bash
./scripts/setup_grafana.sh my-service
```

---

## What you get

### Jaeger — Trace deep-dives

| Tab | What it shows | URL |
|-----|---------------|-----|
| **Search** | Find traces by service, operation, duration, tags | `http://localhost:16686` |
| **Monitor** | P95 latency, error rate, request rate per service + operation | `http://localhost:16686/monitor` |
| **System Architecture** | Service dependency graph (requires servicegraph connector data) | `http://localhost:16686/dependencies` |

### Grafana — Dashboards + latency

| Dashboard | UID | What it shows |
|-----------|-----|--------------|
| **Service Map** | `service-map` | Node graph + traces table + P95 by operation + edge latency/rate |
| `{service}-overview` | `{service}-overview` | P99 latency, P99.9 latency, request rate, error rate |
| Pipeline Health | `pipeline-health` | Poll cycle, stall detection, alert counts |
| Container Health | `container-health` | CPU %, memory %, network I/O per container |
| Queue Depth | `queue-depth` | RabbitMQ event queue depths and rates |
| Log Explorer | `log-explorer` | Live structured logs with service + level filters |

**Service Map** is the main observability dashboard — it shows:
- Service dependency graph (who calls whom)
- Recent traces (click to drill into the full span waterfall)
- P95 latency by service & operation (color-coded: green/yellow/red)
- Request rate by service & operation
- Service-to-service P99 latency and request rate over time

**P99 latency query (Grafana/Prometheus):**

```promql
histogram_quantile(0.99,
  rate(traces_span_metrics_duration_milliseconds_bucket{service_name="my-service"}[5m])
)
```

**P99.9 latency query:**

```promql
histogram_quantile(0.999,
  rate(traces_span_metrics_duration_milliseconds_bucket{service_name="my-service"}[5m])
)
```

**Error rate query:**

```promql
sum(rate(traces_span_metrics_duration_milliseconds_count{
  service_name="my-service", http_status_code=~"5.."}[5m]))
```

### Kibana — Log exploration

- URL: `http://localhost:5601/app/discover`
- Data view: `aethon-logs`
- Time field: `@timestamp`

### §17 JSON log format

Every log record on stdout:

```json
{
  "timestamp": "2026-06-01T18:01:06.458Z",
  "level": "INFO",
  "service": "my-service",
  "story_id": "DEV-042",
  "trace_id": "eca5d68181b4053994bf1c0d0fb8d72f",
  "span_id": "e994127aa755dfa8",
  "message": "Webhook accepted",
  "data": {}
}
```

---

## How it works

```mermaid
flowchart LR
    SVC[Service\ninit_telemetry] -->|OTLP gRPC :4317| OC[OTel Collector]
    OC -->|traces| JG[Jaeger :16686\nES-backed]
    OC -->|logs| ES[Elasticsearch :9200]
    OC -->|spanmetrics| PR[Prometheus :9090]
    OC -->|servicegraph| PR
    OC -->|app metrics| PR

    CA[cAdvisor] -->|container metrics| PR

    PR --> GF[Grafana :3000\nP99 dashboards]
    ES --> GF
    JG --> GF
    ES --> KB[Kibana :5601]
    PR -->|SPM metrics| JG
```

**Collector connectors:**

| Connector | Input | Output | Purpose |
|-----------|-------|--------|---------|
| `spanmetrics` | Traces | Prometheus histograms | P99/P99.9 latency, call rate, error rate |
| `servicegraph` | Traces | Prometheus metrics | Service dependency graph (A → B edges) |

**Signal flow:**

| Signal | Path | Destination |
|--------|------|-------------|
| Traces | Service → OTLP gRPC → Collector → Jaeger → Elasticsearch | Jaeger Search + Monitor |
| Logs | Service → OTLP gRPC → Collector → Elasticsearch `aethon-logs` | Kibana Discover |
| App metrics | Service → OTLP gRPC → Collector → Prometheus | Grafana |
| Span metrics | Collector spanmetrics connector → Prometheus | Grafana P99 panels + Jaeger Monitor |
| Service graph | Collector servicegraph connector → Prometheus | Grafana node graph |
| §17 JSON | Service → stdout (always active, even without collector) | `docker logs` |

**Cross-service trace propagation:**

```
service-a                     RabbitMQ                    service-b
     │                                │                              │
     ├─ POST /event (SERVER)          │                              │
     │   ├─ publish (PRODUCER) ───────┼──── headers: traceparent ────┤
     │   │                            │                              ├─ consume (CONSUMER)
     │   │                            │                              │   └─ (linked to same trace)
     │                                │                              │
```

---

## Images (all mirrored to GitLab registry)

| Image | Version | Upstream |
|-------|---------|----------|
| `external/elasticsearch` | 8.15.3 | docker.elastic.co/elasticsearch/elasticsearch |
| `external/kibana` | 8.15.3 | docker.elastic.co/kibana/kibana |
| `external/jaeger` | 2.2.0 | jaegertracing/jaeger |
| `external/otel-collector` | 0.102.0 | otel/opentelemetry-collector-contrib |
| `external/prometheus` | v2.53.0 | prom/prometheus |
| `external/grafana` | 11.1.0 | grafana/grafana |
| `external/cadvisor` | v0.49.1 | gcr.io/cadvisor/cadvisor |
| `external/portainer` | 2.21.0 | portainer/portainer-ce |

Registry: `registry.gitlab.com/concrain-system/aethon/infra/external/`

---

## Endpoints (Docker Compose network)

| Endpoint | Address | Purpose |
|----------|---------|---------|
| OTLP gRPC | `otel-collector:4317` | Traces, metrics, logs ingest |
| OTLP HTTP | `otel-collector:4318` | Traces, metrics, logs ingest |
| Jaeger | `jaeger:16686` | Trace storage + query UI + Monitor (SPM) |
| Elasticsearch | `elasticsearch:9200` | Log storage + trace storage (Jaeger backend) |
| Kibana | `kibana:5601` | Log exploration UI |
| Prometheus | `prometheus:9090` | Metrics query (spanmetrics + servicegraph + app metrics) |
| OTel metrics | `otel-collector:8889` | Prometheus scrape endpoint |
| Grafana | `localhost:${GRAFANA_PORT:-3000}` | Dashboards |
| Portainer | `localhost:${PORTAINER_PORT:-9000}` | Container management |

---

## UIs

| Service | URL | Credentials |
|---------|-----|-------------|
| Grafana (dashboards + P99) | `http://localhost:${GRAFANA_PORT:-3000}` | admin / `GRAFANA_ADMIN_PASSWORD` |
| Jaeger (traces + Monitor) | `http://localhost:16686` | — |
| Kibana (logs) | `http://localhost:5601/app/discover` | — |
| Prometheus (metrics) | `http://localhost:${PROMETHEUS_PORT:-9090}` | — |
| Portainer (containers) | `http://localhost:${PORTAINER_PORT:-9000}` | set on first visit |

---

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/setup_grafana.sh SERVICE_NAME` | Create per-service dashboard (P99, P99.9, req rate, error rate) |
| `scripts/setup_kibana.sh` | Create `aethon-logs` data view in Kibana |
| `scripts/verify_stack.sh` | Health-check all components + span-to-metrics verification |
| `scripts/smoke_test.sh SERVICE_NAME` | End-to-end: emit trace + log + metric, verify arrival |

---

## Configuration

| Env var | Default | Description |
|---------|---------|-------------|
| `AETHON_OBSERVABILITY_DIR` | required | Path to this repo |
| `GRAFANA_ADMIN_PASSWORD` | required | Grafana admin password (Vault: `secret/grafana`) |
| `GRAFANA_PORT` | `3000` | Host port for Grafana |
| `PROMETHEUS_PORT` | `9090` | Host port for Prometheus |
| `CADVISOR_PORT` | `8888` | Host port for cAdvisor |
| `PORTAINER_PORT` | `9000` | Host port for Portainer |

---

## References

- Schema: `otel-module/v1`
- Library: `aethon-otel-python` v2.0.1 (ADR-023)
- ADR-036 (observability compose module)
- ADR-022, ADR-023 (observability strategy)
- ADR-076 (§4a OTel operational verification gate)
- HANDOFF-38 (cAdvisor Docker Desktop compatibility — upgrade to v0.51+)
