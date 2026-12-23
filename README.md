# aethon-otel-python

One call at startup, three signals out: structured JSON logs to stdout plus OTLP traces, logs and metrics to any collector. Stateless; configured entirely from the environment. Includes a `@trace_all` class decorator and a compose file that stands up [OpenObserve](https://openobserve.ai) as the single backend.

![Python 3.13](https://img.shields.io/badge/python-3.13-blue) ![pixi](https://img.shields.io/badge/built%20with-pixi-yellow) ![MIT](https://img.shields.io/badge/license-MIT-green)

## What this solves

Wiring OpenTelemetry correctly is forty lines per service (three providers, three exporters, a batch processor, a log handler that injects trace ids, an `atexit` flush), and every service's forty lines drift. This package is those lines once. A service calls `init_telemetry("name")` and from then on every log line carries `trace_id` and `span_id`, every span and metric reaches the collector, and nothing happens at all when no collector is configured, so tests and local runs stay quiet.

## Install

```toml
# pixi.toml
[pypi-dependencies]
aethon-otel-python = { path = "../otel", editable = true }
```

Extras: `fastapi` (auto-instrument routes). Part of the [aethon sidecar family](https://github.com/concrain/aethon-chassis); the chassis README has a one-command bootstrap that clones every package into the expected layout. Depends on `opentelemetry-api`, `-sdk` and `-exporter-otlp-proto-grpc` (≥1.41).

## Quick start

```python
from aethon.otel import init_telemetry, shutdown_telemetry, trace_all

init_telemetry("orders-api")          # once, before the first log line

from opentelemetry import trace
with trace.get_tracer(__name__).start_as_current_span("charge"):
    log.info("charging", extra={"data": {"order": 42}})

@trace_all                            # one span per public method, sync or async
class OrderService: ...

shutdown_telemetry()                  # also registered with atexit
```

Every log record is one JSON line:

```json
{"timestamp": "2026-05-05T18:00:00.123+00:00", "level": "INFO", "service": "orders-api",
 "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "span_id": "00f067aa0ba902b7",
 "story_id": null, "message": "charging", "data": {"order": 42}}
```

Set `story_id_ctx` (a `ContextVar`) and that id is stamped on every record in the context — useful for a request id, an order id, a job id.

## How it works

```mermaid
flowchart TD
    init["init_telemetry(service)"] --> log["root logger · JSON formatter · trace-id filter"]
    init --> tp["TracerProvider · BatchSpanProcessor"]
    init --> lp["LoggerProvider"]
    init --> mp["MeterProvider · periodic reader"]
    log --> stdout[(stdout, always)]
    tp --> exp{OTEL_EXPORTER_OTLP_ENDPOINT set?}
    lp --> exp
    mp --> exp
    exp -- yes --> col["collector / OpenObserve · OTLP gRPC"]
    exp -- no --> noop[exporters disabled]
```

Setup failures in any one signal are logged and swallowed; a broken collector never stops a service from starting. Calling `init_telemetry` twice raises `RuntimeError`, because a second init would orphan in-flight spans.

## Configuration

| Env var | Effect |
|---|---|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OTLP gRPC endpoint, e.g. `http://openobserve:5081`. Unset: no export, stdout logging only. |
| standard `OTEL_*` variables | honoured by the SDK as usual |

`init_telemetry(..., headers={...})` passes headers to all three exporters; use it for a backend that wants auth. `openobserve_headers()` builds the three OpenObserve needs (`authorization`, `organization`, `stream-name`) from `OPENOBSERVE_ROOT_USER`, `OPENOBSERVE_ORG` and `OPENOBSERVE_ROOT_PASSWORD`; with the optional `vault` extra it reads the password from HashiCorp Vault instead.

## API

| Symbol | Notes |
|---|---|
| `init_telemetry(service_name, *, level=logging.INFO, headers=None)` | configure all three signals; call once |
| `shutdown_telemetry()` | flush and shut down every provider; safe to call twice |
| `trace_all` | class decorator: a span named `Class.method` around each public method |
| `story_id_ctx` | `ContextVar[str \| None]` injected into every log record |
| `openobserve_headers()` | exporter headers for OpenObserve |
| `SCHEMA_VERSION` | `"observability-module/v2"`, the log-line contract version |

## Running a backend

`compose/docker-compose.observability.yml` starts OpenObserve, one binary that stores traces, logs and metrics (OTLP gRPC on 5081, UI on 5080). `compose/scripts/verify_stack.sh` checks it is healthy, `smoke_test.sh <service>` sends one span, one log and one metric and finds them again, and `setup_openobserve.sh` creates a dashboard per service from a topology file.

## Development

```bash
pixi install
pixi run test        # pytest, coverage gate
pixi run lint        # ruff
pixi run typecheck   # pyright
```

## License

MIT. See [LICENSE](LICENSE).
