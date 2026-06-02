# Graph Report - contract  (2026-06-02)

## Corpus Check
- 10 files · ~2,536 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 78 nodes · 92 edges · 17 communities (9 shown, 8 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 17 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `be458da0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]

## God Nodes (most connected - your core abstractions)
1. `init_telemetry()` - 18 edges
2. `aethon-otel-python` - 8 edges
3. `shutdown_telemetry()` - 6 edges
4. `_JsonFormatter` - 5 edges
5. `_configure_logging()` - 5 edges
6. `test_shutdown_telemetry_flushes_providers()` - 4 edges
7. `_OTelLogFilter` - 4 edges
8. `test_init_telemetry_configures_all_signals()` - 3 edges
9. `test_init_telemetry_noop_without_endpoint()` - 3 edges
10. `test_double_init_raises_runtime_error()` - 3 edges

## Surprising Connections (you probably didn't know these)
- `test_init_telemetry_configures_all_signals()` --calls--> `init_telemetry()`  [INFERRED]
  tests/test_otel.py → src/aethon/otel/_init.py
- `test_init_telemetry_noop_without_endpoint()` --calls--> `init_telemetry()`  [INFERRED]
  tests/test_otel.py → src/aethon/otel/_init.py
- `test_double_init_raises_runtime_error()` --calls--> `init_telemetry()`  [INFERRED]
  tests/test_otel.py → src/aethon/otel/_init.py
- `test_handler_clearing()` --calls--> `init_telemetry()`  [INFERRED]
  tests/test_otel.py → src/aethon/otel/_init.py
- `test_shutdown_telemetry_flushes_providers()` --calls--> `init_telemetry()`  [INFERRED]
  tests/test_otel.py → src/aethon/otel/_init.py

## Communities (17 total, 8 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.15
Nodes (12): aethon-otel-python, code:toml (# pyproject.toml), code:python (from aethon.otel import init_telemetry, shutdown_telemetry), code:json ({), code:mermaid (flowchart LR), Configuration, How it works, Install (+4 more)

### Community 1 - "Community 1"
Cohesion: 0.24
Nodes (7): _configure_logging(), _JsonFormatter, _OTelLogFilter, §17 structured JSON logging handler.  Emits newline-delimited JSON to stdout. Ev, Formats every LogRecord as a single-line §17 JSON object., Injects trace_id, span_id, and story_id into every LogRecord.      trace_id + sp, Install §17 JSON handler on the root logger.      Called by init_telemetry(). No

### Community 2 - "Community 2"
Cohesion: 0.31
Nodes (8): Graceful shutdown — flush + shutdown all OTel providers.  Calls force_flush(time, Flush and shut down all OTel providers.      Safe to call multiple times (provid, _shutdown_logger(), _shutdown_meter(), shutdown_telemetry(), _shutdown_tracer(), shutdown_telemetry() calls force_flush + shutdown on all providers., test_shutdown_telemetry_flushes_providers()

### Community 3 - "Community 3"
Cohesion: 0.25
Nodes (7): Tests for aethon-otel-python v2.0.0.  Validates all three signals (traces, logs,, Reset init state and env before each test., SCHEMA_VERSION matches otel-module/v1 contract., init_telemetry() still configures §17 logging even without endpoint., _reset_telemetry(), test_init_telemetry_noop_without_endpoint(), test_schema_version()

### Community 4 - "Community 4"
Cohesion: 0.25
Nodes (7): init_telemetry(), aethon-otel-python v2.0.0 — unified telemetry init.  Implements: otel-module/v1, Configure traces, logs, and metrics. Call once at service startup.      - Traces, MeterProvider is configured with OTLP exporter when endpoint is set., LoggerProvider is configured with OTLP exporter when endpoint is set., test_log_export_provider_configured(), test_metric_provider_configured()

### Community 5 - "Community 5"
Cohesion: 0.5
Nodes (3): _init_metrics(), OTLP metric export — MeterProvider + PeriodicExportingMetricReader.  Reads OTEL_, Configure the global OTel MeterProvider.      Called by init_telemetry(). Not pa

### Community 6 - "Community 6"
Cohesion: 0.5
Nodes (3): _init_log_export(), OTLP log export — LoggerProvider + BatchLogRecordProcessor.  Sends structured lo, Configure the global OTel LoggerProvider for OTLP export.      Called by init_te

### Community 7 - "Community 7"
Cohesion: 0.5
Nodes (3): init_tracer(), OTel tracer provider init.  Reads OTEL_EXPORTER_OTLP_ENDPOINT from the environme, Configure the global OTel tracer provider.      Reads OTEL_EXPORTER_OTLP_ENDPOIN

## Knowledge Gaps
- **37 isolated node(s):** `Tests for aethon-otel-python v2.0.0.  Validates all three signals (traces, logs,`, `Reset init state and env before each test.`, `SCHEMA_VERSION matches otel-module/v1 contract.`, `init_telemetry() sets TracerProvider, LoggerProvider, MeterProvider.`, `init_telemetry() still configures §17 logging even without endpoint.` (+32 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `init_telemetry()` connect `Community 4` to `Community 1`, `Community 2`, `Community 3`, `Community 5`, `Community 6`, `Community 7`, `Community 8`, `Community 9`, `Community 10`, `Community 11`, `Community 12`, `Community 13`, `Community 14`, `Community 15`?**
  _High betweenness centrality (0.486) - this node is a cross-community bridge._
- **Why does `_configure_logging()` connect `Community 1` to `Community 4`?**
  _High betweenness centrality (0.185) - this node is a cross-community bridge._
- **Why does `test_shutdown_telemetry_flushes_providers()` connect `Community 2` to `Community 3`, `Community 4`?**
  _High betweenness centrality (0.157) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `init_telemetry()` (e.g. with `test_init_telemetry_configures_all_signals()` and `test_init_telemetry_noop_without_endpoint()`) actually correct?**
  _`init_telemetry()` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Tests for aethon-otel-python v2.0.0.  Validates all three signals (traces, logs,`, `Reset init state and env before each test.`, `SCHEMA_VERSION matches otel-module/v1 contract.` to the rest of the system?**
  _37 weakly-connected nodes found - possible documentation gaps or missing edges._