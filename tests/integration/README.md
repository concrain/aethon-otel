# otel integration tests

The proof of `observability-module/v2` against the live pair: a span exported through `init_tracer` with OpenObserve's headers is queried back by its trace id.

| step | does |
|------|------|
| `conftest.py` | sources `compose/scripts/lib.sh` (env.sh, the Vault bridge, the clock) for the host-side `OPENOBSERVE_URL`, `OTEL_EXPORTER_OTLP_ENDPOINT`, root user and org; skips when `/healthz` does not answer |
| `test_e2e.py` | `SCHEMA_VERSION` is the contract; one trace, two spans, found in OpenObserve with `service_name` and both `operation_name`s |

```mermaid
flowchart LR
  T[test_e2e.py] -->|init_tracer · OTLP gRPC :5081| OO[gitlab-openobserve]
  T -->|oo_sql · :5080| OO
```

```bash
bash tools/docker/stack.sh up observability
cd infra/sidecar/otel && pixi run test-e2e
```
