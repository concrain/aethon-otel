---
module: infra/sidecar/otel
type: library
owner: god-node
consumers: [infra/sidecar/chassis, infra/gitlab-pipeline]
related: [rules:rule:otel-service-onboarding, rules:rule:logging-standard]
last-verified: 2026-12-22T19:49:56Z
---

# aethon-otel-python

Without this package, every aethon service duplicates the same OTel setup
and §17 JSON logging handler. This package is the single home for that code.
Any service gets §17-compliant structured logging, OTLP trace export, OTLP
log export, and OTLP metric export in one call.

Schema contract: `observability-module/v2`
ADR: ADR-036, ADR-023

---

## Install

This package is part of the aethon sidecar family. Clone it beside the other packages with the one-command bootstrap in the [aethon-chassis README](https://github.com/concrain/aethon-chassis#workspace-layout), then add it to your `pixi.toml` as a path dependency:

```toml
[pypi-dependencies]
aethon-otel-python = { path = "../otel", editable = true }
```

Or take it through the chassis, which re-exports every sidecar from one install:

```toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

Source: https://github.com/concrain/aethon-otel

---

## Usage

```python
from aethon.otel import init_telemetry, shutdown_telemetry

# At service startup — call once before any logging
init_telemetry("my-service")
# That's it. Traces + logs + metrics all flowing to otel-collector.

# To create spans, use the standard OTel API:
from opentelemetry import trace
tracer = trace.get_tracer("my-module")
with tracer.start_as_current_span("my-operation"):
    ...

# On shutdown (auto-registered via atexit, or call manually):
shutdown_telemetry()
```

Output (§17 JSON, one line per record):
```json
{
  "timestamp": "2026-05-05T18:00:00.123+00:00",
  "level": "INFO",
  "service": "my-service",
  "story_id": null,
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "span_id": "00f067aa0ba902b7",
  "message": "Event received",
  "data": {"event_type": "Push Hook"}
}
```

---

## How it works

```mermaid
flowchart LR
    SVC[Service\ninit_telemetry] --> RL[Root Logger\n§17 JsonFormatter]
    RL -->|stdout| JSON[§17 JSON]
    SVC --> TP[TracerProvider\nOTLPSpanExporter]
    SVC --> LP[LoggerProvider\nOTLPLogExporter]
    SVC --> MP[MeterProvider\nOTLPMetricExporter]
    TP -->|OTLP gRPC| OC[OTel Collector]
    LP -->|OTLP gRPC| OC
    MP -->|OTLP gRPC| OC
    OF[_OTelLogFilter] -->|injects trace_id\nspan_id\nstory_id| RL
```

`init_telemetry()` configures all three OTel signals in one call:
- **Traces:** TracerProvider + BatchSpanProcessor + OTLP gRPC export
- **Logs:** §17 JSON to stdout + LoggerProvider + OTLP gRPC export to collector
- **Metrics:** MeterProvider + PeriodicExportingMetricReader + OTLP gRPC export

`_OTelLogFilter` reads the active span context and `story_id_ctx` ContextVar,
injecting `trace_id`, `span_id`, and `story_id` into every log record.

All three OTLP exporters no-op when `OTEL_EXPORTER_OTLP_ENDPOINT` is unset
(safe for local dev and unit tests). §17 JSON logging to stdout is always active.

---

## Public API

| Symbol | Signature | Purpose |
|--------|-----------|---------|
| `init_telemetry` | `(service_name: str, *, level: int = INFO) -> None` | Configure all signals |
| `shutdown_telemetry` | `() -> None` | Flush + shutdown all providers |
| `openobserve_headers` | `() -> dict[str, str]` | The three OpenObserve headers a service passes to `init_telemetry(headers=…)`: `OPENOBSERVE_ROOT_USER` and `OPENOBSERVE_ORG` from the environment (canonical identifiers), the password from Vault at the call, or from `OPENOBSERVE_ROOT_PASSWORD` in the environment when `aethon-vault` is not installed |
| `story_id_ctx` | `ContextVar[str \| None]` | Set story_id for log injection |
| `SCHEMA_VERSION` | `"observability-module/v2"` | Contract identifier |

---

## Log levels

Python standard names per observability-module/v2:

| Level | Value |
|-------|-------|
| `logging.DEBUG` | `"DEBUG"` |
| `logging.INFO` | `"INFO"` |
| `logging.WARNING` | `"WARNING"` |
| `logging.ERROR` | `"ERROR"` |
| `logging.CRITICAL` | `"CRITICAL"` |

---

## Error handling

| Exception | When | What to do |
|-----------|------|------------|
| `RuntimeError` | `init_telemetry()` called more than once | Call once at startup. Double-init orphans in-flight spans/logs/metrics. |

All three OTLP signal setup functions (`init_tracer`, `_init_log_export`,
`_init_metrics`) catch exceptions internally and log a warning -- they never
propagate setup failures to the caller. `shutdown_telemetry()` is similarly
safe: each provider shutdown is individually wrapped.

---

## Configuration

| Env var | Required | Description |
|---------|----------|-------------|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | No | OTLP gRPC endpoint: `http://gitlab-openobserve:5081` in Docker Compose (canonical `OTEL_EXPORTER_OTLP_ENDPOINT`); the exporter's `headers` carry OpenObserve's basic auth and `organization`. If unset, OTLP export is disabled (§17 stdout logging still active). |

---

## Dependencies

Runtime (declared in `pyproject.toml`):

| Package | Pin | Purpose |
|---------|-----|---------|
| `opentelemetry-api` | `>=1.41` | OTel trace + metrics public API |
| `opentelemetry-sdk` | `>=1.41` | TracerProvider, MeterProvider, LoggerProvider |
| `opentelemetry-exporter-otlp-proto-grpc` | `>=1.41` | OTLP gRPC exporters for all three signals |
| `aethon-vault` (optional extra `vault`) | — | `openobserve_headers` reads `OPENOBSERVE_ROOT_PASSWORD` from Vault when installed, else from the environment |

Optional (`[project.optional-dependencies]`):

| Extra | Package | Purpose |
|-------|---------|---------|
| `fastapi` | `opentelemetry-instrumentation-fastapi>=0.46b0` | Auto-instrument FastAPI routes |

Python runtime: `3.13.*` (pinned per §27).

---

## References

- Schema: `observability-module/v2`
- Observability stack: `aethon/infra/observability/stack`
- ADR-036 (observability compose module + schema)
- ADR-023 (observability strategy)


Last verified: 2026-08-27T01:20:00Z

## License

MIT. See [LICENSE](LICENSE).
