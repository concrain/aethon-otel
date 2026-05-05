# aethon-otel-python

Without this package, every aethon service duplicates the same OTel tracer
setup and §17 JSON logging handler. `webhook-receiver` and `worker-consumer`
both carry the identical boilerplate — different files, same logic, guaranteed
to drift. This package is the single home for that code. Any service gets
§17-compliant structured logging and OTel tracing in two lines.

Schema contract: `aethon/infra/schemas/observability-module/v1/code-contract.json`
ADR: ADR-036, ADR-023

---

## Install

```toml
# pyproject.toml
dependencies = ["aethon-otel-python>=1.0.0"]
```

Source: `registry.gitlab.com/concrain-system/aethon/infra/observability-contract`

---

## Usage

```python
from aethon.otel import configure_logging, init_tracer, SCHEMA_VERSION

# At service startup — call once before any logging
configure_logging("webhook-receiver")   # service name → 'service' field in every log
init_tracer("webhook-receiver")         # reads OTEL_EXPORTER_OTLP_ENDPOINT from env

# Then use standard Python logging anywhere in the service:
import logging
logger = logging.getLogger(__name__)
logger.info("Event received", extra={"data": {"event_type": "Push Hook"}})
```

Output (§17 JSON, one line per record):
```json
{
  "timestamp": "2026-05-05T18:00:00.123+00:00",
  "level": "INFO",
  "service": "webhook-receiver",
  "story_id": null,
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "message": "Event received",
  "data": {"event_type": "Push Hook"}
}
```

---

## How it works

```mermaid
flowchart LR
    SVC[Service\nconfigure_logging + init_tracer] --> RL[Root Logger\n§17 JsonFormatter]
    RL -->|stdout| PT[Promtail → Loki]
    SVC --> TP[TracerProvider\nOTLPSpanExporter]
    TP -->|otel-collector:4317| OC[OTel Collector]
    TF[_TraceFilter] -->|injects trace_id| RL
    OC --> TF
```

`configure_logging` installs a `_JsonFormatter` + `_TraceFilter` on the root
logger. `_TraceFilter` reads the active OTel span context and injects `trace_id`
into every log record automatically — no per-call instrumentation needed.

`init_tracer` reads `OTEL_EXPORTER_OTLP_ENDPOINT` and configures a
`BatchSpanProcessor` with OTLP gRPC export. No-ops silently when the env var
is unset (safe for local dev and unit tests).

---

## Log levels

Python standard names per `code-contract.json`:

| Level | Value |
|-------|-------|
| `logging.DEBUG` | `"DEBUG"` |
| `logging.INFO` | `"INFO"` |
| `logging.WARNING` | `"WARNING"` |
| `logging.ERROR` | `"ERROR"` |
| `logging.CRITICAL` | `"CRITICAL"` |

---

## Configuration

| Env var | Required | Description |
|---------|----------|-------------|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | No | OTLP gRPC endpoint. Set to `http://otel-collector:4317` in Docker Compose. If unset, tracing is disabled. |

---

## For Rust services

Rust services do not import this package. Validate your log output and span
attributes directly against:
`aethon/infra/schemas/observability-module/v1/code-contract.json`

---

## References

- Schema: `aethon/infra/schemas/observability-module/v1/code-contract.json`
- Observability module: `aethon/infra/observability`
- ADR-036 (observability compose module + schema)
- ADR-023 (observability strategy)
