# aethon/infra/observability/integration-tests

End-to-end integration tests for `aethon/infra/observability/contract` (`aethon-otel-python`).

Validates the §17 observability contract against real Loki + Tempo services.

```mermaid
graph LR
    T[integration-tests<br/>this repo]
    OC[observability/contract<br/>aethon-otel-python]
    L[Loki<br/>log storage]
    TE[Tempo<br/>trace storage]

    T -->|imports| OC
    OC -->|pushes logs to| L
    OC -->|sends spans to| TE
    T -->|queries| L
    T -->|queries| TE
```

## What breaks without this

Without integration tests, `aethon-otel-python` has no proof that:
- Structured JSON logs reach Loki in the correct §17 schema format
- OTel spans reach Tempo with the correct service name and trace ID
- trace_id in logs correlates with trace_id in Tempo spans

## Quick start

```bash
# Start the observability stack
pixi run up

# Run the tests
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317 pixi run test

# Tear down
pixi run down
```

## Test suites

| Test | What it validates |
|------|------------------|
| `test_loki_accepts_schema_17_records` | All 5 §17 log levels push to Loki and query back correctly |
| `test_tempo_receives_otel_trace` | Spans from `init_tracer` reach Tempo |
| `test_trace_id_correlation` | trace_id in log == trace_id in Tempo span |

## Configuration

The observability stack config lives in `config/`:
- `loki-config.yml` — Loki configuration
- `tempo-config.yml` — Tempo configuration

<!-- no diagram: trivial wrapper around copied test files -->
